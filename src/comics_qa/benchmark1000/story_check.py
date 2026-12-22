"""Independent checker for story_families items. Does not import or call the generator.

Rebuilds every claim from raw graph facts, the visibility companion and CKG-3 transcripts:
transcript and page of each line, its single human speaker link, readable option names,
distractors different from the speaker, no option name inside the quote, chapter-wide
distinctiveness of every quote and the order of pages.
"""
import difflib
import re
from collections import defaultdict
from comics_qa.evidence.graph.rich.model import normalize

LETTERS = 'ABCD'
CLOSED = ('closed_assumed', 'closed_audited', 'closed_verified')


def _words(s):
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in normalize(s)).split())


def _unique(quote, source_id, transcripts, threshold):
    q = normalize(quote)
    for record in transcripts:
        if record['id'] == source_id: continue
        for raw in (record.get('consensus'), record.get('magi_text'), record.get('paddle_text')):
            if not raw: continue
            r = normalize(raw)
            if r == q or q in r or (r in q and 2 * len(r) >= len(q)): return False
            if difflib.SequenceMatcher(None, q, r, autojunk=False).ratio() >= threshold: return False
    return True


def _visible(vis, form):
    return bool(vis) and not vis.get('generic') and form in vis.get('verified_forms', [])


def _written(text):
    import unicodedata
    return {x for x in re.findall(r'[^\W_]+', unicodedata.normalize('NFKC', text or '').casefold()) if len(x) >= 2}


def _outside(cfg, g, v, rich):
    """Other-series wrong options allowed in this chapter (outside_names.1), recomputed here from the pinned list file:
    another series, and no word of the name written in any OCR reading of the chapter or in its characters' names."""
    if not cfg.get('outside_names'): return {}
    k = (cfg['outside_names'], cfg.get('outside_names_sha256'), g['chapter_id'], len(rich['transcripts']))
    if k not in _OUTSIDE: _OUTSIDE[k] = _outside_uncached(cfg, g, v, rich)
    return _OUTSIDE[k]


_OUTSIDE = {}


def _outside_uncached(cfg, g, v, rich):
    import hashlib
    import json
    from pathlib import Path
    raw = Path(cfg['outside_names']).read_bytes()
    if hashlib.sha256(raw).hexdigest() != cfg.get('outside_names_sha256'): raise ValueError('Outside-name list changed')
    seen = set()
    for t in rich['transcripts']:
        for r in (t.get('consensus'), t.get('magi_text'), t.get('paddle_text')): seen |= _written(r)
    for x in v['visibility']: seen |= _written(x.get('canonical_name'))
    series = g['chapter_id'].split('__')[0]
    return {e['identity_id']: e['name'] for e in json.loads(raw)['names']
            if e['identity_id'].split('__')[0] != series and e['series'] != series and not (_written(e['name']) & seen)}


def check(item, g, v, rich, cfg, events=None):
    errors = []
    facts = {f['fact_id']: f for f in g['facts'] if f['origin'] in ('H', 'V') and f['answer_eligible']}
    transcripts = {t['id']: t for t in rich['transcripts']}
    vis = {x['identity_id']: x for x in v['visibility']}
    position = {p: i for i, p in enumerate(g['page_ids'])}
    if item.get('chapter_id') != g['chapter_id']: errors.append('chapter')
    lines = item.get('evidence', {}).get('lines', [])
    for line in lines:
        t = transcripts.get(line.get('transcript_id'))
        if not t or t.get('text_id') != line['text_id'] or not t.get('quote_eligible') or t.get('consensus') != line['quote']:
            errors.append('transcript:' + str(line.get('text_id'))); continue
        page = facts.get(line['page_fact'])
        if not page or page['rel'] != 'on_page' or page['args'] != [line['text_id'], line['page_id']]: errors.append('page:' + line['text_id'])
        if not any(f['rel'] == 'is_line' and f['args'] == [line['text_id']] for f in facts.values()): errors.append('not_dialogue:' + line['text_id'])
        if len(line['quote'].split()) < cfg['min_words'] or len(normalize(line['quote'])) < cfg['min_chars']: errors.append('short:' + line['text_id'])
        if '"' in line['quote']: errors.append('inner_quote:' + line['text_id'])
        if not _unique(line['quote'], line['transcript_id'], rich['transcripts'], cfg['max_similarity']): errors.append('not_distinct:' + line['text_id'])
        links = [f for f in facts.values() if f['rel'] == 'spoken_by' and f['args'][0] == line['text_id']]
        if line.get('speaker') is not None:
            chars = [f for f in facts.values() if f['rel'] == 'is_char' and len(links) == 1 and f['args'][0] == links[0]['args'][1]]
            if len(links) != 1 or len(chars) != 1 or chars[0]['args'][1] != line['speaker'] or \
                    sorted(line['speaker_facts']) != sorted([links[0]['fact_id'], chars[0]['fact_id']]):
                errors.append('speaker:' + line['text_id'])
    if item['family'] == 'free_generation':
        from .freegen_check import check_item  # free generation (freegen.1): typed claims; existing families unchanged
        return check_item(item, g, v, rich, cfg, events or {})
    if item['family'] in ('clue_puzzle', 'relation_walk', 'same_speaker', 'relation_check', 'clue_puzzle_line'):
        from .story_relational_check import check_relational  # X2 families (story_relational.1); existing families unchanged
        errors += check_relational(item, g, v, facts, lines)
        if (item.get('evidence') or {}).get('form_rule') == 'choice_when_unnamed':
            gen = {n['id'] for n in g['nodes'] if n['type'] == 'Character' and n.get('generic')}
            base = item['question'].split(' Choose one: ')[0] if item.get('options') else item['question']
            errors += _choice_rule(item, facts, gen, vis, item.get('answer', {}).get('identity_id'), lines, base, _outside(cfg, g, v, rich))
        errors += _check_complexity(item, position)
        if re.search(r'\bpages? \d', re.sub(r'"[^"]*"', '', item.get('question', '')), re.I): errors.append('page_number_in_question')
        return {'verified': not errors, 'errors': errors}
    if item['family'] in ('joint_speaker_switch', 'derived_interval', 'state_transition_page', 'temporal_bridge_rare'):
        from .story_deep_check import check_deep  # deep dependent chains (story_deep.1, P2); existing families unchanged
        errors += check_deep(item, g, v, facts, lines, cfg)
        errors += _check_complexity(item, position)
        if re.search(r'\bpages? \d', re.sub(r'"[^"]*"', '', item.get('question', '')), re.I): errors.append('page_number_in_question')
        return {'verified': not errors, 'errors': errors}
    if item['family'] in ('quote_order_long', 'speaker_table_long', 'script_error_long', 'relation_check_long', 'clue_puzzle_line_long', 'event_order_long'):
        from .story_wide_check import check_wide, check_wide_events  # wide versions (story_wide.1, P2); existing families unchanged
        if item['family'] == 'event_order_long':
            errors += check_wide_events(item, position, _event_gate(item['evidence'].get('events', []), facts, position, events or {}))
        else: errors += check_wide(item, g, v, facts, lines, cfg)
        errors += _check_complexity(item, position)
        return {'verified': not errors, 'errors': errors}
    if item['family'] in ('panel_partner', 'panel_set', 'panel_count', 'panel_switch'):
        from .story_panel_check import check_panel  # panel-level questions (story_panel.1, P2); existing families unchanged
        errors += check_panel(item, g, v, facts, lines, cfg) + _check_complexity(item, position)
        return {'verified': not errors, 'errors': errors}
    if item['family'] in ('partner_set', 'shared_set'):
        from .story_sets_check import check_sets  # multi-answer families (story_sets.1); existing families unchanged
        errors += check_sets(item, g, v, facts, lines)
        errors += _check_complexity(item, position)
        if re.search(r'\bpages? \d', re.sub(r'"[^"]*"', '', item.get('question', '')), re.I): errors.append('page_number_in_question')
        return {'verified': not errors, 'errors': errors}
    if item['family'] in ('script_error', 'speaker_table', 'name_trap', 'line_of_character', 'next_line_speaker', 'page_line_order'):
        from .story_expand_check import check_expand  # expansion families (story_expand.1, story_experimental.1); existing families unchanged
        errors += check_expand(item, g, v, facts, vis, position, lines, cfg)
        errors += _check_complexity(item, position)
        return {'verified': not errors, 'errors': errors}
    options = item.get('options', [])
    # Unnamed-people rule (form_rule 'choice_when_unnamed'): partner-type questions take 4 named options exactly when
    # unnamed people are drawn on the answer pages; the base wording is then followed by the option list.
    rule = (item.get('evidence') or {}).get('form_rule') == 'choice_when_unnamed'
    partner_choice = rule and bool(options) and item['family'] in PARTNER
    q_text = item.get('question', '').split(' Choose one: ')[0] if partner_choice else item.get('question')
    target = item.get('answer', {}).get('identity_id')
    open_answer = item['family'] in ('quote_speaker_open', 'conversation_partner', 'next_speech_partner', 'shared_character') and not partner_choice
    if open_answer and options: errors.append('options')
    if not open_answer and ([o.get('letter') for o in options] != list(LETTERS[:len(options)]) or len(options) != 4): errors.append('options')
    if open_answer:
        gold = item['answer']; target = gold.get('identity_id'); v_target = vis.get(target)
        if len(lines) != (2 if item['family'] == 'shared_character' else 1): errors.append('lines')
        if gold.get('type') != 'character' or not _visible(v_target, gold.get('value')) or \
                not gold.get('accepted_forms') or any(not _visible(v_target, f) for f in gold['accepted_forms']):
            errors.append('name_not_readable:' + str(gold.get('value')))
        if any(' ' + _words(f) + ' ' in ' ' + _words(l['quote']) + ' ' for l in lines for f in gold.get('accepted_forms', [])):
            errors.append('name_in_quote')
    certs = {(c['page_id'], c['family']): c for c in g['coverage']}
    generic = {n['id'] for n in g['nodes'] if n['type'] == 'Character' and n.get('generic')}

    def closed(page, families):
        return all(certs.get((page, f), {}).get('status') in CLOSED for f in families)

    def identified(page):
        return {f['args'][0] for f in facts.values() if f['rel'] == 'present' and f['args'][1] == page} - generic
    if item['family'] == 'quote_speaker_open':
        if lines and (target != lines[0].get('speaker') or item.get('question') != 'Who says "' + lines[0]['quote'] + '"?'): errors.append('gold_or_wording')
    elif item['family'] == 'conversation_partner':
        if lines:
            line = lines[0]; page = line['page_id']
            certs = {(c['page_id'], c['family']): c for c in g['coverage']}
            if any(certs.get((page, f), {}).get('status') not in CLOSED for f in ('char_boxes', 'names')): errors.append('coverage_open')
            generic = {n['id'] for n in g['nodes'] if n['type'] == 'Character' and n.get('generic')}
            drawn = {f['args'][0] for f in facts.values() if f['rel'] == 'present' and f['args'][1] == page}
            if line.get('speaker') not in drawn: errors.append('speaker_not_drawn')
            if sorted(c for c in drawn if c != line.get('speaker') and c not in generic) != [target]: errors.append('partner_not_unique')
            expected = 'Someone says "' + line['quote'] + '". Which other named character is drawn on the same page as this line?'
            if q_text != expected: errors.append('wording')
    elif item['family'] == 'next_speech_partner':
        if lines:
            line = lines[0]; s = line.get('speaker'); p = line['page_id']
            # Pages where s has a human-linked line, rebuilt from spoken_by + is_char + on_page.
            app_of = {f['args'][0]: f['args'][1] for f in facts.values() if f['rel'] == 'is_char'}
            page_of = {f['args'][0]: f['args'][1] for f in facts.values() if f['rel'] == 'on_page'}
            spoken = [f for f in facts.values() if f['rel'] == 'spoken_by' and app_of.get(f['args'][1]) == s and f['args'][0] in page_of]
            later = sorted({page_of[f['args'][0]] for f in spoken if position[page_of[f['args'][0]]] > position[p]}, key=position.get)
            if s is None or not later or item['evidence'].get('next_page') != later[0]: errors.append('next_page')
            else:
                q = later[0]
                if any(not closed(x, ('text_boxes', 'speaker_links')) for x in g['page_ids'] if position[p] < position[x] < position[q]):
                    errors.append('coverage_open_between')
                if not closed(q, ('char_boxes', 'names')): errors.append('coverage_open')
                if sorted(identified(q) - {s}) != [target]: errors.append('partner_not_unique')
            expected = ('The character who says "' + line['quote'] + '" speaks again later in the chapter. '
                        'On the next page where this character speaks, which other named character is drawn?')
            if q_text != expected: errors.append('wording')
    elif item['family'] == 'shared_character':
        if len(lines) == 2:
            a, b = lines
            if a['page_id'] == b['page_id'] or abs(position[a['page_id']] - position[b['page_id']]) < 3: errors.append('pages_too_close')
            if not (closed(a['page_id'], ('char_boxes', 'names')) and closed(b['page_id'], ('char_boxes', 'names'))): errors.append('coverage_open')
            if sorted(identified(a['page_id']) & identified(b['page_id'])) != [target]: errors.append('shared_not_unique')
            # Both pages must be necessary: each page alone must leave at least two named candidates.
            if min(len(identified(a['page_id'])), len(identified(b['page_id']))) < 2: errors.append('page_not_necessary')
            if target in (a.get('speaker'), b.get('speaker')): errors.append('shared_is_speaker')
            expected = ('Which named character is drawn both on the page where someone says "' + a['quote'] +
                        '" and on the page where someone says "' + b['quote'] + '"?')
            if q_text != expected: errors.append('wording')
    elif item['family'] == 'quote_speaker_choice':
        if len(lines) != 1: errors.append('lines')
        else:
            line = lines[0]; gold = item['answer']
            ids = [o.get('identity_id') for o in options]; texts = [o.get('text') for o in options]
            if len(set(ids)) != 4 or len(set(texts)) != 4: errors.append('duplicate_option')
            if ids.count(line.get('speaker')) != 1 or gold.get('identity_id') != line.get('speaker'): errors.append('gold_identity')
            elif gold.get('value') != LETTERS[ids.index(line['speaker'])] or gold.get('display') != texts[ids.index(line['speaker'])]:
                errors.append('gold_letter')
            for o in options:
                if not _visible(vis.get(o.get('identity_id')), o.get('text')): errors.append('name_not_readable:' + str(o.get('text')))
            quote = ' ' + _words(line['quote']) + ' '
            if any(' ' + _words(t) + ' ' in quote for t in texts if t): errors.append('name_in_quote')
            expected = 'Who says "' + line['quote'] + '"? Choose one: ' + '; '.join(o['letter'] + ') ' + o['text'] for o in options) + '.'
            if item.get('question') != expected: errors.append('wording')
    elif item['family'] == 'quote_order':
        pages = [l['page_id'] for l in lines]
        if len(lines) != 4 or len(set(pages)) != 4: errors.append('pages_not_distinct')
        elif any(p not in position for p in pages): errors.append('unknown_page')
        else:
            by_text = {l['text_id']: l for l in lines}
            if sorted(o.get('text_id') for o in options) != sorted(by_text) or any(o['text'] != by_text[o['text_id']]['quote'] for o in options):
                errors.append('options_lines')
            else:
                truth = [o['letter'] for o in sorted(options, key=lambda o: position[by_text[o['text_id']]['page_id']])]
                if item['answer'].get('value') != truth: errors.append('order')
                if truth == list(LETTERS): errors.append('already_sorted')
            expected = ('Put these lines in the order they appear in the chapter, first to last: '
                        + '; '.join(o['letter'] + ') "' + o['text'] + '"' for o in options) + '. Answer with the four letters.')
            if item.get('question') != expected: errors.append('wording')
    elif item['family'] in ('event_actor_choice', 'event_order'):
        errors += _check_event(item, facts, vis, position, events or {}, closed)
    else:
        errors.append('family')
    if rule and item['family'] in PARTNER: errors += _choice_rule(item, facts, generic, vis, target, lines, q_text, _outside(cfg, g, v, rich))
    # Page numbers may appear inside a quoted line, never in the question's own words.
    if re.search(r'\bpages? \d', re.sub(r'"[^"]*"', '', item.get('question', '')), re.I): errors.append('page_number_in_question')
    errors += _check_complexity(item, position)
    return {'verified': not errors, 'errors': errors}


def check_pair(members):
    """Contrast pair: two members, one changed condition, different answers."""
    errors = []
    if len(members) != 2: return ['pair_incomplete']
    a, b = sorted(members, key=lambda m: m['contrast']['role'])
    ca, cb = a['contrast'], b['contrast']
    if (ca['pair_id'], ca['kind']) != (cb['pair_id'], cb['kind']) or [ca['role'], cb['role']] != [0, 1]: errors.append('pair_tags')
    if a['chapter_id'] != b['chapter_id'] or a['family'] != b['family'] or a['question'] == b['question']: errors.append('pair_shape')
    ida, idb = a['answer'].get('identity_id'), b['answer'].get('identity_id')  # page answers (story_deep) carry no identity
    if (ida is not None and ida == idb) or a['answer'].get('value') == b['answer'].get('value'):
        errors.append('pair_same_answer')
    la, lb = a['evidence']['lines'][0], b['evidence']['lines'][0]
    if ca['kind'] == 'choice':
        if a['family'] != 'quote_speaker_choice' or a['options'] != b['options']: errors.append('pair_options_differ')
    elif ca['kind'] == 'partner':
        if a['family'] != 'conversation_partner' or la.get('speaker') != lb.get('speaker') or la['page_id'] == lb['page_id']:
            errors.append('pair_not_same_speaker')
        ea, eb = a['evidence'], b['evidence']
        if ea.get('pair_choice') or eb.get('pair_choice') or a.get('options') or b.get('options'):
            # one form for both members: same options, and at least one member has unnamed people on its page
            if not (ea.get('pair_choice') and eb.get('pair_choice')) or a['options'] != b['options'] or not (ea.get('unnamed_pages') or eb.get('unnamed_pages')):
                errors.append('pair_choice_form')
    elif ca['kind'] == 'switch':  # story_deep.1: same quotes and switch, 'next speaks' vs 'next drawn'
        ea, eb = a['evidence'], b['evidence']
        if a['family'] != 'joint_speaker_switch' or [l['text_id'] for l in ea['lines']] != [l['text_id'] for l in eb['lines']] or \
                ea.get('switch_to') != eb.get('switch_to') or [ea.get('relation'), eb.get('relation')] != ['speaks', 'drawn']:
            errors.append('pair_not_switch')
    else:
        errors.append('pair_kind')
    return errors


def _replace_subject(statement, by):
    i = statement.lower().find('the outlined character')
    return None if i < 0 else statement[:i] + by + statement[i + len('the outlined character'):]


def _event_gate(saved, facts, position, events):
    """Every saved event is a confirmed fact (yes for the subject, no for the control) about a human-identified box."""
    errors = []
    for e in saved:
        f = events.get(e.get('fact_id'))
        if f is None or f != e: errors.append('event_not_confirmed:' + str(e.get('fact_id'))); continue
        if f.get('confirmation', {}).get('positive') != 'yes' or f['confirmation'].get('control') != 'no': errors.append('event_gate')
        char = [x for x in facts.values() if x['rel'] == 'is_char' and x['args'][0] == f['appearance_id']]
        if len(char) != 1 or char[0]['args'][1] != f['identity_id']: errors.append('event_identity')
        if f['page_id'] not in position: errors.append('event_page')
    return errors


def _check_event(item, facts, vis, position, events, closed=None):
    """Event items: confirmed facts (yes for subject, no for control) and human page/presence facts."""
    saved = item['evidence'].get('events', [])
    errors = _event_gate(saved, facts, position, events)
    if errors: return errors
    options = item.get('options', [])
    if item['family'] == 'event_actor_choice':
        lines = item['evidence'].get('lines', [])
        if len(saved) != 1 or len(lines) != 1: return ['event_shape']
        f, line = saved[0], lines[0]; page = f['page_id']; gold = item['answer']
        if line['page_id'] != page: errors.append('anchor_not_on_event_page')
        ids = [o.get('identity_id') for o in options]; texts = [o.get('text') for o in options]
        if len(set(ids)) != 4 or len(set(texts)) != 4: errors.append('duplicate_option')
        if ids.count(f['identity_id']) != 1 or gold.get('identity_id') != f['identity_id'] or \
                gold.get('value') != LETTERS[ids.index(f['identity_id'])] or gold.get('display') != texts[ids.index(f['identity_id'])]:
            errors.append('gold')
        drawn = {x['args'][0] for x in facts.values() if x['rel'] == 'present' and x['args'][1] == page}
        # "Not drawn" is only provable on a page whose character boxes and names are complete (review 2026-11-05, finding 2).
        if closed is None or not closed(page, ('char_boxes', 'names')): errors.append('coverage_open')
        if f['identity_id'] not in drawn: errors.append('event_actor_not_drawn')
        if any(c in drawn for c in ids if c != f['identity_id']): errors.append('distractor_drawn_on_page')
        for o in options:
            if not _visible(vis.get(o.get('identity_id')), o.get('text')): errors.append('name_not_readable:' + str(o.get('text')))
        text = ' ' + _words(line['quote'] + ' ' + f['statement']) + ' '
        if any(' ' + _words(x) + ' ' in text for o in options for x in vis.get(o.get('identity_id'), {}).get('verified_forms', [])):
            errors.append('name_in_text')
        clause = _replace_subject(f['statement'].strip().rstrip('.!'), 'which named character')
        expected = None if clause is None else ('On the page where someone says "' + line['quote'] + '", ' + clause[0].lower() + clause[1:]
                                                + '? Choose one: ' + '; '.join(o['letter'] + ') ' + o['text'] for o in options) + '.')
        if item.get('question') != expected: errors.append('wording')
    else:
        pages = [f['page_id'] for f in saved]
        if len(saved) != 4 or len(set(pages)) != 4: return ['pages_not_distinct']
        if len({f['identity_id'] for f in saved}) < 2: errors.append('single_identity')
        by_id = {f['fact_id']: f for f in saved}
        if sorted(o.get('fact_id') for o in options) != sorted(by_id): return errors + ['options_events']
        texts = {}
        for o in options:
            t = _replace_subject(by_id[o['fact_id']]['statement'].strip(), 'someone')
            texts[o['fact_id']] = None if t is None else t[0].upper() + t[1:]
            if o['text'] != texts[o['fact_id']]: errors.append('option_text')
        truth = [o['letter'] for o in sorted(options, key=lambda o: position[by_id[o['fact_id']]['page_id']])]
        if item['answer'].get('value') != truth: errors.append('order')
        if truth == list(LETTERS): errors.append('already_sorted')
        expected = ('Put these moments in the order they happen in the chapter, first to last: '
                    + ' '.join(o['letter'] + ') ' + o['text'] for o in options) + ' Answer with the four letters.')
        if item.get('question') != expected: errors.append('wording')
    return errors


# Complexity certificate (story_complexity.1; review 2026-11-05, finding 1). One fixed rule per family, recomputed from the
# item's own evidence: operations = lookups the reader must make, depth = longest chain of lookups that depend on each
# other, pages = pages the reader must use. The declared `story_hops` must equal operations and `necessary_pages` must
# equal pages; a mismatch is an error. Page necessity for shared_character is checked against the graph in check().
RULES = {'quote_speaker_open': (1, 1), 'quote_speaker_choice': (1, 1), 'name_trap': (1, 1), 'page_line_order': (1, 1),
         'conversation_partner': (2, 2), 'event_actor_choice': (2, 2), 'line_of_character': (2, 2), 'next_line_speaker': (2, 2),
         'next_speech_partner': (3, 3), 'shared_character': (3, 2),
         'quote_order': (None, 1), 'speaker_table': (None, 1), 'script_error': (None, 1), 'event_order': (None, 1),
         'clue_puzzle': (None, 2), 'relation_walk': (5, 5), 'same_speaker': (None, 2), 'relation_check': (5, 2),
         'clue_puzzle_line': (None, 3), 'partner_set': (2, 2), 'shared_set': (3, 2),
         'joint_speaker_switch': (5, 5), 'derived_interval': (5, 5), 'state_transition_page': (3, 3), 'temporal_bridge_rare': (4, 3),
         'quote_order_long': (None, 1), 'speaker_table_long': (None, 1), 'script_error_long': (None, 1), 'event_order_long': (None, 1),
         'panel_partner': (2, 2), 'panel_set': (2, 2), 'panel_count': (2, 2), 'panel_switch': (3, 3),
         'relation_check_long': (8, 2), 'clue_puzzle_line_long': (None, 3)}


def certify(item, position):
    """Returns {'operations', 'depth', 'pages', 'page_span'} or None for families without a rule (free generation)."""
    rule = RULES.get(item.get('family'))
    if rule is None: return None
    ev = item.get('evidence', {})
    pages = {l['page_id'] for l in ev.get('lines', [])} | {e['page_id'] for e in ev.get('events', [])}
    if item['family'] == 'next_speech_partner' and ev.get('next_page'): pages.add(ev['next_page'])
    pages |= set(ev.get('next_pages') or [])  # relation_walk
    if any(p not in position for p in pages): return {'operations': None, 'depth': None, 'pages': [], 'page_span': None}
    pages = sorted(pages, key=position.get)
    ops = rule[0] if rule[0] is not None else len(ev.get('events') or ev.get('lines', []))
    if item['family'] in ('clue_puzzle_line', 'clue_puzzle_line_long'): ops = len(ev.get('clues', [])) + 1  # clues + finding the line's speaker
    span = position[pages[-1]] - position[pages[0]] + 1 if pages else None
    return {'operations': ops, 'depth': rule[1], 'pages': pages, 'page_span': span}


def _check_complexity(item, position):
    c = certify(item, position)
    if c is None: return []
    declared = item.get('complexity') or {}
    errors = []
    if declared.get('story_hops') != c['operations']: errors.append('complexity_hops')
    if declared.get('necessary_pages') != c['pages']: errors.append('complexity_pages')
    return errors


PARTNER = ('conversation_partner', 'next_speech_partner', 'shared_character', 'clue_puzzle')


def _choice_rule(item, facts, generic, vis, target, lines, base_question, outside=None):
    """Recomputed from raw facts: unnamed (generic) people on the answer pages <=> 4 named options; wrong options fail.
    A wrong option may be an other-series character (outside: identity -> name allowed in this chapter)."""
    outside = outside or {}
    ev, fam, options = item['evidence'], item['family'], item.get('options') or []
    if fam == 'conversation_partner': pages = [lines[0]['page_id']] if lines else []
    elif fam == 'next_speech_partner': pages = [ev.get('next_page')]
    elif fam == 'shared_character': pages = [l['page_id'] for l in lines]
    else: pages = [c['page_id'] for c in ev.get('clues', []) if c.get('kind') in ('drawn', 'speaks', 'silent')]
    drawn = defaultdict(set)
    for f in facts.values():
        if f['rel'] == 'present': drawn[f['args'][1]].add(f['args'][0])
    bad = sorted({p for p in pages if drawn[p] & generic})
    errors = []
    if sorted(ev.get('unnamed_pages', [])) != bad: errors.append('unnamed_pages')
    # A contrast-pair member may carry options without unnamed people when its partner needs them (check_pair verifies).
    if bool(bad) != bool(options) and not (ev.get('pair_choice') and options and 'contrast' in item): return errors + ['choice_rule_form']
    if not options: return errors
    ids = [o.get('identity_id') for o in options]
    if [o.get('letter') for o in options] != list(LETTERS) or len(set(ids)) != 4 or len({o.get('text') for o in options}) != 4: errors.append('options')
    if ids.count(target) != 1 or item['answer'].get('value') != LETTERS[ids.index(target)] or item['answer'].get('type') != 'choice': errors.append('gold')
    for o in options:
        c = o.get('identity_id')
        if c in outside and c not in vis:
            if c == target or o.get('text') != outside[c] or not o.get('other_series'): errors.append('outside_option:' + str(o.get('text')))
        elif o.get('other_series') or not _visible(vis.get(c), o.get('text')): errors.append('name_not_readable:' + str(o.get('text')))
    speaker = lines[0].get('speaker') if lines else None
    for c in ids:
        if c == target: continue
        if fam == 'conversation_partner' and (pages[0] in {p for p, cs in drawn.items() if c in cs} or c == speaker): errors.append('wrong_option_fits')
        if fam == 'next_speech_partner' and (c in drawn[pages[0]] or c == speaker): errors.append('wrong_option_fits')
        if fam == 'shared_character' and all(c in drawn[p] for p in pages): errors.append('wrong_option_fits')
    if any(' ' + _words(f) + ' ' in ' ' + _words(l['quote']) + ' ' for l in lines for c in ids for f in (vis.get(c) or {}).get('verified_forms', [])):
        errors.append('name_in_quote')
    expected = base_question + ' Choose one: ' + '; '.join(o['letter'] + ') ' + o['text'] for o in options) + '.'
    if item.get('question') != expected: errors.append('wording')
    return errors

