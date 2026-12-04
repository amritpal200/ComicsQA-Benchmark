"""Families added 2026-12-03: multi-answer (partner_set, shared_set, constraint_set) and differences; list scoring."""
import copy
import sys
import unittest
from pathlib import Path
from comics_qa.benchmark1000.story_check import check
from comics_qa.benchmark1000.story_sets import chapter as sets_chapter
from comics_qa.benchmark1000.page_families import DEFAULTS as PAGE_CFG, chapter as page_chapter
from comics_qa.benchmark1000.page_families_check import check as page_check
from comics_qa.benchmark1000.release import _answer
from test_story_families import CFG, world
from test_pool_fix import pool_world as _pool_world


def pool_world():
    g, v, r = _pool_world()
    g['nodes'][0]['split'] = 'seen'
    return g, v, r

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src/comics_qa/benchmark1000/public_kit'))
import comicsqa_score as S  # noqa: E402


def overlay_names(v):
    return {'visibility': [{**x, 'display_name': x['canonical_name']} for x in v['visibility']]}


class StorySetTests(unittest.TestCase):
    def test_partner_and_shared_sets(self):
        presence = {1: ['s__rin', 's__yukio', 's__kuro', 's__mephisto'], 2: ['s__yukio', 's__shiro'], 3: ['s__mephisto', 's__shiro'],
                    4: ['s__shiro', 's__rin', 's__kuro', 's__yukio'], 5: ['s__rin', 's__unnamed1'], 6: ['s__yukio']}
        g, v, r = world(presence=presence); v = overlay_names(v)
        items = sets_chapter(g, v, r, CFG)['items']
        fams = {i['family'] for i in items}
        self.assertEqual(fams, {'partner_set', 'shared_set'})
        for i in items:
            self.assertEqual(check(i, g, v, r, CFG), {'verified': True, 'errors': []}, i['question'])
            self.assertEqual(i['addition'], {'batch': '2026-12', 'kind': 'multi_answer'})
            self.assertGreaterEqual(len(i['answer']['value']), 2)
        partner = next(i for i in items if i['family'] == 'partner_set' and i['evidence']['lines'][0]['page_id'].endswith('p001'))
        self.assertEqual(partner['answer']['value'], ['Kuro', 'Mephisto', 'Yukio'])  # Rin speaks on page 1
        shared = next(i for i in items if i['family'] == 'shared_set')
        self.assertEqual(sorted(shared['answer']['value']), ['Kuro', 'Rin', 'Yukio'])  # pages 1 and 4
        bad = copy.deepcopy(partner); bad['answer']['identity_ids'] = bad['answer']['identity_ids'][:2]; bad['answer']['value'] = bad['answer']['value'][:2]
        self.assertIn('answer_set', check(bad, g, v, r, CFG)['errors'])
        # an unnamed person on the page makes "all named characters" ambiguous: no partner_set there
        g2, v2, r2 = world(presence={**presence, 1: presence[1] + ['s__unnamed1']}); v2 = overlay_names(v2)
        self.assertFalse(any(i['family'] == 'partner_set' and i['evidence']['lines'][0]['page_id'].endswith('p001')
                             for i in sets_chapter(g2, v2, r2, CFG)['items']))
        self.assertIn('unnamed_on_page', check(partner, g2, v2, r2, CFG)['errors'])


class PageFamilyTests(unittest.TestCase):
    def test_differences(self):
        g, v, r = pool_world()  # dialogue texts per page 2, 6, 4, 1; character boxes 3, 2, 2, 1
        items = page_chapter(g, v, PAGE_CFG)
        diffs = [i for i in items if i['family'] in ('text_difference', 'apps_difference')]
        self.assertTrue(diffs)
        for i in diffs:
            self.assertEqual(page_check(i, g, v, r, PAGE_CFG), {'verified': True, 'errors': []})
            self.assertGreater(i['answer']['value'], 0)
            self.assertEqual(i['addition']['kind'], 'difference')
        top = next(i for i in diffs if i['family'] == 'text_difference')
        self.assertTrue(top['question'].startswith('How many more pieces of dialogue or narration text are on page 2 than on page'))
        bad = copy.deepcopy(top); bad['answer']['value'] += 1
        self.assertIn('difference', page_check(bad, g, v, r, PAGE_CFG)['errors'])

    def test_constraint_set(self):
        g, v, r = pool_world()
        pages = g['page_ids']
        # page 1: Rin, Yukio, Kuro drawn (+ an unnamed person); page 4: Rin, Yukio, Shiro drawn (no unnamed): shared = Rin, Yukio
        g['facts'] = [f for f in g['facts'] if not (f['rel'] == 'present' and f['args'][1] in (pages[0], pages[3]))]
        for i, (w, p) in enumerate([('s__rin', 0), ('s__yukio', 0), ('s__kuro', 0), ('s__unnamed', 0), ('s__rin', 3), ('s__yukio', 3), ('s__shiro', 3)]):
            g['facts'].append({'fact_id': f'x{i}', 'rel': 'present', 'args': [w, pages[p]], 'origin': 'H', 'answer_eligible': True})
        items = [i for i in page_chapter(g, v, PAGE_CFG) if i['family'] == 'constraint_set']
        self.assertEqual([i['question'] for i in items], ['Which named characters are drawn on page 1 and are drawn on page 4? Name all of them.'])
        self.assertEqual(items[0]['answer']['value'], ['Rin Okumura', 'Yukio Okumura'])
        self.assertEqual(page_check(items[0], g, v, r, PAGE_CFG), {'verified': True, 'errors': []})


class ListScoringTests(unittest.TestCase):
    def test_release_answer_and_scorer(self):
        names = {'s__rin': ('Rin Okumura', ('Rin', 'Rin Okumura'), ()), 's__yuk': ('Yukio Okumura', ('Yukio', 'Yukio Okumura'), ())}
        a, why = _answer({'answer_format': 'character_set', 'answer': {'type': 'character_set', 'identity_ids': ['s__rin', 's__yuk'],
                                                                         'value': ['Rin Okumura', 'Yukio Okumura']}}, names)
        self.assertEqual(a['format'], 'character_list')
        self.assertEqual(_answer({'answer_format': 'character_set', 'answer': {'type': 'character_set', 'identity_ids': ['s__rin', 's__x'],
                                                                                'value': []}}, names), (None, 'answer_name_not_usable'))
        # v0.4: each name scores the share of its chapter name; wrong extra names count in the denominator
        cases = {'Final answer: Yukio Okumura and Rin Okumura': (True, 1.0), 'Final answer: Yukio and Rin Okumura': (False, 0.75),
                 'Final answer: Rin Okumura': (False, 0.5), 'Final answer: Rin Okumura, Yukio Okumura, Shiro': (False, 2 / 3),
                 'Final answer: Okumura': (False, 0.0)}
        for reply, (ok, part) in cases.items():
            self.assertEqual(S.correct('character_list', a, reply), ok, reply)
            self.assertAlmostEqual(S.partial('character_list', a, reply), part)
        out = S.score([{'id': 'q', 'answer_kind': 'character_list', 'track': 'official', 'category': 'character', 'split': 'seen'}],
                      [{'id': 'q', 'answer': a}], [{'id': 'q', 'prediction': 'Final answer: Rin Okumura'}])
        self.assertEqual(out['headline_official_accuracy'], 0.0)
        self.assertEqual(out['extra_partial_character_list']['track:official']['partial_score'], 50.0)


if __name__ == '__main__':
    unittest.main()
