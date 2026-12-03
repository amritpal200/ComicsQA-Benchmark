"""Decisions 2026-12-03: correct, do not tag. Other-series wrong options; pool count/compare/character corrections."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from comics_qa.benchmark1000.story_check import check
from comics_qa.benchmark1000.story_families import chapter
from comics_qa.benchmark1000.pool_fix import Chapter, fix_compare, fix_constraints, fix_count
from comics_qa.benchmark1000.pool_fix_check import check as fix_check
from test_story_families import CFG, world

OUTSIDE = [{'identity_id': 'x__goku', 'series': 'x', 'name': 'Son Goku'},
           {'identity_id': 'y__luffy', 'series': 'y', 'name': 'Monkey Luffy'},
           {'identity_id': 'z__naruto', 'series': 'z', 'name': 'Naruto Uzumaki'},
           {'identity_id': 's__other', 'series': 's', 'name': 'Same Series'},          # same series: never allowed
           {'identity_id': 'w__strong', 'series': 'w', 'name': 'Stronger Guy'}]       # "stronger" is written in the chapter


def outside_cfg(tmp, base):
    path = Path(tmp) / 'outside.json'
    path.write_text(json.dumps({'schema': 'comics_qa.benchmark1000.outside_names.1', 'names': OUTSIDE}))
    return dict(base, outside_names=str(path), outside_names_sha256=hashlib.sha256(path.read_bytes()).hexdigest())


class OutsideOptionTests(unittest.TestCase):
    def test_missing_wrong_options_come_from_other_series(self):
        names = {'s__rin': 'Rin', 's__yukio': 'Yukio', 's__kuro': 'Kuro'}
        presence = {p: ['s__rin', 's__yukio', 's__unnamed1'] for p in range(1, 7)}
        g, v, r = world(presence=presence, names=names)
        with tempfile.TemporaryDirectory() as tmp:
            base = dict(CFG, choice_when_unnamed=True)
            without = [i for i in chapter(g, v, r, base)['items'] if i['family'] == 'conversation_partner']
            self.assertEqual(without, [])  # only one readable wrong name in the chapter: dropped before
            cfg = outside_cfg(tmp, base)
            items = [i for i in chapter(g, v, r, cfg)['items'] if i['family'] == 'conversation_partner']
            self.assertTrue(items)
            for i in items:
                other = [o for o in i['options'] if o.get('other_series')]
                self.assertTrue(other)
                self.assertTrue({o['identity_id'] for o in other} <= {'x__goku', 'y__luffy', 'z__naruto'})
                self.assertEqual(check(i, g, v, r, cfg), {'verified': True, 'errors': []})
            # an outside name whose word is written in the chapter, or a same-series one, is rejected by the checker
            for bad_id, bad_name in (('w__strong', 'Stronger Guy'), ('s__other', 'Same Series')):
                bad = copy.deepcopy(items[0]); o = next(o for o in bad['options'] if o.get('other_series'))
                o['identity_id'], o['text'] = bad_id, bad_name
                bad['question'] = bad['question'].split(' Choose one: ')[0] + ' Choose one: ' + '; '.join(x['letter'] + ') ' + x['text'] for x in bad['options']) + '.'
                self.assertFalse(check(bad, g, v, r, cfg)['verified'])
            self.assertFalse(check(items[0], g, v, r, base)['verified'])  # without the pinned list it cannot be verified


def pool_world():
    """Pages p1..p4; text boxes with human class (1 = dialogue/narration, 0 = sound effect); character boxes."""
    C = 's__c001'; pages = [f'{C}__p{n:03d}' for n in range(1, 5)]
    texts = {1: [1, 1, 0, 0, 0], 2: [1, 1, 1, 1, 1, 1], 3: [1, 1, 1, 1, 0], 4: [1]}
    nodes = [{'id': C, 'type': 'Chapter'}] + [{'id': k, 'type': 'Character', 'generic': k == 's__unnamed'}
                                              for k in ('s__rin', 's__yukio', 's__kuro', 's__shiro', 's__unnamed')]
    for p, cls in texts.items():
        nodes += [{'id': f'{pages[p-1]}__t{i}', 'type': 'Text', 'page_id': pages[p - 1], 'raw_text_class': c} for i, c in enumerate(cls)]
    drawn = {1: ['s__rin', 's__yukio', 's__unnamed'], 2: ['s__rin', 's__kuro'], 3: ['s__yukio', 's__shiro'], 4: ['s__rin']}
    facts = []
    for p, ws in drawn.items():
        for i, w in enumerate(ws):
            nodes.append({'id': f'{pages[p-1]}__a{i}', 'type': 'Appearance', 'page_id': pages[p - 1]})
            facts.append({'fact_id': f'pr{p}{i}', 'rel': 'present', 'args': [w, pages[p - 1]], 'origin': 'H', 'answer_eligible': True})
    # Rin speaks the first text of page 2; Yukio the first of page 3.
    for p, w in ((2, 's__rin'), (3, 's__yukio')):
        t, a = f'{pages[p-1]}__t0', f'{pages[p-1]}__a9'
        facts += [{'fact_id': f, 'rel': rel, 'args': args, 'origin': 'H', 'answer_eligible': True} for f, rel, args in
                  ((f'on{p}', 'on_page', [t, pages[p - 1]]), (f'il{p}', 'is_line', [t]), (f'sb{p}', 'spoken_by', [t, a]), (f'ic{p}', 'is_char', [a, w]))]
    coverage = [{'page_id': p, 'family': f, 'status': 'closed_assumed'} for p in pages for f in ('char_boxes', 'names', 'text_boxes', 'speaker_links')]
    g = {'chapter_id': C, 'page_ids': pages, 'nodes': nodes, 'facts': facts, 'coverage': coverage}
    v = {'visibility': [{'identity_id': k, 'canonical_name': n, 'display_name': n, 'generic': False, 'verified_forms': [n]}
                        for k, n in (('s__rin', 'Rin Okumura'), ('s__yukio', 'Yukio Okumura'), ('s__kuro', 'Kuro'), ('s__shiro', 'Shiro Fujimoto'))]}
    return g, v, {'transcripts': []}


def legacy(fam, question, answer, pages):
    return {'item_id': 'b1000:' + fam, 'chapter_id': 's__c001', 'question': question, 'answer': answer, 'answer_format': 'count',
            'legacy': {'family': fam}, 'complexity': {'necessary_pages': pages}, 'verification': {}, '_pages': None}


class PoolFixTests(unittest.TestCase):
    def setUp(self):
        self.g, self.v, self.r = pool_world(); self.ch = Chapter(self.g, self.v); self.cfg = {'min_gap': 3, 'seed': 0}
        self.p = self.g['page_ids']

    def run_fix(self, item, fn, *args):
        item = {**item, '_pages': self.p}
        return fn(item, self.ch, *args)

    def test_counts(self):
        apps, _ = self.run_fix(legacy('count_apps', 'How many character depictions are shown on page 1?', {'type': 'int', 'value': 3}, [self.p[0]]), fix_count, 'count_apps')
        self.assertIn('count each drawing separately', apps['question']); self.assertEqual(apps['answer']['value'], 3)
        texts, _ = self.run_fix(legacy('count_texts', 'How many text regions are shown on page 1?', {'type': 'int', 'value': 5}, [self.p[0]]), fix_count, 'count_texts')
        self.assertEqual(texts['answer']['value'], 2)  # sound effects (class 0) no longer counted
        self.assertIn('Do not count sound effects', texts['question'])
        for item in (apps, texts):
            self.assertEqual(fix_check(item, self.g, self.v, self.r, self.cfg), {'verified': True, 'errors': []})
            bad = copy.deepcopy(item); bad['answer']['value'] += 1
            self.assertIn('count', fix_check(bad, self.g, self.v, self.r, self.cfg)['errors'])

    def test_compare_keeps_subject_page_and_needs_gap(self):
        # page 1 (2 dialogue texts) vs page 3 (4): gap 2 < 3 -> the other page is replaced by the nearest page with gap >= 3
        item = legacy('compare_text_count', 'Compared with page 3, does page 1 contain more text regions, fewer, or the same number?',
                      {'type': 'cmp', 'value': 'equal'}, [self.p[0], self.p[2]])
        new, _ = self.run_fix(item, fix_compare, self.cfg, set())
        self.assertTrue(new['question'].startswith('Compared with page 2, does page 1 contain more pieces of dialogue'))
        self.assertEqual((new['answer']['value'], new['fix']['pages']), ('fewer', 'other_page_replaced'))
        self.assertEqual(fix_check(new, self.g, self.v, self.r, self.cfg), {'verified': True, 'errors': []})
        bad = copy.deepcopy(new); bad['question'] = bad['question'].replace('page 2,', 'page 3,')
        self.assertIn('gap_too_small', fix_check(bad, self.g, self.v, self.r, self.cfg)['errors'])

    def test_character_constraints_get_options_only_with_unnamed_people(self):
        item = legacy('character_constraints', 'Which named character is drawn on page 1 and is a speaker on page 2?',
                      {'type': 'char', 'value': 'Rin', 'identity_id': 's__rin'}, [self.p[0], self.p[1]])
        with tempfile.TemporaryDirectory() as tmp:
            cfg = outside_cfg(tmp, self.cfg)
            from comics_qa.benchmark1000.outside_names import allowed
            outside = allowed(cfg, 's__c001', set())
            new, why = self.run_fix(item, fix_constraints, cfg, outside)
            self.assertIsNone(why)
            self.assertEqual(len(new['options']), 4)
            self.assertEqual(new['fix']['unnamed_pages'], [self.p[0]])
            self.assertEqual(fix_check(new, self.g, self.v, self.r, cfg), {'verified': True, 'errors': []})
            bad = copy.deepcopy(new); gold = new['answer']['value']
            bad['answer']['value'] = next(o['letter'] for o in new['options'] if o['letter'] != gold)
            self.assertIn('gold', fix_check(bad, self.g, self.v, self.r, cfg)['errors'])
            # page 2 and 4 have no unnamed people: the open question stays (no replacement)
            plain = legacy('character_constraints', 'Which named character is drawn on page 2 and is drawn on page 4?',
                           {'type': 'char', 'value': 'Rin', 'identity_id': 's__rin'}, [self.p[1], self.p[3]])
            self.assertEqual(self.run_fix(plain, fix_constraints, cfg, outside), (None, None))


if __name__ == '__main__':
    unittest.main()
