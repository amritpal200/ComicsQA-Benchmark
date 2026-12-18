"""P2 step 1 (graph_discovery.1): the worked example of docs/notes/question_ideas.md is found exactly."""
import tempfile
import unittest
from pathlib import Path
from comics_qa.benchmark1000.graph_discovery import run

BENCH = Path('/data/151-3/comics/ComicsQA_Benchmark')


@unittest.skipUnless((BENCH / 'evidence/ckg/v1/manifest.json').exists(), 'benchmark data not available')
class WorkedExampleTests(unittest.TestCase):
    def test_assassination_classroom_c001(self):
        with tempfile.TemporaryDirectory() as d:
            r = run(BENCH, Path(d) / 'out', ['assassination-classroom__c001'])
        paths = r['families']['joint_speaker_switch']['hardest_examples'] + [r['families']['joint_speaker_switch']['near_miss'] or {}]
        hit = [e for e in paths if e.get('quote_pages') == [10, 21]]
        self.assertTrue(hit, 'worked example not found')
        e = hit[0]
        self.assertEqual((e['A'], e['B'], e['joint_page'], e['answer'], e['contrast_next_drawn']), ('Kayano', 'Nagisa', 31, 33, 32))
        self.assertIn('korosensei', e['C'])
        for fam in r['families'].values():  # stage counts never grow
            s = list(fam['stages'].values())
            self.assertEqual(s, sorted(s, reverse=True))


if __name__ == '__main__':
    unittest.main()
