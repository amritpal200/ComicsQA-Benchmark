"""One benchmark file from all checked stores (step 1 after the 2026-12-01 decision: keep every good question).

Reads completed stores, keeps only items that pass a check made by the current code, applies the display-name rules
to every item (full dataset names; role descriptions and bad name forms excluded), removes exact duplicates, and writes
one release in a single schema:

  <out>/items.jsonl   one item per line (schema comics_qa.benchmark.item.1)
  <out>/report.json   counts per track/category/family/format/split, exclusions by reason
  <out>/manifest.json source manifests, check reports, name config and code hashes; release_status not_approved

Checks:
- story stores: re-checked here with story_families.recheck (always current code);
- pool / contrast / branch: a proof_validation.1 report (check-proofs) bound to the store's manifest hash.
Page numbers in questions and answers are 1-based positions in the full chapter (page 1 = the chapter's first image).
Source records are never changed.
"""
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path
from .io import digest, publish, read, separate, stable

SCHEMA = 'comics_qa.benchmark.item.1'
VERSION = 'comicsqa.v0.1'  # v0.1: comparison 'equal'->'same', free-generation line sequences excluded
STORY_STORE = 'comics_qa.benchmark1000.story_store.1'


def _sources(path):
    doc = read(path)
    if doc.get('schema') != 'comics_qa.benchmark.release_sources.1': raise ValueError('Invalid release source list')
    return doc


@lru_cache(maxsize=64)
def _names(bench_root, chapter_id, names_path):
    """Display-name overlay for one chapter: identity -> (display name or None, accepted forms)."""
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from .story_names import load_overlay, apply
    root = Path(bench_root)
    _, v, _ = load_world(root / 'evidence/ckg/v1', root / 'evidence/name_visibility/v1', chapter_id)
    doc, sha = load_overlay(names_path)
    return {x['identity_id']: (x.get('display_name'), tuple(x.get('verified_forms', []))) for x in apply(v, doc, sha)['visibility']}


def _story_items(root, bench_root):
    from .story_families import load, recheck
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
        name, forms = names.get(ident, (None, ()))
        if not name: return None, 'answer_name_not_usable'
        return {'format': 'character', 'value': name, 'accepted_forms': list(forms), 'identity_id': ident}, None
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


def build(sources_path, bench_root, out, names_path):
    from .story_profile import profile
    bench_root = Path(bench_root).resolve(); names_path = str(Path(names_path).resolve())
    plan = _sources(sources_path)
    roots = [Path(s['store']).resolve() for s in plan['sources']]
    out = separate(out, roots + [bench_root / 'evidence', bench_root / 'core'])
    excluded, seen, rows, source_info = Counter(), {}, [], []
    for s in plan['sources']:
        root = Path(s['store']).resolve()
        if s['kind'] == 'story':
            items, ok, info = _story_items(root, bench_root)
        else:
            items, ok, info = _proof_items(root, s['check'], s['kind'])
        source_info.append({'name': s['name'], 'store': str(root), 'kind': s['kind'], 'track': s['track'],
                            'store_manifest_sha256': digest(root / 'manifest.json'),
                            'check': info, 'check_report_sha256': digest(s['check']) if s.get('check') else None})
        # Contrast-pair members first, so an exact duplicate keeps the pair intact and drops the standalone copy.
        for item in sorted(items, key=lambda i: 'contrast' not in i):
            if item['item_id'] not in ok and stable(item) not in ok: excluded[s['name'] + ':failed_check'] += 1; continue
            if item.get('admission') == 'proposal': excluded[s['name'] + ':unadmitted'] += 1; continue
            names = _names(str(bench_root), item['chapter_id'], names_path)
            bad = [f for f, i in _question_names(item) if not names.get(i, (None,))[0] or f not in names[i][1]]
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
                          ({'needs_uniqueness_check'} if 'needs_uniqueness_check' in flags else set()))
            complexity = item.get('complexity') or {}
            pos = {pid: n for n, pid in enumerate(_chapter_pages(str(bench_root), item['chapter_id']), 1)}
            pages = [pos[x] for x in complexity.get('necessary_pages') or [] if x in pos]
            options = [{'letter': o['letter'], 'text': o['text']} for o in item.get('options') or [] if 'letter' in o]
            core = {'chapter_id': item['chapter_id'], 'question': item['question'], 'options': options, 'answer': answer}
            rows.append({'schema': SCHEMA, 'version': VERSION, 'id': 'cqa:' + stable(core)[:24], **core,
                         'split': item['split'], 'track': s['track'] if item.get('track') != 'experimental' else 'experimental',
                         'category': p['content_category'], 'family': item.get('family') or (item.get('legacy') or {}).get('family') or item.get('primary_group'),
                         'question_form': item.get('question_form'), 'tags': tags,
                         'complexity': {'necessary_pages': pages, 'story_hops': complexity.get('story_hops'), 'depth': p.get('depth')},
                         'needs_human_verification': human, 'uses_model_facts': item.get('uses_model_facts', []),
                         'source': {'store': s['name'], 'item_id': item['item_id']}})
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
              'not_included': plan.get('not_included', {})}
    publish(out / 'report.json', report)
    publish(out / 'manifest.json', {'schema': 'comics_qa.benchmark.release_manifest.1', 'version': VERSION, 'sources': source_info,
                                    'sources_plan_sha256': digest(sources_path), 'display_names_sha256': digest(names_path),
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
