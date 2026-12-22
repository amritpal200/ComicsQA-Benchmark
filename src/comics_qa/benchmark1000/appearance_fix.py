"""Corrects next_appearance questions that the bias check showed to be guessable (appearance_fix.1, 2026-12-23).

'After X appears on page p, on which later page is this character next drawn?' had the answer p + 1 in 72% of the 172
questions. Each such question (except every fourth, so p + 1 stays possible) is replaced by one with the same sentence and
a start page after which a character is really absent for at least one page; same character when possible, else another
named character of the chapter. The answer comes from human character boxes; every page in between has complete character
annotation. Page store; records name what they replace. Checked by appearance_fix_check (separate implementation)."""
import re
from collections import Counter, defaultdict
from pathlib import Path
from .io import digest, publish, separate, stable
from .page_families import ITEM, STORE, Chapter

VERSION = 'appearance_fix.1'
OLD = re.compile(r'After (.+) appears on page (\d+), on which later page is this character next drawn\?')


def gaps(ch):
    """{identity: [(p, q)]}: drawn on p, next drawn on q >= p + 2, all pages between complete and without the character."""
    out = defaultdict(list)
    for x in ch.names:
        on = [i for i, p in enumerate(ch.pages) if x in ch.drawn[p]]
        for a, b in zip(on, on[1:]):
            if b - a >= 2 and all(ch.closed(ch.pages[i], ('char_boxes', 'names')) for i in range(a + 1, b)): out[x].append((a + 1, b + 1))
    return out


def run(bench_root, out, store, proofs):
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from comics_qa.tasks.graph.crl.rich_contract import load_optional
    from .page_families_check import check
    from .release import _names, _proof_items, _question_names, _meta
    from .story_deep import _relaxed, relax_config
    from .story_names import overlay, settings
    names = Path(__file__).resolve().parents[3] / 'configs/benchmark1000/display_names_v2.json'
    cfg = settings({'seed': 0, 'coverage_relax': relax_config(bench_root), 'display_names': str(names)})
    root = Path(bench_root).resolve(); roots = [root / p for p in ('evidence/ckg/v1', 'evidence/name_visibility/v1', 'evidence/ckg3/v1')]
    out = separate(out, roots + [root / 'core', Path(store)])
    source, ok, _ = _proof_items(store, proofs, 'pool')
    todo, taken = defaultdict(list), set()
    for i in source:
        m = OLD.fullmatch(i['question'])
        if not m or i['item_id'] not in ok: continue
        table = _names(str(root), i['chapter_id'], str(names))
        if any(not _meta(table, c)[0] or f not in _meta(table, c)[1] for f, c in _question_names(i)): continue  # not in the release
        todo[i['chapter_id']].append((i, m)); taken.add((i['chapter_id'], m[1], int(m[2])))
    items, kept, n = [], Counter(), 0
    for cid in sorted(todo):
        g, v, pins = load_world(roots[0], roots[1], cid); rich = load_optional(*roots, cid, pins); v = overlay(v, cfg); ch = Chapter(g, v)
        for k in _relaxed(cfg['coverage_relax']):
            if ch.cov.get(k) == 'open': ch.cov[k] = 'closed_assumed'
        free, by_name = gaps(ch), {x: i for i, x in ch.names.items()}
        for old, m in sorted(todo[cid], key=lambda t: t[0]['item_id']):
            if old['answer']['value'] != int(m[2]) + 1: kept['already_later'] += 1; continue
            n += 1
            if n % 4 == 0: kept['kept_next_page'] += 1; continue
            who = next((c for f, c in _question_names(old)), by_name.get(m[1]))
            pool = [(x != who, stable([cfg['seed'], 'af', cid, x, p]), x, p, q) for x, ps in free.items() for p, q in ps if (cid, ch.names[x], p) not in taken]
            if not pool: kept['no_other_start_page'] += 1; continue
            _, _, x, p, q = min(pool); taken.add((cid, ch.names[x], p))
            question = f'After {ch.names[x]} appears on page {p}, on which later page is this character next drawn?'
            core = {'family': 'next_appearance', 'chapter_id': cid, 'question': question, 'answer': {'type': 'page', 'value': q}}
            new = {'schema': ITEM, 'version': VERSION, 'item_id': 'page:' + stable(core), **core, 'split': ch.split, 'options': [], 'answer_format': 'page',
                   'evidence': {'identity_id': x}, 'question_form': None, 'replaces': old['item_id'],
                   'fix': {'version': VERSION, 'old_question': old['question'], 'old_answer': old['answer']['value'], 'answer_changed': True},
                   'reasoning_structure': old.get('reasoning_structure', 'direct'),
                   'complexity': {'necessary_pages': [ch.pages[i - 1] for i in range(p, q + 1)], 'meaningful_hops': 1, 'story_hops': None},
                   'verification': {'proof': 'appearance_fix_checked', 'human': 'pending', 'release': 'pending'}}
            r = check(new, g, v, rich, cfg)
            if r['verified']: items.append(new)
            else: kept['rejected:' + ','.join(r['errors'])] += 1
    config = {'schema': STORE, 'version': VERSION, 'settings': cfg, 'source': {'store': str(store), 'manifest_sha256': digest(Path(store) / 'manifest.json')},
              'code_sha256': {p.name: digest(p) for p in Path(__file__).parent.glob('appearance_fix*.py')}}
    out.mkdir(parents=True, exist_ok=True)
    publish(out / 'config.json', config); publish(out / 'items.json', {'schema': STORE, 'items': items, 'removed': []})
    report = {'schema': STORE, 'version': VERSION, 'items': len(items), 'families': {'next_appearance': len(items)}, 'rejected': 0, 'not_replaced': dict(kept),
              'gap': dict(sorted(Counter(i['answer']['value'] - int(OLD.fullmatch(i['question'])[2]) for i in items).items()))}
    publish(out / 'report.json', report)
    publish(out / 'manifest.json', {'schema': STORE, 'config_sha256': stable(config), 'release_status': 'not_approved',
                                    'outputs_sha256': {x: digest(out / x) for x in ('config.json', 'items.json', 'report.json')}})
    return report
