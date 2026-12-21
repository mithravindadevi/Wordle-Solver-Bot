
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import game
from solver.wordle_solver import (
    get_feedback_lenient,
    filter_candidates,
    choose_guess,
)
from testing.statistics import display_statistics

MAX_GUESSES = game.MAX_GUESSES


def simulate_offline(number_of_games=1000, seed=42):
    """
    Simulate games locally against random answers from the word list.

    Uses the same solver functions as the live bot, with feedback generated
    locally instead of calling the API, so large benchmarks stay fast.
    """

    words = game.get_words()
    rng = random.Random(seed)

    if number_of_games >= len(words):
        answers = words[:]
        rng.shuffle(answers)
        answers = answers[:number_of_games]
    else:
        answers = rng.sample(words, number_of_games)

    results = []

    for answer in answers:
        candidates = words
        guesses_used = 0
        won = False

        for _ in range(MAX_GUESSES):
            guesses_left = MAX_GUESSES - guesses_used

            guess = choose_guess(candidates, guesses_left)
            guesses_used += 1

            feedback = get_feedback_lenient(answer, guess)

            if feedback == "GGGGG":
                won = True
                break

            candidates = [
                word for word in filter_candidates(
                    candidates,
                    guess,
                    feedback
                )
                if word != guess.lower()
            ]

            if not candidates:
                break

        results.append({
            "won": won,
            "guesses_used": guesses_used
        })

    return results


def run_live_simulation(number_of_games=10):
    """Play real games against the Wordle API and collect results."""

    results = []

    for game_number in range(number_of_games):
        print(f"\nStarting live game {game_number + 1}")

        state = game.new_game_state()
        result = game.play_live_game(state)

        results.append(result)

        print("Won:", result["won"])
        print("Guesses used:", result["guesses_used"])

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Run Wordle bot simulations."
    )

    parser.add_argument(
        "--mode",
        choices=["offline", "live"],
        default="offline",
        help="Simulate locally or against the real API."
    )

    parser.add_argument(
        "--games",
        type=int,
        default=1000,
        help="Number of games to simulate."
    )

    args = parser.parse_args()

    if args.mode == "live":
        results = run_live_simulation(args.games)
    else:
        print(f"Simulating {args.games} offline games...")
        results = simulate_offline(args.games)

    display_statistics(results)


if __name__ == "__main__":
    main()
