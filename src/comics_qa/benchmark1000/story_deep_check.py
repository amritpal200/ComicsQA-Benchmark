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
    if item['family'] in ('state_transition_page', 'temporal_bridge_rare'):
        return errors + _check_v2(item, g, v, lines, ev, spk, drawn, generic, sclosed, dclosed, pos, pid, first)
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


Q_STATE = ('Consider the speaker of "{a}". Find the first page after this line where that speaker is drawn but says nothing. '
           'On which later page does that speaker speak next?')
Q_BRIDGE = ('Consider the speakers of "{a}" (the first speaker) and "{b}" (the second speaker). On the pages strictly between these '
            'two lines, exactly one other character speaks on a page where the first speaker also speaks, and later on a page where '
            'the second speaker also speaks. Who is this character?')


def _readable(x):
    """Readable display form of a visibility record (display-name overlay first), or None."""
    if 'display_name' in x: return x['display_name']
    if x.get('generic') or not x.get('verified_forms'): return None
    if x.get('canonical_visible') and x.get('canonical_name'): return x['canonical_name']
    return sorted(x['verified_forms'], key=lambda f: (-len(f), f))[0]


def _norm_words(text):
    import unicodedata
    t = unicodedata.normalize('NFKC', text).casefold()
    return ' ' + ' '.join(''.join(c if c.isalnum() else ' ' for c in t).split()) + ' '


def _check_v2(item, g, v, lines, ev, spk, drawn, generic, sclosed, dclosed, pos, pid, first):
    errors = []
    if item.get('options'): return ['shape']
    if item['family'] == 'state_transition_page':
        if len(lines) != 1: return ['shape']
        a = lines[0].get('speaker')
        if a is None or a in generic: return ['anchor_speakers']
        if item['question'] != Q_STATE.format(a=lines[0]['quote']): errors.append('question')
        pa = pos[lines[0]['page_id']]
        f = first(pa, lambda p: a in drawn[p] and a not in spk[p], sclosed & dclosed)
        if f is None: return errors + ['no_silent_page']
        gp = first(f, lambda p: a in spk[p], sclosed)
        if gp is None: return errors + ['no_answer_page']
        if gp == first(pa, lambda p: a in spk[p], sclosed): errors.append('silence_adds_nothing')
        if item['answer'] != {'type': 'page', 'value': gp}: errors.append('answer')
        if ev.get('next_pages') != [pid(f), pid(gp)]: errors.append('next_pages')
        return errors
    if len(lines) != 2: return ['shape']
    a, b = lines[0].get('speaker'), lines[1].get('speaker')
    if a is None or b is None or a == b or a in generic or b in generic: return ['anchor_speakers']
    if item['question'] != Q_BRIDGE.format(a=lines[0]['quote'], b=lines[1]['quote']): errors.append('question')
    pa, pb = pos[lines[0]['page_id']], pos[lines[1]['page_id']]
    if pb - pa < 3: errors.append('quote_order')
    inside = range(pa + 1, pb)
    if any(p not in sclosed for p in inside): return errors + ['incomplete_evidence']
    cands = {x for p1 in inside if a in spk[p1] for x in spk[p1] - {a, b} if any(x in spk[p2] and b in spk[p2] for p2 in range(p1 + 1, pb))}
    if len(cands) != 1: return errors + ['bridge_not_unique']
    x = next(iter(cands))
    vis = {r['identity_id']: r for r in v['visibility']}
    name = _readable(vis.get(x, {'generic': True}))
    if x in generic or not name: errors.append('bridge_not_named')
    presence = defaultdict(set)
    for p, ids in drawn.items():
        for c in ids: presence[c].add(p)
    readable = [c for c in presence if c not in generic and c in vis and _readable(vis[c])]
    main = sorted(readable, key=lambda c: (-len(presence[c]), c))[:2]
    if x in main: errors.append('answer_is_main_character')
    forms = sorted((vis.get(x) or {}).get('verified_forms') or [])
    if any(_norm_words(f) in _norm_words(lines[0]['quote'] + ' ' + lines[1]['quote']) for f in forms): errors.append('answer_name_in_quote')
    ans = item['answer']
    if ans.get('type') != 'character' or ans.get('identity_id') != x or ans.get('value') != name or ev.get('bridge') != x: errors.append('answer')
    return errors
