
from pathlib import Path
from collections import Counter


def load_words(filename=None):
    """Load the supplied five-letter word list."""

    if filename is None:
        filename = Path(__file__).resolve().parent.parent / "words.txt"

    with open(filename, "r") as file:
        words = [
            line.strip().lower()
            for line in file
            if len(line.strip()) == 5 and line.strip().isalpha()
        ]

    return list(dict.fromkeys(words))


def get_feedback(answer, guess):
    """
    Generate Wordle feedback:
    G = correct letter and position
    Y = correct letter, wrong position
    R = letter not available
    """

    answer = answer.lower()
    guess = guess.lower()

    feedback = ["R"] * 5
    remaining = list(answer)

    # First pass: identify correct positions.
    for i in range(5):
        if guess[i] == answer[i]:
            feedback[i] = "G"
            remaining[i] = None

    # Second pass: identify correct letters in wrong positions.
    for i in range(5):
        if feedback[i] == "R" and guess[i] in remaining:
            feedback[i] = "Y"
            remaining[remaining.index(guess[i])] = None

    return "".join(feedback)


def filter_candidates(candidates, guess, feedback):
    """Keep only words matching the received feedback."""

    feedback = feedback.upper()

    return [
        word for word in candidates
        if get_feedback(word, guess) == feedback
    ]


def select_guess(candidates):
    """Choose a candidate using letter-frequency scoring."""

    if not candidates:
        raise ValueError("No possible words remain.")

    if len(candidates) == 1:
        return candidates[0]

    letter_frequency = Counter()
    position_frequency = [Counter() for _ in range(5)]

    for word in candidates:
        for letter in set(word):
            letter_frequency[letter] += 1

        for i, letter in enumerate(word):
            position_frequency[i][letter] += 1

    def score(word):
        unique_score = sum(
            letter_frequency[letter] for letter in set(word)
        )

        position_score = sum(
            position_frequency[i][letter]
            for i, letter in enumerate(word)
        )

        return unique_score + position_score

    return max(candidates, key=score)
