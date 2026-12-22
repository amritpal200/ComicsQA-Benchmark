"""P2 wide / page-range / panel questions and P3 rewrites: verified items pass, tampered items are rejected (real data)."""
import copy
import unittest
from pathlib import Path
from comics_qa.benchmark1000.natural_rewrite import parse, rewrite

BENCH = Path('/data/151-3/comics/ComicsQA_Benchmark')
HAVE = (BENCH / 'evidence/ckg/v1/manifest.json').exists()


class ParseTests(unittest.TestCase):
    def test_old_wordings(self):
        q = ('Identify the speaker of the text "hi there, you." on page 11. Use only pages 12 through 21, inclusive, for the following search. Start immediately '
             'before this range and follow the current person to their next speaking page three times. Keep following the same person. Each new search starts '
             'strictly after the page just found. Which page does the final step reach?')
        fam, d = parse(q)
        self.assertEqual((fam, d), ('nth_speaking_page', {'q': 'hi there, you.', 'p': '11', 'a': '12', 'b': '21', 'k': 'third'}))
        item = {'question': q, 'answer': {'value': 16}, 'chapter_id': 'c', 'split': 'seen', 'item_id': 'old', 'reasoning_structure': 'chain'}
        self.assertEqual(rewrite(item, None, False)['question'], 'On page 11, someone says "hi there, you.". Look at the pages from page 12 to page 21, '
                         'both included, where this speaker speaks. Which page is the third one?')
        self.assertEqual(parse('Who says "x"?'), (None, None))


@unittest.skipUnless(HAVE, 'benchmark data not available')
class RealTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from comics_qa.tasks.graph.crl.artifacts import load_world
        from comics_qa.tasks.graph.crl.rich_contract import load_optional
        from comics_qa.benchmark1000.page_wide import WIDE
        from comics_qa.benchmark1000.page_families import DEFAULTS as PAGE
        from comics_qa.benchmark1000.story_deep import relax_config
        from comics_qa.benchmark1000.story_families import DEFAULTS
        from comics_qa.benchmark1000.story_names import overlay, settings
        from comics_qa.benchmark1000.story_panel import PANEL_DEFAULTS
        from comics_qa.benchmark1000.story_wide import WIDE_DEFAULTS
        roots = [BENCH / p for p in ('evidence/ckg/v1', 'evidence/name_visibility/v1', 'evidence/ckg3/v1')]
        base = settings({'coverage_relax': relax_config(BENCH), 'display_names': str(Path(__file__).resolve().parents[2] / 'configs/benchmark1000/display_names_v2.json')})
        cls.story, cls.page = {**DEFAULTS, **WIDE_DEFAULTS, **PANEL_DEFAULTS, 'per_family': 1, 'order_items': 3, **base}, {**PAGE, **WIDE, **base}
        g, v, pins = load_world(roots[0], roots[1], 'bleach__c001'); cls.w = (g, overlay(v, base), load_optional(*roots, 'bleach__c001', pins))

    def tamper(self, check, item, edit, cfg):
        self.assertEqual(check(item, *self.w, cfg), {'verified': True, 'errors': []}, item['question'])
        bad = copy.deepcopy(item); edit(bad)
        self.assertFalse(check(bad, *self.w, cfg)['verified'], item['family'])

    def test_story_items(self):
        from comics_qa.benchmark1000 import story_panel, story_wide
        from comics_qa.benchmark1000.story_check import check
        items = story_wide.chapter(*self.w, self.story)['items'] + story_panel.chapter(*self.w, self.story)['items']
        self.assertTrue({i['family'] for i in items} >= {'quote_order_long', 'speaker_table_long', 'script_error_long', 'relation_check_long', 'panel_partner', 'panel_count', 'panel_switch'})
        self.assertEqual({len(i['answer']['value']) for i in items if i['family'] == 'quote_order_long'}, {6, 8, 10})
        def wrong(i):
            x = i['answer']['value']
            i['answer']['value'] = x + 1 if isinstance(x, int) else x[::-1] if isinstance(x, list) and len(x) > 1 else x[1:] if isinstance(x, list) else 'Nobody'
        for i in items:
            self.tamper(check, i, wrong, self.story)
            self.tamper(check, i, lambda b: b.update(question=b['question'].replace('the', 'a', 1) + ' '), self.story)
        panel = next(i for i in items if i['family'] == 'panel_partner')
        self.tamper(check, panel, lambda b: b['evidence'].update(panel_id=b['evidence']['panel_id'][:-1] + '9'), self.story)

    def test_page_items(self):
        from comics_qa.benchmark1000.page_families_check import check
        from comics_qa.benchmark1000.page_wide import chapter
        items = chapter(self.w[0], self.w[1], self.page)
        self.assertTrue({i['family'] for i in items} >= {'text_total', 'most_texts_page', 'character_pages', 'all_pages_set'})
        for i in items:
            def wrong(b):
                x = b['answer']['value']; b['answer']['value'] = x + 1 if isinstance(x, int) else x[1:]
            self.tamper(check, i, wrong, self.page)

    def test_rewrite_solver(self):
        from comics_qa.tasks.graph.crl.artifacts import load_world
        from comics_qa.tasks.graph.crl.rich_contract import load_optional
        from comics_qa.benchmark1000.natural_rewrite_check import solve
        roots = [BENCH / p for p in ('evidence/ckg/v1', 'evidence/name_visibility/v1', 'evidence/ckg3/v1')]
        cid = 'assassination-classroom__c001'; g, v, pins = load_world(roots[0], roots[1], cid); rich = load_optional(*roots, cid, pins)
        ask = lambda fam, q: solve({'family': fam, 'question': q}, g, rich, self.page)
        q = 'On page 11, someone says "i\'m the one who disintegrated part of the moon.". On which later page does this speaker speak next?'
        self.assertEqual(ask('next_speaking_page', q)['value'], 13)
        self.assertEqual(ask('next_speaking_page', q.replace('page 11', 'page 12'))['errors'], ['quote_not_found'])

    def test_appearance_fix_and_balanced_options(self):
        from comics_qa.benchmark1000.page_families import Chapter
        from comics_qa.benchmark1000.page_families_check import check
        from comics_qa.benchmark1000.appearance_fix import gaps
        from comics_qa.benchmark1000.story_families import World, strong_first
        ch = Chapter(self.w[0], self.w[1]); x, ((p, q), *_) = next(iter(gaps(ch).items()))
        self.assertGreater(q, p + 1)
        item = {'version': 'appearance_fix.1', 'family': 'next_appearance', 'chapter_id': 'bleach__c001', 'replaces': 'old', 'options': [],
                'question': f'After {ch.names[x]} appears on page {p}, on which later page is this character next drawn?', 'evidence': {'identity_id': x},
                'answer': {'type': 'page', 'value': q}, 'complexity': {'necessary_pages': ch.pages[p - 1:q]}}
        self.tamper(check, item, lambda b: b['answer'].update(value=q + 1), self.page)
        w = World(*self.w); by = sorted(w.names, key=lambda c: len(w.presence.get(c, ())))
        self.assertEqual(strong_first(w, by[1:], by[0], {'balanced_options': True})[0], by[-1])
        self.assertEqual(strong_first(w, by[1:], by[0], {}), by[1:])            # off by default
        self.assertEqual(strong_first(w, by[:-1], by[-1], {'balanced_options': True}), by[:-1])  # the answer is the main character


if __name__ == '__main__':
    unittest.main()
