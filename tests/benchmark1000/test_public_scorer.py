import importlib.util
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('comicsqa_score', Path(__file__).resolve().parents[2] / 'src/comics_qa/benchmark1000/public_kit/comicsqa_score.py')
S = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(S)
NAME = {'value': 'Rin Okumura', 'accepted_forms': ['Rin', 'Rin Okumura']}


class ScorerTests(unittest.TestCase):
    def test_extract_uses_last_final_answer(self):
        self.assertEqual(S.extract('Final answer: A\nmore thinking\nFinal answer: C'), 'C')
        self.assertEqual(S.extract('B'), 'B')

    def test_character(self):
        for reply in ('Final answer: rin okumura.', 'Final answer: It is Rin Okumura', 'Final answer: RIN OKUMURA'):
            self.assertTrue(S.correct('character', NAME, reply), reply)
        # v0.4 (2026-12-04): a part of a name the chapter writes in full is only partly correct
        for reply in ('Final answer: Rin', 'Final answer: Yukio', 'Final answer: Rin Okumura and Yukio Okumura and Shiro', 'Final answer: Okumura', ''):
            self.assertFalse(S.correct('character', NAME, reply), reply)
        self.assertEqual(S.name_scores('character', NAME, 'Final answer: Rin'), {'ground_truth': 0.5, 'chapter': 0.5, 'unwritten_part': False})

    def test_chapter_name_and_unwritten_part(self):
        kayano = {'value': 'Kayano', 'full_name': 'Kaede Kayano', 'accepted_forms': ['Kaede', 'Kaede Kayano', 'Kayano'],
                  'written_forms': {'Kayano': [30]}}
        expect = {'Kayano': (True, 0.5, 1.0, False), 'Kaede Kayano': (True, 1.0, 1.0, True), 'Kaede': (False, 0.5, 0.0, True)}
        for reply, (ok, gt, ch, unwritten) in expect.items():
            self.assertEqual(S.correct('character', kayano, 'Final answer: ' + reply), ok, reply)
            self.assertEqual(S.name_scores('character', kayano, 'Final answer: ' + reply), {'ground_truth': gt, 'chapter': ch, 'unwritten_part': unwritten})

    def test_long_orders_and_partial_scores(self):
        gold = {'value': list('EFIHJADGCB')}
        self.assertTrue(S.correct('order_letters', gold, 'I think so.\nFinal answer: E, F, I, H, J, A, D, G, C, B'))
        self.assertFalse(S.correct('order_letters', gold, 'Final answer: E, F, I, H, J, A, D, G, B, C'))
        self.assertAlmostEqual(S.partial_other('order_letters', gold, 'Final answer: E, F, I, H, J, A, D, G, B, C'), 44 / 45)
        self.assertEqual(S.partial_other('order_letters', gold, 'Final answer: ' + ', '.join(gold['value'][::-1])), 0)
        self.assertAlmostEqual(S.partial_other('order_letters', {'value': list('BDAC')}, 'Final answer: B, D, A'), 3 / 6)
        self.assertEqual(S.partial_other('letters_per_line', {'value': list('AACB')}, 'Final answer: A, A, C, D'), 0.75)
        self.assertEqual(S.partial_other('letters_per_line', {'value': list('AACB')}, 'Final answer: A, A, C'), 0)
        self.assertAlmostEqual(S.partial_other('set', {'value': [2, 4]}, 'Final answer: 2, 4, 5'), 2 / 3)

    def test_letters_and_numbers(self):
        self.assertTrue(S.correct('choice', {'value': 'B'}, 'Final answer: B'))
        self.assertTrue(S.correct('choice', {'value': 'B'}, 'Final answer: b'))
        self.assertTrue(S.correct('choice', {'value': 'B'}, 'Final answer: (B) "some line"'))
        self.assertFalse(S.correct('choice', {'value': 'B'}, 'Final answer: C'))
        self.assertTrue(S.correct('order_letters', {'value': ['B', 'D', 'A', 'C']}, 'Final answer: B, D, A, C'))
        self.assertFalse(S.correct('order_letters', {'value': ['B', 'D', 'A', 'C']}, 'Final answer: B, A, D, C'))
        self.assertTrue(S.correct('letters_per_line', {'value': ['A', 'A', 'C']}, 'Final answer: A, A, C'))
        self.assertTrue(S.correct('set', {'value': [2, 4]}, 'Final answer: 4, 2'))
        self.assertFalse(S.correct('set', {'value': [2, 4]}, 'Final answer: 2, 4, 5'))
        self.assertTrue(S.correct('set', {'value': []}, 'Final answer: none'))
        self.assertTrue(S.correct('count', {'value': 7}, 'Final answer: 7'))
        self.assertFalse(S.correct('count', {'value': 7}, 'Final answer: 8'))
        self.assertTrue(S.correct('page', {'value': 27}, 'Final answer: page 27'))
        self.assertTrue(S.correct('order_numbers', {'value': [21, 22]}, 'Final answer: 21, 22'))

    def test_words(self):
        self.assertTrue(S.correct('comparison', {'value': 'fewer'}, 'Final answer: less'))
        self.assertTrue(S.correct('comparison', {'value': 'same'}, 'Final answer: the same'))
        self.assertFalse(S.correct('comparison', {'value': 'more'}, 'Final answer: same'))
        self.assertTrue(S.correct('yes_no', {'value': 'no'}, 'Final answer: No.'))
        self.assertTrue(S.correct('line', {'value': 'we just ran out of liquor.'}, 'Final answer: "We just ran out of liquor."'))

    def test_score_groups_and_missing(self):
        qs = [{'id': 'a', 'answer_kind': 'choice', 'track': 'official', 'category': 'dialogue', 'split': 'seen', 'tags': []},
              {'id': 'b', 'answer_kind': 'count', 'track': 'experimental', 'category': 'dialogue', 'split': 'seen', 'tags': []}]
        ans = [{'id': 'a', 'answer': {'value': 'A'}}, {'id': 'b', 'answer': {'value': 3}}]
        out = S.score(qs, ans, [{'id': 'a', 'prediction': 'Final answer: A'}])
        self.assertEqual(out['headline_official_accuracy'], 100.0)
        self.assertEqual(out['headline_official_category_average'], 100.0)
        self.assertEqual(out['missing_predictions'], 1)
        self.assertEqual(out['scores']['track:experimental']['accuracy'], 0.0)
        with self.assertRaises(ValueError): S.score(qs, ans, [{'id': 'a', 'prediction': 'A'}, {'id': 'a', 'prediction': 'B'}])


if __name__ == '__main__':
    unittest.main()
