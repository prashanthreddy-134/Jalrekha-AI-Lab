import unittest
from pathlib import Path

from tinygen.announcement_writer import generate_grounded_announcement
from tinygen.fact_check import load_facts, check_announcement
import csv
DATA = Path(__file__).resolve().parent.parent / "data"


class GroundedWriterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (DATA / "timetable_facts.csv").open(encoding="utf-8", newline="") as fh:
            cls.rows = list(csv.DictReader(fh))
        cls.facts = load_facts(DATA / "timetable_facts.csv")

    def test_generates_readable_timetable_backed_departure(self):
        result = generate_grounded_announcement("attention passengers", self.rows, max_words=35)
        self.assertIn("departs at", result["text"])
        self.assertLessEqual(result["word_count"], 35)
        self.assertEqual(check_announcement(result["text"].lower(), self.facts), "valid")

    def test_destination_constraint(self):
        result = generate_grounded_announcement("Shimulbari Ghat", self.rows, max_words=35)
        self.assertIn("Shimulbari", result["text"])

    def test_route_and_time_constraint(self):
        result = generate_grounded_announcement("R6 at 08:15", self.rows, max_words=35)
        self.assertEqual(result["route"], "R6")
        self.assertEqual(result["departure"], "08:15")

    def test_origin_constraint(self):
        result = generate_grounded_announcement("from Phulpara Ghat", self.rows, max_words=35)
        self.assertEqual(result["from"], "Phulpara Ghat")

    def test_rejects_unavailable_combination(self):
        with self.assertRaises(ValueError):
            generate_grounded_announcement("R1 at 23:59", self.rows)

    def test_rejects_unsupported_live_events(self):
        with self.assertRaises(ValueError):
            generate_grounded_announcement("ferry delayed due to fog", self.rows)

    def test_respects_word_limit_without_truncating_sentence(self):
        result = generate_grounded_announcement("attention passengers", self.rows, max_words=10)
        self.assertLessEqual(result["word_count"], 10)
        self.assertTrue(result["text"].endswith("."))


if __name__ == "__main__":
    unittest.main()
