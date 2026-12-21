# Wordle Solver Bot

An automated bot that solves Wordle games provided by the Wordle API at
`https://wordle-api.we4shakthi.in`. The bot registers itself, creates a game,
submits guesses, interprets the R/Y/G feedback and narrows down the candidate
words until it finds the answer. A Flask-free web portal (Python standard
library only) exposes the bot as a dashboard with live games and performance
statistics.

This is not a client for humans to play Wordle. Every guess is chosen by the
solver algorithm; the web page only visualizes what the bot did.

## Project Structure

```text
batch2-ssc-project-5/
│
├── app.py                    # Web portal server (port 8000 by default)
├── api.py                    # Wordle API client (register/create/guess)
├── game.py                   # Solver-driven game engine
├── requirements.txt          # Python dependencies (requests)
├── words.txt                 # Official five-letter answer list (12,974 words)
│
├── solver/
│   ├── __init__.py
│   └── wordle_solver.py      # Feedback, filtering and guess selection
│
├── testing/
│   ├── __init__.py
│   ├── simulation.py         # Offline benchmark + live simulation runner
│   ├── statistics.py         # Win rate, average guesses, distributions
│   ├── test_api.py           # Unit tests for the API client
│   └── test_solver.py        # Unit tests for the solver
│
├── index.html                # Dashboard page served by the portal
├── script.js                 # Dashboard logic (calls the portal API)
├── style.css                 # Dashboard styling
└── stats.json                # Cached benchmark results (generated)
```

## Technologies

- Python 3 (standard library HTTP server, `requests` for the Wordle API)
- Vanilla HTML/CSS/JavaScript dashboard
- Git and GitLab for version control

## Setup

```bash
git clone <repository-url>
cd batch2-ssc-project-5

python3 -m pip install -r requirements.txt
```

`requests` is the only dependency. The portal itself uses the standard library,
so no web framework install is needed.

## Running the Web Portal

```bash
python3 app.py            # serves on http://localhost:8000
python3 app.py --port 8080
```

Open `http://localhost:8000` in a browser. The dashboard offers:

- **Start Solver**: registers the bot, creates a real API game and plays it one
  guess at a time so you can watch the solver think.
- **Play Full Game**: plays a complete game immediately and shows all rows.
- **Live Portal Statistics**: wins, losses, win rate and average guesses for
  the games played through the portal.
- **Run 1,000-Game Benchmark**: runs the offline benchmark described below and  displays the results, which are cached in `stats.json`.

### Portal HTTP API

| Method | Path                 | Purpose                                        |
|--------|----------------------|------------------------------------------------|
| GET    | `/`                  | Dashboard page                                 |
| GET    | `/api/health`        | Service check with word count and guess limit  |
| POST   | `/api/game/new`      | Register bot and create a live game             |
| POST   | `/api/game/step`     | Submit one solver guess for a token             |
| POST   | `/api/game/auto`     | Play a whole live game and return every step    |
| GET    | `/api/live-stats`    | Statistics for portal-played live games         |
| POST   | `/api/stats/run`     | Start the offline benchmark in the background   |
| GET    | `/api/stats`         | Benchmark status and cached results             |

## Running Simulations from the Command Line

```bash
python3 -m testing.simulation --mode offline --games 1000
python3 -m testing.simulation --mode live --games 10
```

The offline benchmark picks answers from `words.txt`, generates feedback
locally with the same lenient scoring the API applies, and reports the
statistics. The live mode registers the bot once and replays real games
against the API with `overwrite: true`.

## Running the Tests

```bash
python3 -m testing.test_solver
python3 -m testing.test_api
```

Both suites also work when executed directly (`python3 testing/test_solver.py`)
thanks to the repository-root path bootstrap.

## Solver Algorithm

1. **`load_words()`** reads the official word list, keeps valid five-letter
   words and removes duplicates.
2. **`get_feedback()`** computes strict R/Y/G feedback with a two-pass
   approach; `get_feedback_lenient()` reproduces the API's own scoring, where
   every occurrence of a letter present anywhere in the answer is marked Y or
   G, even beyond the answer's letter count (guess `NATTY` against an answer
   with one T returns `YGYGR`). The offline benchmark simulates with the
   lenient variant so its numbers match live play.
3. **`filter_candidates()`** keeps the words consistent with the feedback the
   API returned, using duplicate-safe constraints — fixed greens, absent
   greys, required yellows — that never discard the real answer under either
   scoring style.
4. **`choose_guess()`** drives the strategy in win-rate-first order:
   - when the remaining candidates fit within the guesses left, it guesses a
     candidate, so enumeration finishes the game;
   - when only one or two guesses remain, it commits to a candidate instead of
     probing, because probes cannot win outright;
   - otherwise it picks the word (candidate or full-list probe) whose feedback
     is expected to split the candidate set most evenly. Probe words are
     ranked by discriminating power — letters that appear in only some
     candidates — which cracks families that share four greens and differ in
     a single slot.

The game limit reported by the API is six guesses, which the engine respects.

## Performance

Offline benchmark: 1,000 games with a fixed seed, six guesses per game,
feedback simulated with the API's lenient duplicate scoring.

- Wins: 997 / 1000 (99.7% win rate)
- Average guesses per game: 4.17 (4.17 among wins)
- Wins by guess count: 2 guesses: 12, 3: 165, 4: 518, 5: 248, 6: 54

Live play against the API in a 20-game sample: 20 wins (100%), average 4.15
guesses per game, including wins on the sixth guess. The residual offline
losses are answers that stay ambiguous between two candidates on the final
guess.

The benchmark is reproducible through the portal button or
`python3 -m testing.simulation --games 1000`.

## Team Responsibilities

| Team Member | Responsibility |
|---|---|
| Member 1 | Wordle API client and live game integration |
| Member 2 | Solver algorithm (feedback, filtering, guess selection) |
| Member 3 | Testing, simulation, statistics and web portal |
