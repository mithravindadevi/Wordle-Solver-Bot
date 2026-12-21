
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from solver.wordle_solver import (
    load_words,
    get_feedback,
    get_feedback_lenient,
    filter_candidates,
    filter_candidates_lenient,
    select_guess,
    choose_guess,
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

    def test_filter_candidates_lenient_fallback(self):
        # "GGYYG" cannot be produced by strict duplicate scoring for any
        # word, so filtering must fall back to lenient constraints and
        # still keep the real answer.
        candidates = ["eerie", "erect", "elite"]

        filtered = filter_candidates(candidates, "eeeee", "GGYYG")

        self.assertEqual(filtered, ["eerie"])

    def test_filter_candidates_lenient_constraints(self):
        # API-style lenient feedback for the guess "natty": the repeated
        # T is marked Y even though the answer holds it elsewhere.
        candidates = ["natty", "tanta", "tacos", "ninth"]

        filtered = filter_candidates_lenient(
            candidates,
            "natty",
            "YGYGR"
        )

        self.assertEqual(filtered, ["tanta"])

    def test_get_feedback_lenient_duplicates(self):
        # The API marks every occurrence of a present letter as Y/G.
        feedback = get_feedback_lenient("natty", "natty")

        self.assertEqual(feedback, "GGGGG")

        feedback = get_feedback_lenient("vigas", "agmas")

        self.assertEqual(feedback, "YYRGG")

    def test_choose_guess_enumeration(self):
        # With at least as many guesses left as candidates, the guess must
        # come from the candidates so the game can be won by enumeration.
        candidates = ["apple", "angle", "amble"]

        guess = choose_guess(candidates, guesses_left=3)

        self.assertIn(guess, candidates)

    def test_choose_guess_single_candidate(self):
        guess = choose_guess(["apple"], guesses_left=6)

        self.assertEqual(guess, "apple")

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
