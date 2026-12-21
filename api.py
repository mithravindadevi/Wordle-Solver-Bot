
import requests

API_URL = "https://wordle-api.we4shakthi.in/game"
BOT_NAME = "WordleSolverBot"


def register_bot() -> tuple[str, requests.Session]:
    """Register the bot and return its ID and API session."""
    session = requests.Session()

    response = session.post(
        f"{API_URL}/register",
        json={"mode": "wordle", "name": BOT_NAME},
        timeout=10
    )

    response.raise_for_status()
    bot_id = str(response.json()["id"])

    return bot_id, session


def create_game(bot_id: str, session: requests.Session) -> dict:
    """Create a new Wordle game for the registered bot."""
    response = session.post(
        f"{API_URL}/create",
        json={"id": bot_id, "overwrite": True},
        timeout=10
    )

    response.raise_for_status()
    return response.json()


def submit_guess(
    bot_id: str,
    guess: str,
    session: requests.Session
) -> dict:
    """Submit a guess and return the API response."""
    guess = guess.upper()

    if len(guess) != 5 or not guess.isalpha():
        raise ValueError("Guess must contain exactly five letters.")

    response = session.post(
        f"{API_URL}/guess",
        json={"id": bot_id, "guess": guess},
        timeout=10
    )

    if not response.ok:
        raise requests.HTTPError(
            f"{response.status_code}: {response.text}",
            response=response
        )

    return response.json()


def parse_feedback(response_data: dict) -> str:
    """Extract and validate the feedback pattern."""
    feedback = response_data.get("feedback", "")

    if len(feedback) != 5 or any(
        character not in "RYG" for character in feedback
    ):
        raise ValueError("Invalid feedback received from API.")

    return feedback


def test_api() -> bool:
    """Test feedback parsing, guess validation, and live API execution."""
    sample_response = {
        "feedback": "RYGRR",
        "message": "5 guesses left"
    }

    if parse_feedback(sample_response) != "RYGRR":
        return False

    try:
        submit_guess("test", "ABC", requests.Session())
        return False
    except ValueError as error:
        if str(error) != "Guess must contain exactly five letters.":
            return False

    bot_id, session = register_bot()
    create_game(bot_id, session)

    response_data = submit_guess(bot_id, "TRACE", session)
    feedback = parse_feedback(response_data)

    return len(feedback) == 5 and all(
        character in "RYG" for character in feedback
    )
