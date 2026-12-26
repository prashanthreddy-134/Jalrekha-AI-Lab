import unittest
from tinygen.word_limits import limit_words


class TestFinalWordLimit(unittest.TestCase):
    def test_does_not_exceed_limit(self):
        text = "Attention passengers " + " ".join(f"word{i}" for i in range(100))
        result = limit_words(text, 70)
        self.assertEqual(len(result.split()), 70)

    def test_keeps_short_output_unchanged(self):
        text = "Attention passengers please board."
        self.assertEqual(limit_words(text, 70), text)

    def test_zero_limit_returns_empty(self):
        self.assertEqual(limit_words("one two", 0), "")


if __name__ == "__main__":
    unittest.main()
