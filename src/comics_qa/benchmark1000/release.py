"""One benchmark file from all checked stores (step 1 after the 2026-12-01 decision: keep every good question).

Reads completed stores, keeps only items that pass a check made by the current code, applies the display-name rules
to every item (full dataset names; role descriptions and bad name forms excluded), removes exact duplicates, and writes
one release in a single schema:

  <out>/items.jsonl   one item per line (schema comics_qa.benchmark.item.1)
  <out>/report.json   counts per track/category/family/format/split, exclusions by reason
  <out>/manifest.json source manifests, check reports, name config and code hashes; release_status not_approved

Checks:
- story stores: re-checked here with story_families.recheck (always current code);
- pool_fix stores: re-checked here with pool_fix.recheck; each item replaces one pool item (`replaces`), and pool items
  the fix store lists as `removed` are dropped too (corrections, not tags; user decision 2026-12-03);
- page stores (page_families.1, v0.4): re-checked here with page_families.recheck;
- pool / contrast / branch: a proof_validation.1 report (check-proofs) bound to the store's manifest hash.
Page numbers in questions and answers are 1-based positions in the full chapter (page 1 = the chapter's first image).
Source records are never changed.
"""
import json
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path
from .io import digest, publish, read, separate, stable

SCHEMA = 'comics_qa.benchmark.item.1'
VERSION = 'comicsqa.v0.5'  # v0.1: comparison fix; v0.2: name_pages, options_removable/open_answer; v0.3: unnamed-people rule;
# v0.4: pool_fix corrections (count wording/definitions, comparison gap, 4 options for pool character questions), other-series options
STORY_STORE = 'comics_qa.benchmark1000.story_store.1'


def _sources(path):
    doc = read(path)
    if doc.get('schema') != 'comics_qa.benchmark.release_sources.1': raise ValueError('Invalid release source list')
    return doc


@lru_cache(maxsize=64)
def _names(bench_root, chapter_id, names_path):
    """Display-name overlay for one chapter: identity -> (shown name or None, accepted forms, pages where a real form is
    written, full human name, {written form: pages}); pages are 1-based chapter positions."""
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from .story_names import load_overlay, apply
    root = Path(bench_root)
    _, v, _ = load_world(root / 'evidence/ckg/v1', root / 'evidence/name_visibility/v1', chapter_id)
    doc, sha = load_overlay(names_path)
    order = {pid: n for n, pid in enumerate(_chapter_pages(bench_root, chapter_id), 1)}
    out = {}
    for x in apply(v, doc, sha)['visibility']:
        written = (x.get('name_overlay') or {}).get('written_forms')
        if written is None:  # display_names.1: forms from the record's evidence
            written = {}
            for e in v.get('evidence', []):
                if e['evidence_id'] in set(x.get('verified_evidence_ids', [])): written.setdefault(e['form'], []).append(e['page_id'])
        out[x['identity_id']] = (x.get('display_name'), tuple(x.get('verified_forms', [])),
                                 tuple(sorted(order[p] for p in x.get('visible_on_pages', []) if p in order)),
                                 x.get('canonical_name'), {f: sorted({order[p] for p in ps if p in order}) for f, ps in sorted(written.items())})
    return out


def _meta(names, i):
    """(shown name, accepted forms, pages, full name, written forms) with defaults for short test tuples."""
    t = tuple(names.get(i, ())) + (None, (), (), None, {})[len(names.get(i, ())):]
    return t[0], t[1], t[2], t[3] or t[0], t[4]


def _story_items(root, bench_root):
    from .story_families import load, recheck
    items = load(root); check = recheck(bench_root, root)
    ok = {r['item_id'] for r in check['items'] if r['verified']}
    return items, ok, {'verified': check['verified'], 'rejected': check['rejected'], 'store_manifest_sha256': check['store_manifest_sha256']}


def _fix_items(root, bench_root):
    from .pool_fix import load, recheck
    items, removed = load(root); check = recheck(bench_root, root)
    ok = {r['item_id'] for r in check['items'] if r['verified']}
    return items, ok, {'verified': check['verified'], 'rejected': check['rejected'], 'store_manifest_sha256': check['store_manifest_sha256'],
                       'removed': len(removed)}, removed


def _page_items(root, bench_root):
    from .page_families import load, recheck
    items = load(root); check = recheck(bench_root, root)
    ok = {r['item_id'] for r in check['items'] if r['verified']}
    return items, ok, {'verified': check['verified'], 'rejected': check['rejected'], 'store_manifest_sha256': check['store_manifest_sha256']}


def _proof_items(root, check_path, kind):
    root = Path(root); check = read(check_path)
    if check.get('schema') != 'comics_qa.benchmark1000.proof_validation.1' or check.get('store_manifest_sha256') != digest(root / 'manifest.json'):
        raise ValueError('Proof report is not bound to this store: ' + str(check_path))
    if kind == 'pool':
        index = read(root / 'index.json')
        items = [read(root / 'records' / (g['representative_sha256'] + '.json')) for g in index['groups']]
    else:
        items = [read(p) for p in sorted((root / 'candidates').glob('*.json'))]
    ok = {r['item_id'] for r in check['items'] if r.get('proof') == 'verified'} | \
         {r['item_sha256'] for r in check['items'] if r.get('proof') == 'verified'}
    return items, ok, {'verified': check.get('verified'), 'rejected': check.get('rejected'), 'store_manifest_sha256': check['store_manifest_sha256']}


def _question_names(item):
    """(form, identity_id) pairs a question displays, for records that record them."""
    legacy = item.get('legacy') or {}
    return [(n['form'], n['identity_id']) for n in legacy.get('names_in_question', []) if n.get('identity_id')]


def _answer(item, names):
    """Normalized answer, or (None, reason)."""
    a, fmt = item['answer'], item['answer_format']
    t, v = a.get('type'), a.get('value')
    if t in ('character', 'char'):
        ident = a.get('identity_id') or a.get('ref')  # free generation stores the character as 'ref'
        name, forms, _, full, written = _meta(names, ident)
        if not name: return None, 'answer_name_not_usable'
        # v0.4: value = name as the chapter writes it; full_name = human ground truth; written_forms = form -> pages
        return {'format': 'character', 'value': name, 'accepted_forms': list(forms), 'identity_id': ident,
                'full_name': full, 'written_forms': written}, None
    if t == 'character_set':  # multi-answer (2026-12-03): every name must be usable
        got = [_meta(names, i) for i in a['identity_ids']]
        if any(not m[0] for m in got): return None, 'answer_name_not_usable'
        return {'format': 'character_list', 'value': [m[0] for m in got], 'accepted_forms': [list(m[1]) for m in got],
                'identity_ids': list(a['identity_ids']), 'full_names': [m[3] for m in got], 'written_forms': [m[4] for m in got]}, None
    if t == 'choice': return {'format': 'choice', 'value': v}, None
    if t in ('sequence',) and fmt == 'multi_part': return {'format': 'letters_per_line', 'value': v}, None
    if t == 'sequence' and all(isinstance(x, str) for x in v):
        if not all(len(x) == 1 and x.isupper() for x in v): return None, 'answer_line_sequence_not_scorable'  # free-generation line lists
        return {'format': 'order', 'value': v}, None
    if t in ('sequence', 'set') and all(isinstance(x, int) for x in v):
        return {'format': 'set' if t == 'set' or fmt == 'set' else 'order', 'value': v}, None
    if t in ('int', 'count'): return {'format': 'count', 'value': v}, None
    if t == 'page': return {'format': 'page', 'value': v}, None
    if t == 'cmp': return {'format': 'comparison', 'value': {'equal': 'same', 'less': 'fewer', 'greater': 'more'}.get(v, v)}, None
    if t == 'bool': return {'format': 'yes_no', 'value': 'yes' if v else 'no'}, None
    if t == 'line': return {'format': 'line', 'value': v}, None
    return None, 'answer_format_unknown:' + str(t)


# Families whose options can be removed: the open answer stays unique and readable (decision 2026-12-01).
OPEN_OK = {'quote_speaker_choice': 'speaker of the quoted line is unique (human link) and has a readable name',
           'next_line_speaker': 'speaker of the next line is unique and has a readable name',
           'name_trap': 'speaker is unique and readable; the name trap is lost without options',
           'speaker_table': 'each line has one readable speaker'}
CHOICE_UNNAMED = 'options were added because unnamed people are drawn on the answer pages; without them the answer is ambiguous'
OPEN_NO = {'conversation_partner': CHOICE_UNNAMED, 'next_speech_partner': CHOICE_UNNAMED, 'shared_character': CHOICE_UNNAMED,
           'clue_puzzle': CHOICE_UNNAMED, 'character_constraints': CHOICE_UNNAMED,
           'event_actor_choice': 'wrong options were chosen as characters not on the page; the description alone was not checked to single out one character',
           'line_of_character': 'answer is one of the shown lines or "says nothing"',
           'same_speaker': 'answer is one of the shown lines', 'clue_puzzle_line': 'answer is one of the shown lines',
           'quote_order': 'options are the lines to order', 'event_order': 'options are the moments to order',
           'quote_order_long': 'options are the lines to order', 'event_order_long': 'options are the moments to order',
           'clue_puzzle_line_long': 'answer is one of the shown lines',
           'page_line_order': 'options are the lines to order'}


def _open_answer(item, names):
    """(removable, reason, open answer or None) for items with options; (None, None, None) without options."""
    if not item.get('options'): return None, None, None
    fam = item.get('family') or (item.get('legacy') or {}).get('family')
    if fam in OPEN_NO: return False, OPEN_NO[fam], None
    if fam not in OPEN_OK: return False, 'not reviewed for open answers', None
    by_letter = {o['letter']: o.get('identity_id') for o in item['options']}
    def char(i):
        name, forms, _, full, written = _meta(names, i)
        return None if not name else {'value': name, 'accepted_forms': list(forms), 'identity_id': i, 'full_name': full, 'written_forms': written}
    if fam == 'speaker_table':
        per = [char(by_letter.get(x)) for x in item['answer']['value']]
        if None in per: return False, 'a speaker name is not usable', None
        return True, OPEN_OK[fam], {'format': 'character_per_line', 'value': [c['value'] for c in per],
                                    'accepted_forms': [c['accepted_forms'] for c in per], 'full_names': [c['full_name'] for c in per],
                                    'written_forms': [c['written_forms'] for c in per]}
    c = char(by_letter.get(item['answer']['value']))
    if c is None: return False, 'answer name not usable', None
    return True, OPEN_OK[fam], {'format': 'character', **c}


def _shown_names(item, answer, names):
    """Displayed character name -> pages (1-based) where that name (or a real part of it) is written in the chapter."""
    return {n: list(_meta(names, i)[2]) if i else [] for n, i in _shown_ids(item, answer, names).items()}


def _name_record(item, answer, names):
    """v0.4 (user request 2026-12-04): for every name shown in the question, options or answer: the human full name,
    the name as the chapter writes it, and each written form with the pages where both OCR models read it."""
    out = {}
    for n, i in _shown_ids(item, answer, names).items():
        if i is None: out[n] = {'other_series': True, 'written_forms': {}, 'pages': []}; continue
        shown, _, pages, full, written = _meta(names, i)
        out[n] = {'full_name': full, 'chapter_name': shown, 'written_forms': written, 'pages': list(pages)}
    return out


def _shown_ids(item, answer, names):
    """Displayed character name -> identity (None for other-series options)."""
    out = {}
    outside = re.sub(r'"[^"]*"', ' ', item['question']) + ' ' + ' '.join(o.get('text', '') for o in item.get('options') or [] if o.get('identity_id'))
    for i in names:
        name = _meta(names, i)[0]
        if name and re.search(r'(?<![\w])' + re.escape(name) + r'(?![\w])', outside): out[name] = i
    for form, i in _question_names(item):
        name = _meta(names, i)[0]
        if name: out[name] = i
    if answer.get('format') == 'character': out[answer['value']] = answer['identity_id']
    if answer.get('format') == 'character_list':
        for n, i in zip(answer['value'], answer['identity_ids']): out[n] = i
    for o in item.get('options') or []:  # other-series wrong options: provably written nowhere in the chapter
        if o.get('other_series'): out[o['text']] = None
    return dict(sorted(out.items()))


def build(sources_path, bench_root, out, names_path, wordings_path=None, wording_seed=0):
    from .story_profile import profile
    bench_root = Path(bench_root).resolve(); names_path = str(Path(names_path).resolve())
    plan = _sources(sources_path)
    roots = [Path(s['store']).resolve() for s in plan['sources']]
    out = separate(out, roots + [bench_root / 'evidence', bench_root / 'core'])
    excluded, seen, rows, source_info, pair_of = Counter(), {}, [], [], {}
    # Pool items corrected (or found uncorrectable) by a pool_fix store are replaced, whatever the fix item's own check says.
    fixes = {s['name']: _fix_items(Path(s['store']).resolve(), bench_root) for s in plan['sources'] if s['kind'] == 'pool_fix'}
    replaced = {i['replaces']: (n, 'replaced') for n, f in fixes.items() for i in f[0]} | \
               {r['item_id']: (n, 'removed:' + r['reason']) for n, f in fixes.items() for r in f[3]}
    # Older rule-like questions rewritten in natural wording (P3): the page store names the records it replaces.
    for s in plan['sources']:
        if s['kind'] == 'page':
            doc = read(Path(s['store']) / 'items.json')
            replaced.update({i['replaces']: (s['name'], 'replaced') for i in doc['items'] if i.get('replaces')})
            replaced.update({r['item_id']: (s['name'], 'removed:' + r['reason'].split(':')[0]) for r in doc.get('removed', [])})
    for s in plan['sources']:
        root = Path(s['store']).resolve()
        if s['kind'] == 'story':
            items, ok, info = _story_items(root, bench_root)
        elif s['kind'] == 'pool_fix':
            items, ok, info, _ = fixes[s['name']]
        elif s['kind'] == 'page':
            items, ok, info = _page_items(root, bench_root)
        else:
            items, ok, info = _proof_items(root, s['check'], s['kind'])
        source_info.append({'name': s['name'], 'store': str(root), 'kind': s['kind'], 'track': s['track'],
                            'store_manifest_sha256': digest(root / 'manifest.json'),
                            'check': info, 'check_report_sha256': digest(s['check']) if s.get('check') else None})
        # Contrast-pair members first, so an exact duplicate keeps the pair intact and drops the standalone copy.
        for item in sorted(items, key=lambda i: 'contrast' not in i):
            if s['kind'] in ('pool', 'proof') and item['item_id'] in replaced:
                excluded[s['name'] + ':' + replaced[item['item_id']][1] + '_by:' + replaced[item['item_id']][0]] += 1; continue
            if item['item_id'] not in ok and stable(item) not in ok: excluded[s['name'] + ':failed_check'] += 1; continue
            if item.get('admission') == 'proposal': excluded[s['name'] + ':unadmitted'] += 1; continue
            names = _names(str(bench_root), item['chapter_id'], names_path)
            bad = [f for f, i in _question_names(item) if not _meta(names, i)[0] or f not in _meta(names, i)[1]]
            if bad: excluded[s['name'] + ':question_name_not_usable'] += 1; continue
            answer, why = _answer(item, names)
            if answer is None: excluded[s['name'] + ':' + why] += 1; continue
            key = stable([item['chapter_id'], ' '.join(item['question'].split()).lower(), answer['value']])
            if key in seen: excluded[s['name'] + ':duplicate_of:' + seen[key]] += 1; continue
            seen[key] = s['name']
            p = profile(item)
            flags = (item.get('verification') or {}).get('flags', [])
            human = (item.get('verification') or {}).get('human') == 'required' or 'needs_human_verification' in flags
            tags = sorted({t for t in item.get('reasoning_tags', []) if t == 'long_relational'} |
                          ({'contrast_pair'} if 'contrast' in item or p['content_category'] == 'contrast' else set()) |
                          ({'shortcut:' + p['shortcut']} if p.get('shortcut') else set()) |
                          ({'procedural_wording'} if p['wording_style'] == 'procedural' else set()) |
                          ({'page_number_in_question'} if p['page_reference'] else set()) |
                          ({'needs_uniqueness_check'} if 'needs_uniqueness_check' in flags else set()) |
                          # questions added later carry their batch and kind, so they can be separated (user request 2026-12-03)
                          ({'added:' + item['addition']['batch'], item['addition']['kind']} if item.get('addition') else set()))
            complexity = item.get('complexity') or {}
            pos = {pid: n for n, pid in enumerate(_chapter_pages(str(bench_root), item['chapter_id']), 1)}
            pages = [pos[x] for x in complexity.get('necessary_pages') or [] if x in pos]
            options = [{'letter': o['letter'], 'text': o['text']} for o in item.get('options') or [] if 'letter' in o]
            removable, why_open, open_answer = _open_answer(item, names)
            # The ID is built from the canonical question, so it stays stable when a wording version changes the display.
            core = {'chapter_id': item['chapter_id'], 'question': item['question'], 'options': options, 'answer': answer}
            if item.get('contrast'): pair_of['cqa:' + stable(core)[:24]] = item['contrast'].get('pair_id')
            rows.append({'schema': SCHEMA, 'version': VERSION, 'id': 'cqa:' + stable(core)[:24], **core,
                         'split': item['split'], 'track': s['track'] if item.get('track') != 'experimental' else 'experimental',
                         'category': p['content_category'], 'family': item.get('family') or (item.get('legacy') or {}).get('family') or item.get('primary_group'),
                         'question_form': item.get('question_form'), 'tags': tags,
                         'complexity': {'necessary_pages': pages, 'story_hops': complexity.get('story_hops'), 'depth': p.get('depth')},
                         'needs_human_verification': human, 'uses_model_facts': item.get('uses_model_facts') or (['event_descriptions'] if str(item.get('family')).startswith('event_') else []),
                         'name_pages': _shown_names(item, answer, names), 'names': _name_record(item, answer, names),
                         'options_removable': removable, 'options_removable_reason': why_open, 'open_answer': open_answer,
                         'source': {'store': s['name'], 'item_id': item['item_id'], **({'replaces': item['replaces']} if item.get('replaces') else {})}})
    wording_report = None
    if wordings_path:  # plan P1: display wordings on checked items; canonical question kept (wording.py)
        from .wording import apply as apply_wordings
        wording_report = apply_wordings(rows, wordings_path, wording_seed, unit_of=lambda r: pair_of.get(r['id']) or r['source']['item_id'])
    rows.sort(key=lambda r: (r['track'], r['chapter_id'], r['category'], r['id']))
    if len({r['id'] for r in rows}) != len(rows): raise ValueError('Release ID collision')
    out.mkdir(parents=True, exist_ok=True)
    (out / 'items.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False, sort_keys=True) + '\n' for r in rows))
    def count(f): return dict(sorted(Counter(f(r) for r in rows).items()))
    report = {'schema': 'comics_qa.benchmark.release_report.1', 'version': VERSION, 'items': len(rows),
              'tracks': count(lambda r: r['track']), 'categories': count(lambda r: r['category']),
              'categories_official': dict(sorted(Counter(r['category'] for r in rows if r['track'] == 'official').items())),
              'families': count(lambda r: r['family']), 'answer_formats': count(lambda r: r['answer']['format']),
              'splits': count(lambda r: r['split']), 'chapters': len({r['chapter_id'] for r in rows}),
              'long_relational': sum('long_relational' in r['tags'] for r in rows),
              'needs_human_verification': sum(r['needs_human_verification'] for r in rows),
              'tags': dict(sorted(Counter(t for r in rows for t in r['tags']).items())),
              'excluded': dict(sorted(excluded.items())), 'page_numbering': '1-based position in the full chapter',
              'options_removable': count(lambda r: str(r['options_removable'])),
              'not_included': plan.get('not_included', {}), 'wordings': wording_report}
    publish(out / 'report.json', report)
    publish(out / 'manifest.json', {'schema': 'comics_qa.benchmark.release_manifest.1', 'version': VERSION, 'sources': source_info,
                                    'sources_plan_sha256': digest(sources_path), 'display_names_sha256': digest(names_path),
                                    'wordings_sha256': digest(wordings_path) if wordings_path else None, 'wording_seed': wording_seed if wordings_path else None,
                                    'items_sha256': digest(out / 'items.jsonl'), 'report_sha256': digest(out / 'report.json'),
                                    'code_sha256': {p.name: digest(p) for p in Path(__file__).parent.glob('*.py')},
                                    'release_status': 'not_approved'})
    return report


@lru_cache(maxsize=64)
def _chapter_pages(bench_root, chapter_id):
    for raw in (Path(bench_root) / 'core/v1/chapters.jsonl').read_text().splitlines():
        c = json.loads(raw)
        if c['chapter_id'] == chapter_id: return tuple(c['page_ids'])
    raise ValueError('Unknown chapter ' + chapter_id)


