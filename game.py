
import requests
import api

MAX_GUESSES = 5

FIXED_GUESSES = [
    "TRACE",
    "CRANE",
    "SLATE",
    "AUDIO",
    "POINT"
]


def is_game_won(feedback: str) -> bool:
    """Check whether the feedback indicates a correct answer."""
    return feedback == "GGGGG"


def play_game(
    bot_id: str,
    session: requests.Session,
    guesses: list[str]
) -> dict:
    """Execute a game using supplied guesses until win or guess limit."""
    results = []

    for guess in guesses[:MAX_GUESSES]:
        try:
            response_data = api.submit_guess(
                bot_id,
                guess,
                session
            )
            feedback = api.parse_feedback(response_data)

        except requests.RequestException as error:
            return {
                "won": False,
                "guesses_used": len(results),
                "results": results,
                "error": str(error)
            }

        except ValueError as error:
            return {
                "won": False,
                "guesses_used": len(results),
                "results": results,
                "error": str(error)
            }

        results.append({
            "guess": guess.upper(),
            "feedback": feedback
        })

        if is_game_won(feedback):
            break

    won = bool(results) and is_game_won(results[-1]["feedback"])

    return {
        "won": won,
        "guesses_used": len(results),
        "results": results
    }


def run_game() -> dict:
    """Register the bot, create a game, and execute fixed guesses."""
    bot_id, session = api.register_bot()
    api.create_game(bot_id, session)

    return play_game(
        bot_id,
        session,
        FIXED_GUESSES
    )


def test_game() -> bool:
    """Test the game win condition with self-contained data."""
    return (
        is_game_won("GGGGG") == True
        and is_game_won("RYGRR") == False
    )
