"""Independent checker for story_deep.1 (joint_speaker_switch, derived_interval). Does not import story_deep.

Recomputes every step from the pinned H/V facts and coverage of one chapter:
- page speaker sets from ALL spoken_by links (text -> character box -> identity); a link to a box without identity makes
  the page's speakers unknown (not closed);
- drawings from `present` facts; generic (unnamed) identities from the chapter's Character nodes;
- coverage closed by status, plus pages relaxed by cfg['coverage_relax'] (only the listed CKG-0 issue codes, file hash
  pinned) - re-derived here from the issues file;
then the first joint speaking page, the unique other speaker, the answer page (or interval count), the shortcut tests
and the exact question text.
"""
import json
from collections import defaultdict

CLOSED = ('closed_assumed', 'closed_audited', 'closed_verified')
Q_JOINT = ('Consider the speakers of "{a}" and "{b}". Find the first page after both lines where both of these speakers speak. '
           'Exactly one other character also speaks on that page.')
Q_END = {'speaks': ' On which later page does that character speak next?', 'drawn': ' On which later page is that character next drawn?'}
Q_DERIVED = ('Consider the speakers of "{a}" (the first speaker) and "{b}" (the second speaker). Find the first page after both lines '
             'where both speakers speak. Then find the first later page where the first speaker speaks and the second speaker is '
             'not drawn. How many different characters speak on the pages strictly between those two pages? Count the two speakers '
             'too if they speak there.')


def _sha(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
    return h.hexdigest()


def _closed_sets(g, relax):
    ok = set()
    if relax:
        if _sha(relax['issues']) != relax['issues_sha256']: raise ValueError('issues file changed')
        codes = defaultdict(set)
        with open(relax['issues'], encoding='utf-8') as f:
            for line in f:
                r = json.loads(line)
                for fam in r['families']: codes[(r['page_id'], fam)].add(r['code'])
        ok = {k for k, c in codes.items() if c <= set(relax['codes'])}
    status = {}
    for c in g['coverage']:
        s = c.get('status')
        status[(c['page_id'], c['family'])] = s in CLOSED or (s == 'open' and (c['page_id'], c['family']) in ok)
    return lambda page, fams: all(status.get((page, f), False) for f in fams)


def _index(g, facts):
    pos = {p: i + 1 for i, p in enumerate(g['page_ids'])}
    char = {f['args'][0]: f['args'][1] for f in facts.values() if f['rel'] == 'is_char'}
    page_of = {f['args'][0]: f['args'][1] for f in facts.values() if f['rel'] == 'on_page'}
    spk, unknown, drawn = defaultdict(set), set(), defaultdict(set)
    for f in facts.values():
        if f['rel'] == 'spoken_by' and f['args'][0] in page_of:
            p = pos[page_of[f['args'][0]]]
            if f['args'][1] in char: spk[p].add(char[f['args'][1]])
            else: unknown.add(p)
        elif f['rel'] == 'present': drawn[pos[f['args'][1]]].add(f['args'][0])
    return pos, spk, unknown, drawn


def check_deep(item, g, v, facts, lines, cfg):
    errors = []
    ev = item.get('evidence', {})
    closed = _closed_sets(g, cfg.get('coverage_relax'))
    pos, spk, unknown, drawn = _index(g, facts)
    n = len(g['page_ids']); pid = lambda p: g['page_ids'][p - 1]
    generic = {x['id'] for x in g['nodes'] if x['type'] == 'Character' and x.get('generic')}
    sclosed = {p for p in range(1, n + 1) if closed(pid(p), ('text_boxes', 'speaker_links')) and p not in unknown}
    dclosed = {p for p in range(1, n + 1) if closed(pid(p), ('char_boxes', 'names'))}

    def first(start, test, need):
        for p in range(start + 1, n + 1):
            if p not in need: return None
            if test(p): return p
        return None
    if len(lines) != 2 or item.get('options'): return errors + ['shape']
    a, b = lines[0].get('speaker'), lines[1].get('speaker')
    if a is None or b is None or a == b or a in generic or b in generic: return errors + ['anchor_speakers']
    pa, pb = pos[lines[0]['page_id']], pos[lines[1]['page_id']]
    if item['family'] == 'joint_speaker_switch':
        rel = ev.get('relation')
        if item['question'] != Q_JOINT.format(a=lines[0]['quote'], b=lines[1]['quote']) + Q_END.get(rel, '?'): errors.append('question')
        if (pa, lines[0]['text_id']) > (pb, lines[1]['text_id']): errors.append('quote_order')
        s = first(max(pa, pb), lambda p: a in spk[p] and b in spk[p], sclosed)
        if s is None: return errors + ['no_joint_page']
        others = spk[s] - {a, b}
        if len(others) != 1 or next(iter(others)) in generic: return errors + ['switch_not_unique']
        c = next(iter(others))
        if ev.get('switch_to') != c: errors.append('switch_identity')
        if rel == 'speaks': want = first(s, lambda p: c in spk[p], sclosed); follow = [first(s, lambda p, x=x: x in spk[p], sclosed) for x in (a, b)]
        elif rel == 'drawn': want = first(s, lambda p: c in drawn[p], dclosed); follow = [first(s, lambda p, x=x: x in drawn[p], dclosed) for x in (a, b)]
        else: return errors + ['relation']
        if want is None: return errors + ['no_answer_page']
        if want in follow: errors.append('shortcut_follow_A_or_B')
        if item['answer'] != {'type': 'page', 'value': want}: errors.append('answer')
        if ev.get('next_pages') != [pid(s), pid(want)]: errors.append('next_pages')
    elif item['family'] == 'derived_interval':
        if item['question'] != Q_DERIVED.format(a=lines[0]['quote'], b=lines[1]['quote']): errors.append('question')
        if pa > pb: errors.append('quote_order')
        s = first(pb, lambda p: a in spk[p] and b in spk[p], sclosed)
        if s is None: return errors + ['no_joint_page']
        e = first(s, lambda p: a in spk[p] and b not in drawn[p], sclosed & dclosed)
        if e is None or e <= s + 1: return errors + ['no_interval']
        inner = set().union(*[spk[p] for p in range(s + 1, e)])
        if not inner: errors.append('empty_interval')
        if inner & generic: errors.append('unnamed_speaker_inside')
        if item['answer'] != {'type': 'count', 'value': len(inner)}: errors.append('answer')
        if ev.get('next_pages') != [pid(s), pid(e)]: errors.append('next_pages')
    else:
        errors.append('family')
    return errors
