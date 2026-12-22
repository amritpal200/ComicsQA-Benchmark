"""P2 deep chains (story_deep.1): generator and independent checker on real data (skipped without the data)."""
import copy
import unittest
from pathlib import Path

BENCH = Path('/data/151-3/comics/ComicsQA_Benchmark')
HAVE = (BENCH / 'evidence/ckg/v1/manifest.json').exists()


def load(cid):
    from comics_qa.tasks.graph.crl.artifacts import load_world
    from comics_qa.tasks.graph.crl.rich_contract import load_optional
    from comics_qa.benchmark1000.story_names import overlay
    from comics_qa.benchmark1000.story_families import DEFAULTS
    from comics_qa.benchmark1000.story_deep import DEEP_DEFAULTS, relax_config
    roots = [BENCH / p for p in ('evidence/ckg/v1', 'evidence/name_visibility/v1', 'evidence/ckg3/v1')]
    cfg = {**DEFAULTS, **DEEP_DEFAULTS, 'coverage_relax': relax_config(BENCH),
           'display_names': str(Path(__file__).resolve().parents[2] / 'configs/benchmark1000/display_names_v2.json')}
    g, v, pins = load_world(roots[0], roots[1], cid); rich = load_optional(*roots, cid, pins)
    return g, overlay(v, cfg), rich, cfg


@unittest.skipUnless(HAVE, 'benchmark data not available')
class DeepTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from comics_qa.benchmark1000.story_deep import chapter
        cls.data = load('assassination-classroom__c001')
        cls.result = chapter(*cls.data)

    def test_worked_example_path_is_a_candidate(self):
        from comics_qa.benchmark1000.story_deep import Deep, joint_candidates
        d = Deep(*self.data)
        paths = {(c[3], c[4].split('__')[1], c[5]) for c in joint_candidates(d)}
        self.assertIn((31, 'korosensei', 33), paths)

    def test_items_verified_and_tampering_rejected(self):
        from comics_qa.benchmark1000.story_check import check
        g, v, rich, cfg = self.data
        items = self.result['items']
        self.assertTrue({i['family'] for i in items} >= {'joint_speaker_switch', 'derived_interval'})
        for item in items:
            self.assertEqual(check(item, g, v, rich, cfg), {'verified': True, 'errors': []})
            self.assertEqual(item['addition'], {'batch': '2026-12-p2', 'kind': 'deep_chain'})
            self.assertNotRegex(item['question'].split('"')[0], r'page \d')
        joint = next(i for i in items if i['family'] == 'joint_speaker_switch')
        bad = copy.deepcopy(joint); bad['answer']['value'] += 1
        self.assertIn('answer', check(bad, g, v, rich, cfg)['errors'])
        bad = copy.deepcopy(joint); bad['question'] = bad['question'].replace('speak next?', 'next drawn?')
        self.assertIn('question', check(bad, g, v, rich, cfg)['errors'])
        bad = copy.deepcopy(joint); bad['evidence']['relation'] = 'drawn'
        self.assertTrue(check(bad, g, v, rich, cfg)['errors'])
        der = next(i for i in items if i['family'] == 'derived_interval')
        bad = copy.deepcopy(der); bad['answer']['value'] += 1
        self.assertIn('answer', check(bad, g, v, rich, cfg)['errors'])
        bad = copy.deepcopy(der); bad['evidence']['lines'] = bad['evidence']['lines'][::-1]
        self.assertTrue(check(bad, g, v, rich, cfg)['errors'])

    def test_strict_coverage_needs_complete_pages(self):
        from comics_qa.benchmark1000.story_check import check
        g, v, rich, cfg = self.data
        strict = {k: x for k, x in cfg.items() if k != 'coverage_relax'}
        # every item either still verifies under strict coverage or fails only for coverage reasons (never a wrong answer)
        for item in self.result['items']:
            errs = check(item, g, v, rich, strict)['errors']
            self.assertFalse(set(errs) & {'question', 'quote_order', 'switch_identity', 'shortcut_follow_A_or_B'}, errs)


if __name__ == '__main__':
    unittest.main()


@unittest.skipUnless(HAVE, 'benchmark data not available')
class DeepV2Tests(unittest.TestCase):
    def test_state_and_bridge_verified_and_tampering_rejected(self):
        from comics_qa.benchmark1000.story_check import check
        from comics_qa.benchmark1000.story_deep import chapter2
        from comics_qa.benchmark1000.story_names import settings
        g, v, rich, cfg = load('bleach__c001')
        cfg = settings(dict(cfg))
        items = chapter2(g, v, rich, cfg)['items']
        fams = {i['family'] for i in items}
        self.assertEqual(fams, {'state_transition_page', 'temporal_bridge_rare'})
        for item in items: self.assertEqual(check(item, g, v, rich, cfg), {'verified': True, 'errors': []})
        st = next(i for i in items if i['family'] == 'state_transition_page')
        bad = copy.deepcopy(st); bad['answer']['value'] -= 1
        self.assertIn('answer', check(bad, g, v, rich, cfg)['errors'])
        br = next(i for i in items if i['family'] == 'temporal_bridge_rare')
        self.assertEqual(br['answer']['value'], 'Karin')
        self.assertNotIn(br['answer']['identity_id'], br['evidence']['main_characters'])
        bad = copy.deepcopy(br); bad['answer']['identity_id'] = br['evidence']['main_characters'][0]
        self.assertIn('answer', check(bad, g, v, rich, cfg)['errors'])
