"""Review 2026-11-05 findings 1-3: complexity labels are re-derived, event absence needs closed coverage, shortcut tagged."""
import copy
import unittest
from comics_qa.benchmark1000.story_check import certify, check
from comics_qa.benchmark1000.story_families import chapter
from comics_qa.benchmark1000.story_events import chapter as event_chapter
from comics_qa.benchmark1000.story_profile import profile
from test_story_families import CFG, world
from test_story_events import CFG as EVENT_CFG, setup

PRESENCE = {1: ['s__rin', 's__yukio', 's__unnamed1'], 2: ['s__yukio', 's__rin', 's__mephisto'], 3: ['s__mephisto', 's__shiro'],
            4: ['s__shiro'], 5: ['s__rin', 's__kuro'], 6: ['s__yukio', 's__kuro']}


class ComplexityTests(unittest.TestCase):
    def test_declared_labels_must_match_certificate(self):
        g, v, r = world(presence=PRESENCE)
        items = chapter(g, v, r, CFG)['items']
        pos = {p: i for i, p in enumerate(g['page_ids'])}
        for item in items:
            c = certify(item, pos)
            self.assertEqual((item['complexity']['story_hops'], item['complexity']['necessary_pages']), (c['operations'], c['pages']))
        nsp = next(i for i in items if i['family'] == 'next_speech_partner')
        self.assertEqual(certify(nsp, pos)['depth'], 3)
        bad = copy.deepcopy(nsp); bad['complexity']['story_hops'] = 99; bad['complexity']['necessary_pages'] = []  # reviewer's reproduction
        self.assertEqual(sorted(e for e in check(bad, g, v, r, CFG)['errors'] if e.startswith('complexity')), ['complexity_hops', 'complexity_pages'])

    def test_shared_character_pages_must_both_be_necessary(self):
        presence = {1: ['s__rin', 's__kuro'], 2: ['s__yukio'], 3: ['s__mephisto'], 4: ['s__shiro', 's__kuro'], 5: ['s__rin'], 6: ['s__yukio']}
        g, v, r = world(presence=presence)
        item = next(i for i in chapter(g, v, r, CFG)['items'] if i['family'] == 'shared_character')
        self.assertTrue(check(item, g, v, r, CFG)['verified'])
        g2, v2, r2 = world(presence={**presence, 4: ['s__kuro']})  # page 4 alone already names Kuro
        self.assertIn('page_not_necessary', check(item, g2, v2, r2, CFG)['errors'])
        self.assertFalse(any(i['family'] == 'shared_character' for i in chapter(g2, v2, r2, CFG)['items']))


class EventCoverageTests(unittest.TestCase):
    def test_actor_choice_needs_closed_coverage_and_drawn_actor(self):  # reviewer's reproduction: all coverage open
        g, v, r, facts = setup(); events = {f['fact_id']: f for f in facts}
        item = next(i for i in event_chapter(g, v, r, facts, EVENT_CFG)['items'] if i['family'] == 'event_actor_choice')
        self.assertTrue(check(item, g, v, r, EVENT_CFG, events=events)['verified'])
        g_open = copy.deepcopy(g)
        for c in g_open['coverage']: c['status'] = 'open'
        self.assertIn('coverage_open', check(item, g_open, v, r, EVENT_CFG, events=events)['errors'])
        page = item['evidence']['events'][0]['page_id']
        g_gone = copy.deepcopy(g)
        g_gone['facts'] = [f for f in g_gone['facts'] if not (f['rel'] == 'present' and f['args'][1] == page)]
        self.assertIn('event_actor_not_drawn', check(item, g_gone, v, r, EVENT_CFG, events=events)['errors'])

    def test_profile_tags_presence_shortcut(self):
        g, v, r, facts = setup()
        items = event_chapter(g, v, r, facts, EVENT_CFG)['items']
        tags = {i['family']: profile(i)['shortcut'] for i in items}
        self.assertEqual(tags, {'event_actor_choice': 'presence_only', 'event_order': None})


class UnnamedChoiceRuleTests(unittest.TestCase):
    """User decision 2026-12-02: 4 named options exactly when unnamed people are drawn on the answer pages."""
    def test_partner_becomes_choice_only_with_unnamed_people(self):
        cfg = dict(CFG, choice_when_unnamed=True)
        clean = {1: ['s__rin', 's__yukio'], 2: ['s__yukio', 's__mephisto'], 3: ['s__mephisto', 's__shiro'], 4: ['s__shiro', 's__kuro'],
                 5: ['s__rin', 's__kuro'], 6: ['s__yukio', 's__kuro']}
        g, v, r = world(presence=clean)
        open_items = [i for i in chapter(g, v, r, cfg)['items'] if i['family'] == 'conversation_partner']
        self.assertTrue(open_items)
        for i in open_items:
            self.assertEqual((i['options'], i['evidence']['unnamed_pages']), ([], []))
            self.assertEqual(check(i, g, v, r, cfg), {'verified': True, 'errors': []})
        crowd = {p: ws + ['s__unnamed1'] for p, ws in clean.items()}
        g2, v2, r2 = world(presence=crowd)
        choice = [i for i in chapter(g2, v2, r2, cfg)['items'] if i['family'] == 'conversation_partner']
        self.assertTrue(choice)
        for i in choice:
            self.assertEqual(len(i['options']), 4)
            self.assertIn(' Choose one: ', i['question'])
            self.assertEqual(check(i, g2, v2, r2, cfg), {'verified': True, 'errors': []})
            gold = i['answer']['identity_id']; page = i['evidence']['lines'][0]['page_id']
            for o in i['options']:
                if o['identity_id'] != gold: self.assertNotIn(o['identity_id'], {c for p, ws in crowd.items() for c in ws if g2['page_ids'][p - 1] == page})
        # The same open question is rejected when unnamed people are on its page, and a choice question without them.
        self.assertIn('choice_rule_form', check(open_items[0], g2, v2, r2, cfg)['errors'])


if __name__ == '__main__':
    unittest.main()
