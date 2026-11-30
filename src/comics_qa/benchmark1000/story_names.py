"""Display-name overlay (display_names.1), opt-in with cfg['display_names'] = path to a reviewed config.

Without it every store builds and re-checks exactly as before (CKG-2 v1 forms, longest visible form shown).
With it, each chapter's CKG-2 v1 visibility records are rewritten in memory, deterministically:
- a character is usable only if it is a real name (not in the reviewed `descriptive` list) and its full name or a
  real name part was verified by both OCR models anywhere in its chapter; stopwords and blocked words never count;
- `display_name` is always the full dataset name; name parts are never shown;
- `verified_forms` becomes the accepted answer forms: full name + parts unique to that character in the chapter
  (so name-leak checks also see every accepted form); unusable characters get none and drop out of name questions.
The original v1 forms are kept under `name_overlay`. CKG-2/CKG-3 files on disk are not changed.
"""
import hashlib
import json
import re
from pathlib import Path

SCHEMA = 'comics_qa.benchmark1000.display_names.1'


def load_overlay(path, expected_sha256=None):
    raw = Path(path).read_bytes(); sha = hashlib.sha256(raw).hexdigest()
    if expected_sha256 and sha != expected_sha256: raise ValueError('Display-name config changed since the store was built')
    doc = json.loads(raw)
    if doc.get('schema') != SCHEMA: raise ValueError('Invalid display-name config')
    return doc, sha


def parts(name):
    return [p for p in re.split(r"[\s\-]+", name or '') if sum(c.isalnum() for c in p) >= 2]


def apply(v, doc, sha):
    stop = {w.casefold() for w in doc['stopwords']} | {w.casefold() for w in doc['blocked_parts']['words']}
    descriptive = set(doc['descriptive']['identities'])
    records = v['visibility']
    owners = {}
    for x in records:
        for p in parts(x.get('canonical_name')): owners.setdefault(p.casefold(), set()).add(x['identity_id'])

    def real(form, x):
        return form == x['canonical_name'] or (form.casefold() not in stop and owners.get(form.casefold(), {x['identity_id']}) == {x['identity_id']})

    form_of = {e['evidence_id']: e['form'] for e in v.get('evidence', [])}
    out = []
    for x in records:
        if x.get('generic'):
            out.append(x); continue
        kind = 'descriptive' if x['identity_id'] in descriptive else 'name'
        evidence = sorted(f for f in x.get('verified_forms', []) if real(f, x))
        usable = kind == 'name' and bool(evidence)
        accepted = sorted({x['canonical_name'], *(p for p in parts(x['canonical_name']) if real(p, x))}) if usable else []
        ids = [i for i in x.get('verified_evidence_ids', []) if form_of.get(i) in evidence] if usable else []
        out.append({**x, 'verified_forms': accepted, 'display_name': x['canonical_name'] if usable else None,
                    'verified_evidence_ids': ids, 'visible_on_pages': sorted({e['page_id'] for e in v.get('evidence', []) if e['evidence_id'] in ids}),
                    'name_overlay': {'version': doc['version'], 'kind': kind, 'usable': usable, 'visible_evidence_forms': evidence,
                                     'v1_verified_forms': x.get('verified_forms', [])}})
    return {**v, 'visibility': out, 'display_names': {'version': doc['version'], 'sha256': sha}}


def overlay(v, cfg):
    """Apply the overlay named in cfg (no-op when absent)."""
    if not cfg.get('display_names'): return v
    doc, sha = load_overlay(cfg['display_names'], cfg.get('display_names_sha256'))
    return apply(v, doc, sha)


def settings(overrides):
    """Pin the config hash into the settings when a display-name config is requested."""
    overrides = dict(overrides or {})
    if overrides.get('display_names'):
        overrides['display_names'] = str(Path(overrides['display_names']).resolve())
        overrides['display_names_sha256'] = load_overlay(overrides['display_names'])[1]
    return overrides
