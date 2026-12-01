"""X2 relational families: generation on a synthetic 12-page chapter, independent re-check, tampering."""
import copy
import random
import unittest
from comics_qa.benchmark1000.story_check import check
from comics_qa.benchmark1000.story_families import DEFAULTS as STORY_DEFAULTS
from comics_qa.benchmark1000.story_profile import profile
from comics_qa.benchmark1000.story_relational import DEFAULTS, chapter

C = 'r__c001'
NAMES = {'r__ann': 'Ann Lee', 'r__bob': 'Bob Ray', 'r__cid': 'Cid Moe', 'r__dee': 'Dee Fox', 'r__eve': 'Eve Kim'}
WORDS = 'apple river stone cloud lantern forest window silver garden harbor candle meadow mirror thunder ribbon valley'.split()
SPEAKERS = ['r__ann', 'r__bob', 'r__cid', 'r__dee', 'r__ann', 'r__bob', 'r__cid', 'r__dee', 'r__ann', 'r__bob', 'r__cid', 'r__eve']
PRESENCE = {1: ['r__ann', 'r__eve'], 2: ['r__bob', 'r__cid'], 3: ['r__cid', 'r__eve', 'r__ann'], 4: ['r__dee', 'r__bob'],
            5: ['r__ann', 'r__dee'], 6: ['r__bob', 'r__eve', 'r__dee'], 7: ['r__cid', 'r__ann'], 8: ['r__dee', 'r__cid'],
            9: ['r__ann', 'r__bob'], 10: ['r__bob', 'r__dee'], 11: ['r__cid', 'r__eve', 'r__bob'], 12: ['r__eve', 'r__ann']}


def fact(i, rel, *args):
    return {'fact_id': f'f:{rel}{i}', 'rel': rel, 'args': list(args), 'origin': 'H', 'answer_eligible': True}


def world(presence=PRESENCE):
    pages = [f'{C}__p{n:03d}' for n in range(1, 13)]
    facts, transcripts = [], []
    for i, who in enumerate(SPEAKERS):
        p = i + 1; text, app = f'{pages[i]}__htext{i:02d}', f'{pages[i]}__hchar{i:02d}'
        rng = random.Random(i); quote = ' '.join(''.join(rng.choice('bcdfghjklmnpqrstvwxz') for _ in range(6)) for _ in range(5))
        facts += [fact(i, 'on_page', text, pages[i]), fact(i, 'is_line', text), fact(i, 'spoken_by', text, app), fact(i, 'is_char', app, who)]
        transcripts.append({'id': f'transcript:{i}', 'text_id': text, 'consensus': quote, 'magi_text': quote.upper(),
                            'paddle_text': quote, 'quote_eligible': True})
    for j, (who, p) in enumerate([(w, p) for p in presence for w in presence[p]]):
        facts.append(fact(100 + j, 'present', who, pages[p - 1]))
    coverage = [{'page_id': pg, 'family': f, 'status': 'closed_assumed', 'coverage_id': f'cov:{n}{f}'}
                for n, pg in enumerate(pages) for f in ('char_boxes', 'names', 'text_boxes', 'speaker_links')]
    g = {'chapter_id': C, 'page_ids': pages, 'facts': facts, 'coverage': coverage,
         'nodes': [{'id': C, 'type': 'Chapter', 'split': 'unseen'}] + [{'id': k, 'type': 'Character', 'generic': False} for k in NAMES]}
    v = {'visibility': [{'identity_id': k, 'canonical_name': n, 'canonical_visible': True, 'generic': False, 'display_name': n,
                         'verified_forms': [n, n.split()[0]], 'verified_evidence_ids': ['namevis:' + k]} for k, n in NAMES.items()]}
    return g, v, {'transcripts': transcripts}


CFG = {**STORY_DEFAULTS, **DEFAULTS, 'per_family': 6, 'clue_attempts': 3000}


class RelationalTests(unittest.TestCase):
    def setUp(self):
        self.g, self.v, self.r = world()
        out = chapter(self.g, self.v, self.r, CFG)
        self.items, self.rejected = out['items'], out['rejected']
        self.by = {f: [i for i in self.items if i['family'] == f] for f in ('clue_puzzle', 'same_speaker', 'relation_check')}

    def test_generates_and_verifies(self):
        self.assertEqual(self.rejected, [])
        for fam, items in self.by.items(): self.assertTrue(items, fam)
        for item in self.items:
            self.assertEqual(check(item, self.g, self.v, self.r, CFG), {'verified': True, 'errors': []}, item['question'])
            self.assertEqual(profile(item)['content_category'], 'multi_hop')
            self.assertNotRegex(item['question'], r'\bpage \d')
        for item in self.by['clue_puzzle']:
            self.assertIn('long_relational', item['reasoning_tags'])
            self.assertTrue(profile(item)['long_relational'])
            self.assertGreaterEqual(len(item['complexity']['necessary_pages']), 3)

    def test_clue_puzzle_tampering(self):
        item = self.by['clue_puzzle'][0]
        bad = copy.deepcopy(item); bad['reasoning_tags'].remove('long_relational')
        self.assertIn('long_relational_tag', check(bad, self.g, self.v, self.r, CFG)['errors'])
        bad = copy.deepcopy(item); bad['evidence']['target'] = next(c for c in NAMES if c != item['evidence']['target'])
        self.assertFalse(check(bad, self.g, self.v, self.r, CFG)['verified'])
        page = item['evidence']['clues'][0]['page_id']
        g2 = copy.deepcopy(self.g)
        for c in g2['coverage']:
            if c['page_id'] == page: c['status'] = 'open'
        self.assertIn('coverage_open', check(item, g2, self.v, self.r, CFG)['errors'])

    def test_same_speaker_and_relation_check_tampering(self):
        s = copy.deepcopy(self.by['same_speaker'][0]); s['answer']['value'] = 'A' if s['answer']['value'] != 'A' else 'B'
        self.assertIn('gold', check(s, self.g, self.v, self.r, CFG)['errors'])
        rc = copy.deepcopy(self.by['relation_check'][0]); rc['evidence']['statements'][0]['truth'] = not rc['evidence']['statements'][0]['truth']
        self.assertIn('statement_truth:1', check(rc, self.g, self.v, self.r, CFG)['errors'])


if __name__ == '__main__':
    unittest.main()


class LinePuzzleTests(unittest.TestCase):
    def test_line_answer_puzzle(self):
        g, v, r = world()
        cfg = dict(CFG, line_puzzles=True)
        items = [i for i in chapter(g, v, r, cfg)['items'] if i['family'] == 'clue_puzzle_line']
        self.assertTrue(items)
        for item in items:
            self.assertEqual(check(item, g, v, r, cfg), {'verified': True, 'errors': []}, item['question'])
            self.assertIn('long_relational', item['reasoning_tags'])
            self.assertLessEqual(sum(c['kind'] == 'not_drawn' for c in item['evidence']['clues']), 1)
            gold = next(l for l in item['evidence']['lines'] if l['text_id'] == item['answer']['text_id'])
            self.assertEqual(gold['speaker'], item['evidence']['target'])
        bad = copy.deepcopy(items[0]); bad['answer']['value'] = 'A' if bad['answer']['value'] != 'A' else 'B'
        self.assertIn('gold', check(bad, g, v, r, cfg)['errors'])
        # A role description is never the hidden "named character".
        v2 = copy.deepcopy(v)
        for x in v2['visibility']:
            if x['identity_id'] == items[0]['evidence']['target']: x['name_overlay'] = {'kind': 'descriptive'}
        self.assertIn('target_not_a_name', check(items[0], g, v2, r, cfg)['errors'])
