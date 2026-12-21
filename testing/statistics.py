
def calculate_statistics(results):
    """
    Calculate Wordle bot performance statistics.

    ``results`` is a list of dicts with the keys ``won`` (bool) and
    ``guesses_used`` (int).
    """

    total_games = len(results)

    if total_games == 0:
        return {
            "total_games": 0,
            "wins": 0,
            "losses": 0,
            "win_rate": 0,
            "average_guesses": 0,
            "average_guesses_when_won": 0,
            "distribution": {}
        }

    wins = sum(1 for result in results if result["won"])
    losses = total_games - wins

    total_guesses = sum(
        result["guesses_used"] for result in results
    )

    won_results = [result for result in results if result["won"]]

    total_won_guesses = sum(
        result["guesses_used"] for result in won_results
    )

    distribution = {}

    for result in won_results:
        count = result["guesses_used"]
        distribution[count] = distribution.get(count, 0) + 1

    distribution = {
        str(count): distribution[count]
        for count in sorted(distribution)
    }

    win_rate = (wins / total_games) * 100

    average_guesses = total_guesses / total_games

    average_guesses_when_won = (
        total_won_guesses / len(won_results) if won_results else 0
    )

    return {
        "total_games": total_games,
        "wins": wins,
        "losses": losses,
        "win_rate": round(win_rate, 2),
        "average_guesses": round(average_guesses, 2),
        "average_guesses_when_won": round(average_guesses_when_won, 2),
        "distribution": distribution
    }


def display_statistics(results):

    stats = calculate_statistics(results)

    print("\n========== WORDLE BOT STATISTICS ==========")

    print("Total Games       :", stats["total_games"])
    print("Games Won         :", stats["wins"])
    print("Games Lost        :", stats["losses"])
    print("Win Rate          :", str(stats["win_rate"]) + "%")
    print("Average Guesses   :", stats["average_guesses"])
    print("Avg Guesses (Won) :", stats["average_guesses_when_won"])
    print("Win Distribution  :", stats["distribution"])

    print("===========================================")
