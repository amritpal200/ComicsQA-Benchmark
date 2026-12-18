"""Plan P1 (2026-12-18): display wordings applied to checked items; canonical question kept."""
import copy
import re
import unittest
from pathlib import Path
from comics_qa.benchmark1000 import wording as W

CFG = str(Path(__file__).resolve().parents[2] / 'configs/benchmark1000/wordings_v2.json')
TEXT_RULE = ('This includes text in speech bubbles, thought bubbles and narration boxes. Do not count sound effects or text that '
             'is part of the drawing, such as signs, book covers or labels.')


def row(i, family, question, answer='A', pair=None):
    return {'id': 'cqa:%03d' % i, 'chapter_id': 'c', 'family': family, 'question': question, 'answer': {'value': answer},
            'source': {'item_id': 'story:%03d' % i}, '_pair': pair}


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.cfg = W.load(CFG)

    def test_slots_and_duplicates(self):
        for key, f in self.cfg['families'].items():
            want = set(W.SLOT.findall(f['canonical'])) - {'conditions'}
            for w in f['wordings']:
                got = set(W.SLOT.findall(w))
                if 'conditions' in W.SLOT.findall(f['canonical']):
                    self.assertTrue(got & {'cond_s', 'cond_p'}, w); got -= {'cond_s', 'cond_p'}
                self.assertEqual(got, want, (key, w))
            self.assertEqual(len(set(f['wordings'])), len(f['wordings']), key)
        for group in self.cfg['sentences'].values():
            for k, v in group.items():
                for w in v['wordings']: self.assertEqual(set(W.SLOT.findall(w)), set(W.SLOT.findall(v['canonical'])), w)

    def test_meaning_rules(self):
        fam = self.cfg['families']
        for w in fam['line_of_character']['wordings']:  # never presuppose that the character speaks
            self.assertTrue(re.search(r'if anything|option|statement|or nothing', w), w)
        for w in fam['event_order']['wordings']:  # order shown in the chapter, not story time
            self.assertNotIn('happen', w)
        for w in fam['next_speech_partner']['wordings']:  # the FIRST later speaking page, never 'a later page'
            self.assertTrue(re.search(r'\bnext\b|\bfirst\b', w), w)
        for w in fam['next_appearance']['wordings'] + fam['quote_speaker_next_page']['wordings']:
            self.assertTrue(re.search(r'\bnext\b|\bfirst\b', w), w)
        for w in fam['count_apps']['wordings']: self.assertNotIn('drawn characters', w)
        for key in ('shared_set', 'shared_character'):
            for w in fam[key]['wordings']: self.assertTrue(re.search(r'\bboth\b|also|as well|in common', w), w)


class ApplyTests(unittest.TestCase):
    def test_round_trip_rotation_pairs_and_check(self):
        rows = [row(i, 'count_texts', 'How many pieces of dialogue or narration text are on page %d? %s' % (i + 1, TEXT_RULE), str(i % 3))
                for i in range(30)]
        rows += [row(100, 'quote_speaker_choice', 'Who says "it\'s you."? Choose one: A) Rin; B) Yukio; C) Kuro; D) Shiro.', 'A', 'p1'),
                 row(101, 'quote_speaker_choice', 'Who says "go home."? Choose one: A) Rin; B) Yukio; C) Kuro; D) Shiro.', 'B', 'p1')]
        rows.append(row(200, 'constraint_set', 'Which named characters are drawn on page 22 and are speakers on page 34? Name all of them.'))
        rows.append(row(201, 'line_count', 'How many text regions on page 3 have Nagisa as their speaker?'))
        rows.append(row(202, 'short', 'Identify the speaker of the text "x" on page 3. Search only ...'))
        orig = {r['id']: r['question'] for r in rows}
        rep = W.apply(rows, CFG, unit_of=lambda r: r['_pair'] or r['source']['item_id'])
        self.assertEqual(rep['kept_canonical'], {'no_wordings_for_family': 1})
        for r in rows:
            self.assertEqual(r['canonical_question'], orig[r['id']])
            self.assertEqual(W.render_check(r, CFG), [], r['question'])
        counts = list(rep['usage']['count_texts'].values())
        self.assertLessEqual(max(counts) - min(counts), 1)  # balanced rotation
        a, b = rows[30], rows[31]
        self.assertEqual(a['wording']['number'], b['wording']['number'])  # contrast pair: same wording
        self.assertTrue(a['question'].endswith(' Choose one: A) Rin; B) Yukio; C) Kuro; D) Shiro.'))
        self.assertIn('"it\'s you."', a['question'])
        cs = rows[32]
        self.assertTrue('are drawn on page 22 and are speakers on page 34' in cs['question'] or
                        'is drawn on page 22 and is a speaker on page 34' in cs['question'], cs['question'])
        self.assertTrue(rows[33]['question'].endswith('however many sentences or printed lines it contains.'))
        self.assertEqual(rows[34]['question'], orig[rows[34]['id']])
        bad = copy.deepcopy(rows[0]); bad['question'] = re.sub(r'\b1\b', '9', bad['question'], count=1)
        self.assertIn('render_mismatch', W.render_check(bad, CFG))

    def test_assignment_ignores_answers(self):
        make = lambda ans: [row(i, 'count_texts', 'How many pieces of dialogue or narration text are on page %d? %s' % (i + 1, TEXT_RULE), ans(i))
                            for i in range(20)]
        r1, r2 = make(lambda i: '1'), make(lambda i: str(i))
        W.apply(r1, CFG); W.apply(r2, CFG)
        self.assertEqual([r['wording']['number'] for r in r1], [r['wording']['number'] for r in r2])

    def test_tidy_and_clues(self):
        self.assertEqual(W.render('Someone says {quote}. Who?', {'quote': 'i can hear his voice.'}), 'Someone says "i can hear his voice." Who?')
        self.assertEqual(W.render('Someone says {quote}. Who?', {'quote': 'i can hear his voice.'}, tidy=False), 'Someone says "i can hear his voice.". Who?')
        q = ('One named character fits all of these clues. (1) They are drawn on the page where someone says "a b.". '
             '(2) They are not drawn on the page where someone says "c d". Who is it?')
        rows = [row(1, 'clue_puzzle', q)]
        W.apply(rows, CFG)
        self.assertEqual(rows[0]['wording']['type'], 'clue_puzzle')
        self.assertEqual(W.render_check(rows[0], CFG), [])
        self.assertIn('"a b."', rows[0]['question']); self.assertIn('"c d"', rows[0]['question'])


if __name__ == '__main__':
    unittest.main()
