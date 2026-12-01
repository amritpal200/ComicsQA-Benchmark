import unittest
from comics_qa.benchmark1000.release import _answer, _question_names

NAMES = {'s__rin': ('Rin Okumura', ('Rin', 'Rin Okumura')), 's__role': (None, ())}


def item(fmt, **answer):
    return {'answer_format': fmt, 'answer': answer}


class ReleaseAnswerTests(unittest.TestCase):
    def test_answer_normalization(self):
        self.assertEqual(_answer(item('character', type='char', value='Rin', identity_id='s__rin'), NAMES)[0],
                         {'format': 'character', 'value': 'Rin Okumura', 'accepted_forms': ['Rin', 'Rin Okumura'], 'identity_id': 's__rin'})
        self.assertEqual(_answer(item('character', type='character', value='x', identity_id='s__role'), NAMES), (None, 'answer_name_not_usable'))
        self.assertEqual(_answer(item('multiple_choice', type='choice', value='B'), NAMES)[0], {'format': 'choice', 'value': 'B'})
        self.assertEqual(_answer(item('sequence', type='sequence', value=['B', 'A']), NAMES)[0]['format'], 'order')
        self.assertEqual(_answer(item('multi_part', type='sequence', value=['B', 'B']), NAMES)[0]['format'], 'letters_per_line')
        self.assertEqual(_answer(item('set', type='set', value=[1, 4]), NAMES)[0], {'format': 'set', 'value': [1, 4]})
        self.assertEqual(_answer(item('count', type='int', value=7), NAMES)[0], {'format': 'count', 'value': 7})
        self.assertEqual(_answer(item('boolean', type='bool', value=False), NAMES)[0], {'format': 'yes_no', 'value': 'no'})
        self.assertEqual(_answer(item('multiple_choice', type='cmp', value='more'), NAMES)[0]['format'], 'comparison')
        self.assertEqual(_answer(item('multiple_choice', type='cmp', value='equal'), NAMES)[0]['value'], 'same')
        self.assertEqual(_answer(item('sequence', type='sequence', value=['a line', 'another']), NAMES)[1], 'answer_line_sequence_not_scorable')
        self.assertEqual(_answer(item('x', type='weird', value=1), NAMES)[1], 'answer_format_unknown:weird')

    def test_question_names(self):
        legacy = {'legacy': {'names_in_question': [{'form': 'Rin', 'identity_id': 's__rin'}, {'form': 'x'}]}}
        self.assertEqual(_question_names(legacy), [('Rin', 's__rin')])
        self.assertEqual(_question_names({'question': 'q'}), [])


class ReleaseRefTests(unittest.TestCase):
    def test_free_generation_ref(self):
        a = _answer({'answer_format': 'character', 'answer': {'type': 'character', 'ref': 's__rin', 'value': 'Rin'}}, NAMES)[0]
        self.assertEqual((a['value'], a['identity_id']), ('Rin Okumura', 's__rin'))


if __name__ == '__main__':
    unittest.main()
