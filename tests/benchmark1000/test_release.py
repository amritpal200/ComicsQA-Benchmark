import unittest
from comics_qa.benchmark1000.release import _answer, _question_names

NAMES = {'s__rin': ('Rin Okumura', ('Rin', 'Rin Okumura')), 's__role': (None, ())}


def item(fmt, **answer):
    return {'answer_format': fmt, 'answer': answer}


class ReleaseAnswerTests(unittest.TestCase):
    def test_answer_normalization(self):
        self.assertEqual(_answer(item('character', type='char', value='Rin', identity_id='s__rin'), NAMES)[0],
                         {'format': 'character', 'value': 'Rin Okumura', 'accepted_forms': ['Rin', 'Rin Okumura'], 'identity_id': 's__rin',
                          'full_name': 'Rin Okumura', 'written_forms': {}})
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


from comics_qa.benchmark1000.release import _open_answer, _shown_names  # noqa: E402
NAMES3 = {'s__rin': ('Rin Okumura', ('Rin', 'Rin Okumura'), (2, 5)), 's__yuk': ('Yukio Okumura', ('Yukio', 'Yukio Okumura'), (3,)),
          's__role': (None, (), ())}
OPTS = [{'letter': 'A', 'text': 'Rin Okumura', 'identity_id': 's__rin'}, {'letter': 'B', 'text': 'Yukio Okumura', 'identity_id': 's__yuk'}]


class ReleaseFilterTests(unittest.TestCase):
    def test_open_answer_rules(self):
        ok = _open_answer({'family': 'quote_speaker_choice', 'options': OPTS, 'answer': {'value': 'B'}}, NAMES3)
        self.assertEqual((ok[0], ok[2]['value'], ok[2]['accepted_forms']), (True, 'Yukio Okumura', ['Yukio', 'Yukio Okumura']))
        self.assertFalse(_open_answer({'family': 'event_actor_choice', 'options': OPTS, 'answer': {'value': 'A'}}, NAMES3)[0])
        self.assertFalse(_open_answer({'family': 'new_family', 'options': OPTS, 'answer': {'value': 'A'}}, NAMES3)[0])
        self.assertEqual(_open_answer({'family': 'quote_order', 'options': [], 'answer': {'value': []}}, NAMES3), (None, None, None))
        t = _open_answer({'family': 'speaker_table', 'options': OPTS, 'answer': {'value': ['A', 'B', 'A']}}, NAMES3)[2]
        self.assertEqual(t['value'], ['Rin Okumura', 'Yukio Okumura', 'Rin Okumura'])

    def test_shown_names(self):
        item = {'question': 'Who says "rin okumura is here"? Choose one: A) Rin Okumura; B) Yukio Okumura.', 'options': OPTS}
        self.assertEqual(_shown_names(item, {'format': 'choice', 'value': 'A'}, NAMES3), {'Rin Okumura': [2, 5], 'Yukio Okumura': [3]})
        item = {'question': 'Who says "hello there friend"?', 'options': []}
        self.assertEqual(_shown_names(item, {'format': 'character', 'value': 'Rin Okumura', 'identity_id': 's__rin'}, NAMES3), {'Rin Okumura': [2, 5]})


if __name__ == '__main__':
    unittest.main()
