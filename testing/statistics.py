
def calculate_statistics(results):
    """
    Calculate Wordle bot performance statistics.
    """

    total_games = len(results)

    if total_games == 0:
        return {
            "total_games": 0,
            "wins": 0,
            "losses": 0,
            "win_rate": 0,
            "average_guesses": 0
        }

    wins = sum(1 for result in results if result["won"])

    losses = total_games - wins

    total_guesses = sum(
        result["guesses_used"] for result in results
    )

    win_rate = (wins / total_games) * 100

    average_guesses = total_guesses / total_games

    return {
        "total_games": total_games,
        "wins": wins,
        "losses": losses,
        "win_rate": round(win_rate, 2),
        "average_guesses": round(average_guesses, 2)
    }


def display_statistics(results):

    stats = calculate_statistics(results)

    print("\n========== WORDLE BOT STATISTICS ==========")

    print("Total Games       :", stats["total_games"])
    print("Games Won         :", stats["wins"])
    print("Games Lost        :", stats["losses"])
    print("Win Rate          :", str(stats["win_rate"]) + "%")
    print("Average Guesses   :", stats["average_guesses"])

    print("===========================================")


if __name__ == "__main__":

    sample_results = [
        {"won": True, "guesses_used": 4},
        {"won": True, "guesses_used": 3},
        {"won": False, "guesses_used": 6},
        {"won": True, "guesses_used": 5},
        {"won": False, "guesses_used": 6}
    ]

    display_statistics(sample_results)
