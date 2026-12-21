"""Solver-driven game engine shared by the web portal and simulations."""

import requests

import api
from solver.wordle_solver import (
    load_words,
    get_feedback_lenient,
    filter_candidates,
    choose_guess,
)

MAX_GUESSES = 6

_WORDS = None


def is_game_won(feedback: str) -> bool:
    """Check whether the feedback indicates a correct answer."""
    return feedback == "GGGGG"


def get_words() -> list[str]:
    """Load the official word list once and reuse it."""
    global _WORDS

    if _WORDS is None:
        _WORDS = load_words()

    return _WORDS


def start_live_game():
    """Register the bot and create a fresh game on the Wordle API."""
    bot_id, session = api.register_bot()
    api.create_game(bot_id, session)

    return bot_id, session


def new_game_state() -> dict:
    """Create the state object for one solver-driven live game."""
    bot_id, session = start_live_game()

    return {
        "bot_id": bot_id,
        "session": session,
        "candidates": get_words(),
        "results": [],
        "finished": False,
        "won": False,
        "guesses_used": 0,
        "error": None,
    }


def apply_step(state: dict) -> dict:
    """
    Run one solver iteration on a game state.

    Picks the best guess from the remaining candidates, submits it to the
    Wordle API, records the feedback and filters the candidates.
    """
    if state["finished"]:
        return {
            "guess": None,
            "feedback": None,
            "done": True,
            "won": state["won"],
            "guesses_used": state["guesses_used"],
        }

    try:
        guesses_left = MAX_GUESSES - state["guesses_used"]

        guess = choose_guess(state["candidates"], guesses_left)

        response_data = api.submit_guess(
            state["bot_id"],
            guess,
            state["session"]
        )

        feedback = api.parse_feedback(response_data)

    except requests.HTTPError as error:
        state["finished"] = True
        state["won"] = False

        if "exceeded" in str(error).lower():
            return {
                "guess": None,
                "feedback": None,
                "done": True,
                "won": False,
                "guesses_used": state["guesses_used"],
                "message": "Out of guesses. The bot did not solve this game."
            }

        state["error"] = str(error)

        return {
            "guess": None,
            "feedback": None,
            "done": True,
            "won": False,
            "guesses_used": state["guesses_used"],
            "error": str(error)
        }

    except (requests.RequestException, ValueError) as error:
        state["finished"] = True
        state["error"] = str(error)

        return {
            "guess": None,
            "feedback": None,
            "done": True,
            "won": False,
            "guesses_used": state["guesses_used"],
            "error": str(error),
        }

    state["results"].append({
        "guess": guess.upper(),
        "feedback": feedback
    })
    state["guesses_used"] += 1

    if is_game_won(feedback) or state["guesses_used"] >= MAX_GUESSES:
        state["finished"] = True
        state["won"] = is_game_won(feedback)
    else:
        previous_candidates = state["candidates"]

        state["candidates"] = [
            word for word in filter_candidates(
                previous_candidates,
                guess,
                feedback
            )
            if word != guess.lower()
        ]

        if not state["candidates"]:
            # Never abandon the game early: retry with the words that
            # survived the previous round, minus the guess just made.
            state["candidates"] = [
                word for word in previous_candidates
                if word != guess.lower()
            ]

    return {
        "guess": guess.upper(),
        "feedback": feedback,
        "done": state["finished"],
        "won": state["won"],
        "guesses_used": state["guesses_used"],
        "message": response_data.get("message"),
    }


def play_live_game(state: dict) -> dict:
    """Run a live game to completion and return its result summary."""
    while not state["finished"]:
        apply_step(state)

    return {
        "won": state["won"],
        "guesses_used": state["guesses_used"],
        "results": state["results"],
        "error": state["error"],
    }
