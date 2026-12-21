"""Web portal for the Wordle solver bot.

Serves the dashboard and exposes JSON endpoints that drive the solver:
live games are played against the real Wordle API, and the benchmark
endpoint runs offline simulations with the same solver code.
Built on the Python standard library, so only ``requests`` is required.
"""

import argparse
import json
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import game
from testing.simulation import simulate_offline
from testing.statistics import calculate_statistics

HOST = "0.0.0.0"
DEFAULT_PORT = 8000

ROOT = Path(__file__).resolve().parent

STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/script.js": ("script.js", "application/javascript; charset=utf-8"),
}

STATS_FILE = ROOT / "stats.json"

games = {}
games_lock = threading.Lock()

live_results = []
live_lock = threading.Lock()

benchmark = {
    "status": "idle",
    "games": None,
    "started": None,
    "stats": None,
    "error": None,
}
benchmark_lock = threading.Lock()


def load_cached_benchmark():
    """Restore a previously completed benchmark from stats.json."""
    if not STATS_FILE.exists():
        return

    try:
        cached = json.loads(STATS_FILE.read_text())
    except (ValueError, OSError):
        return

    benchmark.update(
        status="done",
        games=cached.get("games"),
        started=cached.get("started"),
        stats=cached.get("stats"),
    )


def record_live_result(state):
    """Store the outcome of a finished live game for the live statistics."""
    with live_lock:
        live_results.append({
            "won": state["won"],
            "guesses_used": state["guesses_used"]
        })


def run_benchmark(number_of_games):
    """Start the offline benchmark in a background thread."""

    with benchmark_lock:
        if benchmark["status"] == "running":
            return False

        benchmark.update(
            status="running",
            games=number_of_games,
            started=time.strftime("%Y-%m-%d %H:%M:%S"),
            stats=None,
            error=None
        )

    def worker():
        try:
            results = simulate_offline(number_of_games)
            stats = calculate_statistics(results)

            with benchmark_lock:
                benchmark["stats"] = stats
                benchmark["status"] = "done"

            STATS_FILE.write_text(json.dumps({
                "games": number_of_games,
                "started": benchmark["started"],
                "stats": stats
            }, indent=2))

        except Exception as error:  # keep the portal alive on failure
            with benchmark_lock:
                benchmark["status"] = "error"
                benchmark["error"] = str(error)

    threading.Thread(target=worker, daemon=True).start()

    return True


def benchmark_snapshot():
    with benchmark_lock:
        snapshot = dict(benchmark)

    if snapshot.get("stats") is not None:
        snapshot["stats"] = dict(snapshot["stats"])

    return snapshot


def live_statistics():
    with live_lock:
        results = list(live_results)

    return calculate_statistics(results)


class PortalHandler(BaseHTTPRequestHandler):
    server_version = "WordleSolverPortal/1.0"

    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_static(self, filename, content_type):
        path = ROOT / filename

        if not path.is_file():
            self._send_json({"error": "Not found"}, status=404)
            return

        body = path.read_bytes()

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0) or 0)

        if length == 0:
            return {}

        raw = self.rfile.read(length)

        try:
            return json.loads(raw.decode("utf-8"))
        except ValueError:
            return {}

    def do_GET(self):
        path = self.path.split("?")[0]

        if path in STATIC_FILES:
            filename, content_type = STATIC_FILES[path]
            self._send_static(filename, content_type)

        elif path == "/api/health":
            self._send_json({
                "ok": True,
                "words": len(game.get_words()),
                "max_guesses": game.MAX_GUESSES
            })

        elif path == "/api/live-stats":
            self._send_json(live_statistics())

        elif path == "/api/stats":
            self._send_json(benchmark_snapshot())

        else:
            self._send_json({"error": "Not found"}, status=404)

    def do_POST(self):
        path = self.path.split("?")[0]
        body = self._read_body()

        if path == "/api/game/new":
            self._handle_new_game()

        elif path == "/api/game/step":
            self._handle_step(body)

        elif path == "/api/game/auto":
            self._handle_auto(body)

        elif path == "/api/stats/run":
            self._handle_benchmark(body)

        else:
            self._send_json({"error": "Not found"}, status=404)

    def _handle_new_game(self):
        try:
            state = game.new_game_state()
        except Exception as error:
            self._send_json({"error": str(error)}, status=502)
            return

        token = uuid.uuid4().hex

        with games_lock:
            games[token] = state

        self._send_json({
            "token": token,
            "max_guesses": game.MAX_GUESSES,
            "total_words": len(game.get_words())
        })

    def _get_state(self, body):
        token = body.get("token")

        if not token:
            return None, ({"error": "Missing game token."}, 400)

        with games_lock:
            state = games.get(token)

        if state is None:
            return None, ({"error": "Unknown game token."}, 404)

        return state, None

    def _record_once(self, state):
        """Record a finished game exactly once, even on repeated calls."""
        if state["finished"] and not state.get("recorded"):
            state["recorded"] = True
            record_live_result(state)

    def _handle_step(self, body):
        state, error = self._get_state(body)

        if error:
            self._send_json(*error)
            return

        step = game.apply_step(state)

        if not step.get("error"):
            self._record_once(state)

        self._send_json(step)

    def _handle_auto(self, body):
        state, error = self._get_state(body)

        if error:
            self._send_json(*error)
            return

        steps = []

        while not state["finished"]:
            step = game.apply_step(state)
            steps.append(step)

            if step.get("guess") is None:
                break

        if not state["error"]:
            self._record_once(state)

        self._send_json({
            "won": state["won"],
            "guesses_used": state["guesses_used"],
            "steps": steps,
            "error": state["error"]
        })

    def _handle_benchmark(self, body):
        try:
            number_of_games = int(body.get("games", 1000))
        except (TypeError, ValueError):
            self._send_json({"error": "Invalid games value."}, status=400)
            return

        number_of_games = max(1, min(number_of_games, len(game.get_words())))

        started = run_benchmark(number_of_games)

        self._send_json({
            "started": started,
            "games": number_of_games,
            "status": benchmark_snapshot()["status"]
        })

    def log_message(self, format, *args):
        print(f"[portal] {self.address_string()} {format % args}")


def main():
    parser = argparse.ArgumentParser(
        description="Run the Wordle solver bot web portal."
    )

    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"Port to serve the portal on (default {DEFAULT_PORT})."
    )

    args = parser.parse_args()

    load_cached_benchmark()

    server = ThreadingHTTPServer((HOST, args.port), PortalHandler)

    print(f"Wordle solver portal running on http://localhost:{args.port}")
    print("Open the URL in a browser, then use 'Start Solver'.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()


if __name__ == "__main__":
    main()
