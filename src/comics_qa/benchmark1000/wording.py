"""Question wordings (plan P1; config wordings.2, user-agreed design 2026-12-18).

A separate, deterministic layer applied at release time to items that already passed their checks:
- stores, proofs and checkers keep the canonical question (unchanged);
- a question gets another wording only if it parses with its type's canonical template AND re-renders to the identical
  text (so every slot - quote, page, name, conditions, clue - is exactly the one the checked question used);
  otherwise it keeps the canonical text and the reason is reported;
- the fixed tail (options block, counting rule, answer hint) is copied unchanged; `display_tail` may add a clarification;
- assignment is a balanced rotation over a seeded hash of the source item ID (never the answer); both members of a
  contrast pair share one unit, so they get the same wording;
- clue / statement sentences inside puzzles rotate per sentence kind in the same unit order.
`render_check` re-derives a display question from (canonical question, wording record) for independent validation.
"""
import json
import re
from collections import Counter, defaultdict
from functools import lru_cache
from .io import digest, stable

SCHEMA = 'comics_qa.benchmark1000.wordings.2'
SLOT = re.compile(r'\{(\w+)\}')
END = '.!?…'
GROUP = {'does': r'(is|does)', 'what': r'(drawn|speak)', 'page_c': r'(\d+)', 'page': r'(\d+)', 'page_a': r'(\d+)', 'page_b': r'(\d+)', 'quote': r'"(.*?)"', 'quote_a': r'"(.*?)"', 'quote_b': r'"(.*?)"',
         'choices': r'(.+)'}
COND_S = {'drawn': 'is drawn on page {n}', 'speaker': 'is a speaker on page {n}'}
COND_P = {'drawn': 'are drawn on page {n}', 'speaker': 'are speakers on page {n}'}


def _regex(template, fixed):
    """Template -> anchored regex; a repeated slot must repeat the same text."""
    out, seen, pos = [], set(), 0
    template = _fixed(template, fixed)
    for m in SLOT.finditer(template):
        out.append(re.escape(template[pos:m.start()])); pos = m.end(); name = m.group(1)
        if name in seen: out.append('(?P=%s)' % name if name not in GROUP or not GROUP[name].startswith('"') else '"(?P=%s)"' % name)
        else:
            g = GROUP.get(name, r'(.+?)')
            out.append(g.replace('(', '(?P<%s>' % name, 1)); seen.add(name)
    out.append(re.escape(template[pos:]))
    return re.compile(''.join(out), re.S)


def _fixed(text, fixed):
    for k, v in fixed.items(): text = text.replace(' ' + k, ' ' + v)
    return text


def render(template, slots, tidy=True):
    """Fill a template. Quotes get their double quotes; with tidy, a period right after a quote that already ends a
    sentence ('"i can hear his voice.".') is dropped."""
    def sub(m):
        name, dot = m.group(1), m.group(2)
        if name not in slots: raise KeyError('Missing slot ' + name)
        v = str(slots[name])
        if name.startswith('quote'):
            v = '"' + v + '"'
            if tidy and dot and slots[name] and str(slots[name])[-1] in END: dot = ''
        return v + dot
    return re.sub(r'\{(\w+)\}(\.?)', sub, template)


@lru_cache(maxsize=8)
def load(path):
    with open(path, encoding='utf-8') as f: cfg = json.load(f)
    if cfg.get('schema') != SCHEMA: raise ValueError('Not a wordings.2 file: ' + str(path))
    fixed = cfg['fixed_text']
    by_family = {}
    for key, f in cfg['families'].items():
        for fam in f['applies_to']:
            if fam in by_family: raise ValueError('Family in two wording types: ' + fam)
            by_family[fam] = key
        f['_tails'] = [(t, _regex(f['canonical'] + t, fixed)) for t in f['tails']]
    for group in cfg['sentences'].values():
        for k in group.values(): k['_re'] = _regex(k['canonical'], {})
    cfg['_by_family'], cfg['_sha'] = by_family, digest(path)
    return cfg


def _sentences(block, kinds):
    """'(1) s1 (2) s2 ...' -> [(kind, slots)] using the canonical sentence of each kind, or None."""
    parts = re.split(r'(?:^| )\((\d+)\) ', block)
    if parts[0] != '' or [int(x) for x in parts[1::2]] != list(range(1, len(parts[1::2]) + 1)): return None
    out = []
    for s in parts[2::2]:
        hit = [(k, m.groupdict()) for k, v in kinds.items() for m in [v['_re'].fullmatch(s)] if m]
        if len(hit) != 1: return None
        out.append(hit[0])
    return out


def _block(items, kinds, picks, tidy):
    return ' '.join('(%d) %s' % (i + 1, render(kinds[k]['wordings'][n] if picks is not None else kinds[k]['canonical'], s, tidy))
                    for i, ((k, s), n) in enumerate(zip(items, picks if picks is not None else [0] * len(items))))


def _conditions(raw):
    """'is drawn on page 3 and is a speaker on page 9' (singular) or the plural form -> [(kind, page)], or None."""
    for rx, table in ((r'is (drawn|a speaker) on page (\d+)', COND_S), (r'are (drawn|speakers) on page (\d+)', COND_P)):
        conds = [('drawn' if k == 'drawn' else 'speaker', n) for k, n in re.findall(rx, raw)]
        if conds and ' and '.join(table[k].format(n=n) for k, n in conds) == raw: return conds
    return None


def parse(cfg, family, question):
    """(type key, slots, tail) if the question is exactly its canonical template, else (None, reason, None)."""
    key = cfg['_by_family'].get(family)
    if key is None: return None, 'no_wordings_for_family', None
    f = cfg['families'][key]
    for tail, rx in f['_tails']:
        m = rx.fullmatch(question)
        if not m: continue
        slots = dict(m.groupdict())
        if 'conditions' in slots:
            conds = _conditions(slots['conditions'])
            if conds is None: return None, 'conditions_not_parsed', None
            slots['cond_s'] = ' and '.join(COND_S[k].format(n=n) for k, n in conds)
            slots['cond_p'] = ' and '.join(COND_P[k].format(n=n) for k, n in conds)
        for name in ('clues', 'statements'):
            if name in slots:
                parsed = _sentences(slots[name], cfg['sentences'][name])
                if parsed is None: return None, name + '_not_parsed', None
                slots['_' + name] = parsed
        if _canonical_text(cfg, key, slots, tail) != question: return None, 'round_trip_mismatch', None
        return key, slots, tail
    return None, 'canonical_template_not_matched', None


def _plain(slots):
    return {k: v for k, v in slots.items() if not k.startswith('_')}


def _canonical_text(cfg, key, slots, tail):
    f = cfg['families'][key]
    s = _plain(slots)
    for name, group in (('clues', 'clues'), ('statements', 'statements')):
        if '_' + name in slots: s[name] = _block(slots['_' + name], cfg['sentences'][group], None, tidy=False)
    return render(_fixed(f['canonical'] + tail, cfg['fixed_text']), s, tidy=False)


def display(cfg, key, slots, tail, number, picks):
    """The displayed question for wording `number` (1-based in the type's list) and sentence picks per block."""
    f = cfg['families'][key]
    s = _plain(slots)
    for name, group in (('clues', 'clues'), ('statements', 'statements')):
        if '_' + name in slots: s[name] = _block(slots['_' + name], cfg['sentences'][group], picks.get(name), tidy=True)
    text = render(f['wordings'][number - 1], s, tidy=True) + render(_fixed(tail, cfg['fixed_text']), s, tidy=True)
    return text + f.get('display_tail', '')


def apply(rows, path, seed=0, unit_of=None):
    """Set `question` (display), `canonical_question` and `wording` on release rows in place; return a report.
    unit_of(row) -> unit id (contrast pair id for pair members, else the source item id)."""
    cfg = load(str(path))
    unit_of = unit_of or (lambda r: r['source']['item_id'])
    parsed, kept = {}, Counter()
    for r in rows:
        r['canonical_question'] = r['question']
        key, slots, tail = parse(cfg, r['family'], r['question'])
        if key is None: kept[slots] += 1; r['wording'] = {'version': cfg['version'], 'type': None, 'kept_canonical': slots}; continue
        parsed[r['id']] = (key, slots, tail)
    units = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r['id'] in parsed: units[parsed[r['id']][0]][unit_of(r)].append(r)
    usage = defaultdict(Counter)
    for key, groups in units.items():
        f = cfg['families'][key]; n = len(f['wordings'])
        counters = defaultdict(int)
        load_ = [0] * n; nxt = 0
        # Least-used wording first (pairs count twice), ties in rotation order: balanced per row, independent of answers.
        for u in sorted(groups, key=lambda u: (-len(groups[u]), stable([seed, 'wording', key, u]))):
            j = min(range(n), key=lambda j: (load_[j], (j - nxt) % n)); nxt = (j + 1) % n
            load_[j] += len(groups[u]); number = j + 1
            first = parsed[groups[u][0]['id']][1]
            picks = {}
            for name, group in (('clues', 'clues'), ('statements', 'statements')):
                if '_' + name in first:
                    kinds = cfg['sentences'][group]; picks[name] = []
                    for k, _ in first['_' + name]:
                        picks[name].append(counters[(name, k)] % len(kinds[k]['wordings'])); counters[(name, k)] += 1
            for r in groups[u]:
                k2, slots, tail = parsed[r['id']]
                r['question'] = display(cfg, k2, slots, tail, number, picks)
                r['wording'] = {'version': cfg['version'], 'type': key, 'number': number, **({'sentences': picks} if picks else {})}
                usage[key][number] += 1
    shown = Counter((r['chapter_id'], r['question']) for r in rows)
    return {'version': cfg['version'], 'config_sha256': cfg['_sha'], 'seed': seed,
            'reworded': sum(1 for r in rows if r['wording'].get('type')), 'kept_canonical': dict(kept),
            'usage': {k: dict(sorted(v.items())) for k, v in sorted(usage.items())},
            'duplicate_displayed_questions': sum(c - 1 for c in shown.values() if c > 1)}


def render_check(row, path):
    """Independent re-derivation: the displayed question must equal the rendering of the recorded wording from the
    canonical question. Returns a list of errors (empty when valid)."""
    cfg = load(str(path)); w = row.get('wording') or {}
    if not w.get('type'): return [] if row['question'] == row.get('canonical_question', row['question']) else ['changed_without_wording']
    key, slots, tail = parse(cfg, row['family'], row['canonical_question'])
    if key != w['type']: return ['type_mismatch']
    if not 1 <= w['number'] <= len(cfg['families'][key]['wordings']): return ['unknown_wording_number']
    return [] if display(cfg, key, slots, tail, w['number'], w.get('sentences', {})) == row['question'] else ['render_mismatch']


def review(rows, path, seed=0):
    """Markdown for human review: per type, one real checked item rendered with EVERY wording (same item for all),
    with its canonical question, options/fixed text and gold answer. line_of_character shows a silent and a speaking case."""
    cfg = load(str(path))
    by_key = defaultdict(list)
    for r in rows:
        q = r.get('canonical_question', r['question'])
        key, slots, tail = parse(cfg, r['family'], q)
        if key: by_key[key].append((r, q, slots, tail))
    out = ['# Question wordings %s: review page' % cfg['version'], '',
           'Generated from real checked benchmark items (`wording.review`); config `%s` sha256 `%s`.' % (path, cfg['_sha'][:16]), '',
           'For each type, one real question is shown with every wording. Only the question sentence changes; the options, the',
           'counting rule and the answer hint after it are identical for every wording and are printed once. Wording numbers',
           'are those stored on released questions.', '', '## Rules', ''] + ['- ' + x for x in cfg['rules']] + ['']
    for key, f in cfg['families'].items():
        cands = sorted(by_key.get(key, []), key=lambda x: stable([seed, 'review', x[0]['id']]))
        out.append('## %s (%d wordings; used for: %s)' % (key, len(f['wordings']), ', '.join(f['applies_to'])))
        if f.get('note'): out.append('Note: ' + f['note'])
        if not cands: out += ['', '_No item of this type in the given rows._', '']; continue
        picks = cands[:1]
        if key == 'line_of_character':
            silent = [c for c in cands if 'says nothing' in next((o['text'] for o in c[0].get('options', []) if o['letter'] == c[0]['answer']['value']), '')]
            speak = [c for c in cands if c not in silent]
            picks = silent[:1] + speak[:1]
        for r, q, slots, tail in picks:
            gold = r['answer']['value']
            opt = next((o['text'] for o in r.get('options', []) if o['letter'] == gold), None)
            out += ['', '**Example** `%s` (%s), answer: `%s`%s' % (r['id'], r['chapter_id'], json.dumps(gold, ensure_ascii=False),
                                                              (' = ' + opt) if opt else ''),
                    '', '- Canonical (current): ' + q,
                    '- Fixed text after every wording: ' + (render(_fixed(tail, cfg['fixed_text']), _plain(slots)).strip() or '(none)') +
                    (' + clarification: ' + f['display_tail'].strip() if f.get('display_tail') else ''), '']
            sentence_picks = {n: [0] * len(slots['_' + n]) for n in ('clues', 'statements') if '_' + n in slots}
            for i in range(1, len(f['wordings']) + 1):
                text = display(cfg, key, slots, tail, i, sentence_picks)
                text = text[:len(text) - len(render(_fixed(tail, cfg['fixed_text']), _plain(slots)) + f.get('display_tail', ''))] if tail.strip() or f.get('display_tail') else text
                out.append('%d. %s' % (i, text))
        out.append('')
    for group, kinds in cfg['sentences'].items():
        out += ['## %s sentences (rotated separately inside puzzles)' % group, '']
        ex = {'quote': 'i can hear his voice.', 'quote_a': 'you gonna lecture me too?!', 'quote_b': 'my prayer has been answered.'}
        for k, v in kinds.items():
            out.append('**%s**' % k)
            out += ['%d. %s' % (i, render(w, ex)) for i, w in enumerate(v['wordings'], 1)] + ['']
    return '\n'.join(out) + '\n'
