import unittest
from comics_qa.benchmark1000.story_check import check
from comics_qa.benchmark1000.story_families import DEFAULTS, chapter, display_name
from comics_qa.benchmark1000.story_names import apply
from tests.benchmark1000.test_story_families import world

DOC = {'version': 'display_names.test', 'stopwords': ['the', 'of', 'and'], 'blocked_parts': {'words': ['lord', 'boy']},
       'descriptive': {'identities': {'s__kuro': 'Lord of the Coast'}}}
FULL = {'s__rin': 'Rin Okumura', 's__yukio': 'Yukio Okumura', 's__mephisto': 'Mephisto Pheles', 's__shiro': 'Jack the Ripper',
        's__kuro': 'Lord of the Coast'}
SEEN = {'s__rin': ['Rin'], 's__yukio': ['Yukio', 'Okumura'], 's__mephisto': ['Mephisto Pheles'], 's__shiro': ['the'], 's__kuro': ['the']}


def overlay_world():
    g, v, r = world()
    v = {'evidence': [{'evidence_id': f'namevis:{k}:{f}', 'form': f, 'page_id': g['page_ids'][0]} for k, fs in SEEN.items() for f in fs],
         'visibility': [{'identity_id': k, 'canonical_name': n, 'canonical_visible': n in SEEN[k], 'generic': False,
                         'verified_forms': SEEN[k], 'verified_evidence_ids': [f'namevis:{k}:{f}' for f in SEEN[k]]} for k, n in FULL.items()]}
    return g, apply(v, DOC, 'sha'), r


class DisplayNameOverlayTests(unittest.TestCase):
    def test_rules(self):
        _, v, _ = overlay_world(); x = {r['identity_id']: r for r in v['visibility']}
        self.assertEqual(display_name(x['s__rin']), 'Rin Okumura')                      # part visible -> full name shown
        self.assertEqual(x['s__rin']['verified_forms'], ['Rin', 'Rin Okumura'])          # shared family name not accepted
        self.assertEqual(x['s__yukio']['name_overlay']['visible_evidence_forms'], ['Yukio'])  # shared part is no evidence
        self.assertEqual(display_name(x['s__mephisto']), 'Mephisto Pheles')
        self.assertIsNone(display_name(x['s__shiro']))                                   # only a stopword was "visible"
        self.assertEqual(x['s__shiro']['verified_forms'], [])
        self.assertEqual(x['s__kuro']['name_overlay']['kind'], 'descriptive')            # role description filtered
        self.assertIsNone(display_name(x['s__kuro']))
        self.assertEqual(x['s__rin']['verified_evidence_ids'], ['namevis:s__rin:Rin'])

    def test_chapter_form_v2(self):
        """display_names.2 (2026-12-04): names shown as the chapter writes them; full/chapter names and written forms recorded."""
        g, _, _ = overlay_world()
        v = {'evidence': [{'evidence_id': f'namevis:{k}:{f}', 'form': f, 'page_id': g['page_ids'][i]} for i, (k, fs) in enumerate(SEEN.items()) for f in fs],
             'visibility': [{'identity_id': k, 'canonical_name': n, 'canonical_visible': n in SEEN[k], 'generic': False,
                             'verified_forms': SEEN[k], 'verified_evidence_ids': [f'namevis:{k}:{f}' for f in SEEN[k]]} for k, n in FULL.items()]}
        x = {r['identity_id']: r for r in apply(v, {**DOC, 'display': 'chapter_form'}, 'sha')['visibility']}
        self.assertEqual(display_name(x['s__rin']), 'Rin')                    # only "Rin" is written
        self.assertEqual(x['s__rin']['name_overlay']['full_name'], 'Rin Okumura')
        self.assertEqual(x['s__rin']['name_overlay']['written_forms'], {'Rin': [g['page_ids'][0]]})
        self.assertEqual(display_name(x['s__yukio']), 'Yukio Okumura')        # both parts written (separately): full name
        self.assertEqual(display_name(x['s__mephisto']), 'Mephisto Pheles')
        self.assertIsNone(display_name(x['s__shiro']))

    def test_without_overlay_unchanged(self):
        self.assertEqual(display_name({'canonical_name': 'Rin Okumura', 'canonical_visible': False, 'generic': False,
                                       'verified_forms': ['Rin']}), 'Rin')

    def test_items_use_full_names_and_check(self):
        g, v, r = overlay_world(); cfg = dict(DEFAULTS, per_family=4)
        items = chapter(g, v, r, cfg)['items']
        self.assertTrue(items)
        shown = {o['text'] for i in items for o in i.get('options', []) if o.get('identity_id')}
        shown |= {i['answer']['value'] for i in items if i['answer'].get('type') == 'character'}
        self.assertTrue(shown <= {'Rin Okumura', 'Yukio Okumura', 'Mephisto Pheles'}, shown)
        for item in items:
            self.assertTrue(check(item, g, v, r, cfg)['verified'], (item['question'], check(item, g, v, r, cfg)))


if __name__ == '__main__':
    unittest.main()
