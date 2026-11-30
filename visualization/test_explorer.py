"""Integration checks against the saved chapter used by the walkthrough."""
import os
from pathlib import Path
import unittest

from server import DEFAULT_ROOT, Explorer


class ExplorerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(os.environ.get("COMICSQA_TEST_ROOT", DEFAULT_ROOT))
        if not (root / "core/v1/chapters.jsonl").exists():
            raise unittest.SkipTest("Saved benchmark is unavailable")
        cls.explorer = Explorer(root)
        cls.chapter = "dragon-ball__c002"

    def test_page_to_relation_to_source(self):
        data = self.explorer.chapter(self.chapter)
        first_page = data["meta"]["page_ids"][0]
        self.assertTrue(self.explorer.image(first_page).is_file())
        relation = next(row for row in data["facts"] if row[1:3] == ["present", ["dragon-ball__bulma", first_page]])
        fact = self.explorer.detail(self.chapter, relation[0])
        self.assertEqual(fact["args"], relation[2])
        premises = [self.explorer.detail(self.chapter, p) for p in fact["premises"]]
        self.assertTrue(any(p["rel"] == "is_char" for p in premises))
        with self.assertRaises(KeyError):
            self.explorer.image("../../etc/passwd")

    def test_real_executions_distinguish_exact_from_unknown(self):
        count = self.explorer.execute(self.chapter, "count(texts(ctx()))")
        self.assertEqual(count["execution"]["result"]["value"], 183)
        self.assertTrue(count["check"]["proof_valid"])
        self.assertTrue(count["execution"]["result"]["exact"])
        incomplete = self.explorer.execute(self.chapter, 'count(pages_speaking(char("Bulma")))')
        self.assertEqual(incomplete["execution"]["result"]["status"], "UNKNOWN")
        self.assertTrue(incomplete["check"]["proof_valid"])
        self.assertFalse(incomplete["check"]["accepted_for_generation"])
        for identifier in incomplete["execution"]["proof"]["certificates"][:2]:
            self.assertIn("status", self.explorer.detail(self.chapter, identifier))
