
import requests
import api

from solver.wordle_solver import (
    load_words,
    get_feedback,
    filter_candidates,
    select_guess
)

MAX_GUESSES = 6


def simulate_game(bot_id, session, words):
    """
    Simulate one Wordle game using the solver.
    """

    candidates = words.copy()
    results = []

    for attempt in range(MAX_GUESSES):

        if not candidates:
            break

        guess = select_guess(candidates)

        response = api.submit_guess(bot_id, guess, session)

        feedback = api.parse_feedback(response)

        results.append({
            "guess": guess,
            "feedback": feedback
        })

        if feedback == "GGGGG":
            return {
                "won": True,
                "guesses_used": len(results),
                "results": results
            }

        candidates = filter_candidates(
            candidates,
            guess,
            feedback
        )

    return {
        "won": False,
        "guesses_used": len(results),
        "results": results
    }


def run_simulations(number_of_games=10):

    words = load_words()
    all_results = []

    for game_number in range(number_of_games):

        print(f"\nStarting game {game_number + 1}")

        bot_id, session = api.register_bot()

        api.create_game(bot_id, session)

        result = simulate_game(bot_id, session, words)

        all_results.append(result)

        print("Won:", result["won"])
        print("Guesses used:", result["guesses_used"])

    return all_results


if __name__ == "__main__":

    results = run_simulations(1)

    print("\nSimulation completed!")
    print("Total games:", len(results))
