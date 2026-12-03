"""Wrong options from other series (outside_names.1; user decision 2026-12-03), opt-in with cfg['outside_names'].

When a 4-option question cannot get three wrong options from its own chapter, the missing ones are filled with
well-known characters of *other* series of the dataset. Such a character cannot be drawn in the chapter, so the option
is provably wrong. Same-series characters are never used: an unnamed person on the page could be one of them.

An outside name is allowed in a chapter only if none of its words (and no word of the full name) is written anywhere in
the chapter: every OCR reading (consensus, MAGI, PaddleOCR) of every text box and every dataset name of the chapter's
characters is searched. Example: Bakuman shows Jump covers, so "One Piece" or "Naruto" may be written in it.

The list itself is built once from the display-name overlay (`build`) and pinned by sha256 in the run settings.
"""
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

SCHEMA = 'comics_qa.benchmark1000.outside_names.1'
VERSION = 'outside_names.1'


def series_of(identity_or_chapter):
    return identity_or_chapter.split('__')[0]


def words(text):
    return {w for w in re.findall(r'[^\W_]+', unicodedata.normalize('NFKC', text or '').casefold()) if len(w) >= 2}


def chapter_words(transcripts, visibility):
    """Every word written in the chapter (all three readings of every text box) and in its characters' dataset names."""
    out = set()
    for t in transcripts:
        for raw in (t.get('consensus'), t.get('magi_text'), t.get('paddle_text')): out |= words(raw)
    for x in visibility: out |= words(x.get('canonical_name'))
    return out


@lru_cache(maxsize=4)
def load(path, expected_sha256=None):
    raw = Path(path).read_bytes(); sha = hashlib.sha256(raw).hexdigest()
    if expected_sha256 and sha != expected_sha256: raise ValueError('Outside-name list changed since the store was built')
    doc = json.loads(raw)
    if doc.get('schema') != SCHEMA: raise ValueError('Invalid outside-name list')
    return doc


def allowed(cfg, chapter_id, written):
    """identity -> name of outside characters usable as wrong options in this chapter (empty when not configured)."""
    if not cfg.get('outside_names'): return {}
    doc = load(cfg['outside_names'], cfg.get('outside_names_sha256'))
    return {e['identity_id']: e['name'] for e in doc['names']
            if e['series'] != series_of(chapter_id) and not (words(e['name']) & written)}


def settings(overrides):
    overrides = dict(overrides or {})
    if overrides.get('outside_names'):
        path = Path(overrides['outside_names']).resolve()
        overrides['outside_names'] = str(path)
        overrides['outside_names_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    return overrides


def build(bench_root, names_path, out, per_series=3, min_pages=10):
    """The most drawn usable named characters of every series (pages drawn over both chapters, at least min_pages), with
    full display names; all-caps dataset names are title-cased so they do not stand out among the options."""
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from .io import read
    from .story_names import load_overlay, apply
    root = Path(bench_root).resolve(); doc, sha = load_overlay(names_path)
    chapters = sorted(read(root / 'evidence/ckg/v1/manifest.json')['config']['chapters'])
    pages, name = Counter(), {}
    for cid in chapters:
        g, v, _ = load_world(root / 'evidence/ckg/v1', root / 'evidence/name_visibility/v1', cid)
        drawn = defaultdict(set)
        for f in g['facts']:
            if f['rel'] == 'present' and f['origin'] in ('H', 'V') and f['answer_eligible']: drawn[f['args'][0]].add(f['args'][1])
        for x in apply(v, doc, sha)['visibility']:
            if x.get('display_name'): pages[x['identity_id']] += len(drawn[x['identity_id']]); name[x['identity_id']] = x['display_name']
    by_series = defaultdict(list)
    for i in sorted(name, key=lambda i: (-pages[i], i)): by_series[series_of(i)].append(i)
    shown = lambda n: n.title() if n.isupper() else n
    names = [{'identity_id': i, 'series': s, 'name': shown(name[i]), 'pages_drawn': pages[i]}
             for s in sorted(by_series) for i in [i for i in by_series[s] if pages[i] >= min_pages][:per_series]]
    result = {'schema': SCHEMA, 'version': VERSION, 'per_series': per_series, 'min_pages': min_pages, 'display_names_sha256': sha,
              'rule': 'most drawn usable named characters per series (pages drawn over both chapters, >= min_pages); full dataset names, all-caps title-cased',
              'names': names}
    out = Path(out)
    text = json.dumps(result, indent=1, ensure_ascii=False) + '\n'
    if out.exists() and out.read_text() != text: raise ValueError('Existing outside-name list differs; choose a new output')
    out.write_text(text)
    return {'names': len(names), 'series': len(by_series)}
