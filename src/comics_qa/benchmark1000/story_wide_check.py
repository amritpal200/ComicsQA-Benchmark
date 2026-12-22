"""Independent checker for story_wide.1. Does not import the generator.

story_check.check has already validated every evidence line (transcript, page, dialogue, distinctiveness, single speaker
link). Here sizes, truth values, uniqueness, clue necessity, exact wording and answers are rebuilt from raw facts, with
the checker-side graph index of story_relational_check and the coverage rule of story_deep_check.
"""
from .story_deep_check import _closed_sets
from .story_expand_check import _mentions, _name
from .story_relational_check import CHAR, CLUE, STATEMENT, TEXT, _Graph, _long_tag

ALPHA = 'ABCDEFGHIJ'
WORD = {6: 'six', 8: 'eight', 10: 'ten'}
NEED = {'drawn': CHAR, 'speaks': TEXT, 'silent': CHAR + TEXT, 'not_drawn': CHAR}


def _order(item, texts, page_rank, n, noun, verb, quoted):
    """Letters, option texts, true order and wording of an ordering question. texts: id -> text; page_rank: id -> position."""
    errors, options = [], item.get('options', [])
    idk = 'text_id' if quoted else 'fact_id'
    if [o.get('letter') for o in options] != list(ALPHA[:n]) or sorted(o.get(idk) for o in options) != sorted(texts): return ['options']
    if any(o['text'] != texts[o[idk]] for o in options): errors.append('option_text')
    truth = [o['letter'] for o in sorted(options, key=lambda o: page_rank[o[idk]])]
    if len(set(page_rank.values())) != n: errors.append('pages_not_distinct')
    if item['answer'].get('value') != truth: errors.append('order')
    if truth == list(ALPHA[:n]): errors.append('already_sorted')
    body = '; '.join(o['letter'] + ') "' + o['text'] + '"' for o in options) + '.' if quoted else ' '.join(o['letter'] + ') ' + o['text'] for o in options)
    if item['question'] != f'Put these {WORD[n]} {noun} in the order they {verb} in the chapter, first to last: {body} Answer with the {WORD[n]} letters.':
        errors.append('wording')
    return errors


def check_wide_events(item, position, events_ok):
    """event_order_long; `events_ok` = errors of the shared event-fact checks (confirmation gate, identity, page)."""
    if events_ok: return events_ok
    saved = item['evidence'].get('events', [])
    if len(saved) != 6 or item['evidence'].get('lines'): return ['shape']
    if len({e['identity_id'] for e in saved}) < 2: return ['single_identity']
    texts = {}
    for e in saved:
        s = e['statement'].strip(); i = s.lower().find('the outlined character')
        if i < 0: return ['option_text']
        t = s[:i] + 'someone' + s[i + len('the outlined character'):]
        texts[e['fact_id']] = t[0].upper() + t[1:]
    if len(set(texts.values())) != 6: return ['same_text']
    flags = (item.get('verification') or {}).get('flags', [])
    return ([] if 'needs_human_verification' in flags else ['human_flag']) + \
        _order(item, texts, {e['fact_id']: position[e['page_id']] for e in saved}, 6, 'moments', 'are shown', False)


def check_wide(item, g, v, facts, lines, cfg):
    errors, fam, ev, ans = [], item['family'], item.get('evidence', {}), item.get('answer', {})
    G = _Graph(g, facts); vis = {x['identity_id']: x for x in v['visibility']}
    closed = _closed_sets(g, cfg.get('coverage_relax'))
    if any(l['page_id'] not in G.pos for l in lines): return ['unknown_page']
    if len({l['text_id'] for l in lines}) != len(lines): return ['repeated_line']
    spk = [l.get('speaker') for l in lines]
    if fam == 'quote_order_long':
        if len(lines) not in WORD: return ['shape']
        if len(set(spk)) < 2: errors.append('single_speaker')
        return errors + _order(item, {l['text_id']: l['quote'] for l in lines}, {l['text_id']: G.pos[l['page_id']] for l in lines},
                               len(lines), 'lines', 'appear', True)
    if fam == 'speaker_table_long':
        opts = item.get('options', []); ids = [o.get('identity_id') for o in opts]; names = [o.get('text') for o in opts]
        if len(lines) != 8 or len({l['page_id'] for l in lines}) != 8 or [o.get('letter') for o in opts] != list('ABCD'): return ['shape']
        if len(set(ids)) != 4 or len(set(names)) != 4 or any(n is None or n != _name(vis, i) for i, n in zip(ids, names)): errors.append('options')
        if len(set(spk)) < 3 or any(s not in ids for s in spk): return errors + ['speakers']
        if ans.get('value') != ['ABCD'[ids.index(s)] for s in spk]: errors.append('answer')
        if any(_mentions(l['quote'], vis[c].get('verified_forms', [])) for l in lines for c in ids): errors.append('name_in_quote')
        want = ('Who says each of these lines? Options: ' + '; '.join(o['letter'] + ') ' + o['text'] for o in opts) + '. Lines: '
                + ' '.join(f'({k + 1}) "{l["quote"]}"' for k, l in enumerate(lines)) + ' Answer with one letter per line, in order.')
        return errors + ([] if item['question'] == want else ['wording'])
    if item.get('options') and fam != 'clue_puzzle_line_long': return ['options']
    if fam == 'script_error_long':
        rows = ev.get('rows', [])
        if len(lines) != 10 or [(r['number'], r['text_id'], r['quote']) for r in rows] != [(k + 1, l['text_id'], l['quote']) for k, l in enumerate(lines)]:
            return ['rows']
        true = [_name(vis, s) for s in spk]
        if None in true or len(set(spk)) < 3: return ['speakers']
        wrong = [k for k in range(10) if rows[k]['name'] != true[k]]
        if len(wrong) != 2 or ans.get('type') != 'set' or ans.get('value') != [k + 1 for k in wrong]: errors.append('answer')
        elif (rows[wrong[0]]['name'], rows[wrong[1]]['name']) != (true[wrong[1]], true[wrong[0]]): errors.append('not_a_swap')
        if any(_mentions(l['quote'], vis[s].get('verified_forms', [])) for l in lines for s in spk): errors.append('name_in_quote')
        want = ('Here are ten lines from this chapter, each shown with a speaker name. Exactly two of the names are wrong '
                '(they were swapped with each other). Which two lines have the wrong speaker? '
                + ' '.join(f'({r["number"]}) {r["name"]}: "{r["quote"]}"' for r in rows) + ' Answer with the two line numbers.')
        return errors + ([] if item['question'] == want else ['wording'])
    if fam == 'relation_check_long':
        rows = ev.get('statements', [])
        if len(rows) != 8 or len(lines) != 16 or len({l['page_id'] for l in lines}) != 16: return ['shape']
        false = []
        for i, row in enumerate(rows):
            a, b = lines[2 * i], lines[2 * i + 1]; s = a.get('speaker')
            if [row.get('a'), row.get('b')] != [a['text_id'], b['text_id']] or row.get('kind') not in STATEMENT: return ['statement_lines']
            if s is None or s in G.generic or b.get('speaker') in (None, s): return ['statement_subject']
            if not closed(b['page_id'], CHAR if row['kind'] == 'drawn' else TEXT): errors.append('coverage_open')
            truth = b['page_id'] in (G.present[s] if row['kind'] == 'drawn' else G.speaks[s])
            if truth != row.get('truth'): errors.append('statement_truth:%d' % (i + 1))
            if not truth: false.append(i + 1)
        if not 1 <= len(false) <= 3 or ans.get('type') != 'set' or ans.get('value') != false: errors.append('answer')
        want = ('Read these eight statements about the chapter. ' + ' '.join('(%d) %s' % (i + 1, STATEMENT[r['kind']].format(
            a=lines[2 * i]['quote'], b=lines[2 * i + 1]['quote'])) for i, r in enumerate(rows)) + ' Which statements are false? Answer with their numbers.')
        return errors + ([] if item['question'] == want else ['wording'])
    if fam != 'clue_puzzle_line_long': return ['family']
    clues, t, opts = ev.get('clues', []), ev.get('target'), item.get('options', [])
    if len(clues) != 5 or len(lines) != 9 or [o.get('letter') for o in opts] != list('ABCD'): return ['shape']
    anchors, shown = lines[:5], lines[5:]
    if [(c.get('text_id'), c.get('page_id')) for c in clues] != [(l['text_id'], l['page_id']) for l in anchors]: errors.append('clue_lines')
    if any(c.get('kind') not in CLUE for c in clues): return errors + ['clue_kind']
    if len({l['page_id'] for l in lines}) != 9: errors.append('pages_not_distinct')
    x = vis.get(t)
    if t not in G.universe or not x or (x.get('name_overlay') or {}).get('kind', 'name') != 'name': return errors + ['target_not_a_name']
    if any(not closed(c['page_id'], NEED[c['kind']]) for c in clues): errors.append('coverage_open')
    if any(l.get('speaker') == t for l in anchors): errors.append('target_is_anchor_speaker')
    sets = [G.members(c['kind'], c['page_id']) for c in clues]
    if set(G.universe).intersection(*sets) != {t}: errors.append('not_unique')
    for i in range(5):
        if len(set(G.universe).intersection(*[s for j, s in enumerate(sets) if j != i])) < 2: errors.append('clue_not_necessary:%d' % (i + 1))
    if sum(c['kind'] == 'not_drawn' for c in clues) > 1: errors.append('too_many_negative_clues')
    if [(o.get('text_id'), o.get('text')) for o in opts] != [(l['text_id'], l['quote']) for l in shown]: errors.append('options_lines')
    who = [l.get('speaker') for l in shown]
    if None in who or len(set(who)) != 4 or who.count(t) != 1: errors.append('option_speakers')
    elif ans.get('value') != 'ABCD'[who.index(t)] or ans.get('identity_id') != t: errors.append('answer')
    if any(_mentions(l['quote'], x.get('verified_forms', [])) for l in lines): errors.append('name_in_quote')
    want = ('One named character fits all of these clues. ' + ' '.join('(%d) %s' % (i + 1, CLUE[c['kind']].format(q=l['quote']))
            for i, (c, l) in enumerate(zip(clues, anchors))) + ' Which of these lines is said by that character? Choose one: '
            + '; '.join(o['letter'] + ') "' + o['text'] + '"' for o in opts) + '.')
    if item['question'] != want: errors.append('wording')
    _long_tag(item, [l['page_id'] for l in anchors], G, errors)
    return errors
