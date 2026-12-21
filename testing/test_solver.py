
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from solver.wordle_solver import (
    load_words,
    get_feedback,
    filter_candidates,
    select_guess,
)


class TestWordleSolver(unittest.TestCase):

    def test_get_feedback_correct_answer(self):
        feedback = get_feedback("apple", "apple")

        self.assertEqual(feedback, "GGGGG")

    def test_get_feedback_length(self):
        feedback = get_feedback("apple", "crane")

        self.assertEqual(len(feedback), 5)

    def test_get_feedback_valid_symbols(self):
        feedback = get_feedback("apple", "crane")

        for symbol in feedback:
            self.assertIn(symbol, "RYG")

    def test_get_feedback_repeated_letters(self):
        feedback = get_feedback("eerie", "eeeee")

        self.assertEqual(feedback, "GGRRG")

    def test_filter_candidates(self):
        answer = "apple"
        guess = "apple"

        feedback = get_feedback(answer, guess)

        candidates = ["apple", "angle", "amble", "apply"]

        filtered = filter_candidates(
            candidates,
            guess,
            feedback
        )

        self.assertIn("apple", filtered)
        self.assertEqual(filtered, ["apple"])

    def test_select_guess(self):
        words = ["apple", "angle", "amble", "apply"]

        best_guess = select_guess(words)

        self.assertIn(best_guess, words)

    def test_load_words(self):
        words = load_words()

        self.assertIsInstance(words, list)
        self.assertGreater(len(words), 0)

        for word in words[:10]:
            self.assertEqual(len(word), 5)


if __name__ == "__main__":
    unittest.main()
