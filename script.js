
const ROWS = 6;

const board = document.getElementById("board");
const startButton = document.getElementById("start-button");
const autoButton = document.getElementById("auto-button");
const resetButton = document.getElementById("reset-button");
const benchmarkButton = document.getElementById("run-benchmark-button");
const statusText = document.getElementById("status");
const attemptCount = document.getElementById("attempt-count");

const benchStatus = document.getElementById("bench-status");

let running = false;
let benchmarkPolling = null;

function createBoard() {
    board.innerHTML = "";

    for (let row = 0; row < ROWS; row++) {
        for (let column = 0; column < 5; column++) {
            const tile = document.createElement("div");
            tile.className = "tile";
            board.appendChild(tile);
        }
    }

    attemptCount.textContent = `0 / ${ROWS}`;
}

function displayGuess(guess, feedback, row) {
    const tiles = board.children;

    for (let column = 0; column < 5; column++) {
        const tile = tiles[row * 5 + column];

        tile.textContent = guess[column];
        tile.classList.add("filled");

        if (feedback[column] === "G") {
            tile.classList.add("green");
        } else if (feedback[column] === "Y") {
            tile.classList.add("yellow");
        } else {
            tile.classList.add("grey");
        }
    }

    attemptCount.textContent = `${row + 1} / ${ROWS}`;
}

async function callApi(path, options) {
    const response = await fetch(path, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || `Request failed: ${response.status}`);
    }

    return data;
}

function sleep(milliseconds) {
    return new Promise(resolve => setTimeout(resolve, milliseconds));
}

function renderLiveStats(stats) {
    document.getElementById("games-played").textContent = stats.total_games;
    document.getElementById("wins").textContent = stats.wins;
    document.getElementById("losses").textContent = stats.losses;
    document.getElementById("win-rate").textContent = stats.win_rate + "%";
    document.getElementById("avg-guesses").textContent = stats.average_guesses;
    document.getElementById("avg-guesses-won").textContent =
        stats.average_guesses_when_won;
}

async function refreshLiveStats() {
    try {
        renderLiveStats(await callApi("/api/live-stats"));
    } catch (error) {
        statusText.textContent = "Could not refresh statistics: " + error.message;
    }
}

async function startGame() {
    if (running) {
        return;
    }

    running = true;
    startButton.disabled = true;
    autoButton.disabled = true;
    createBoard();

    statusText.textContent = "Registering bot and creating a new game...";

    let token;

    try {
        const gameInfo = await callApi("/api/game/new", { method: "POST" });
        token = gameInfo.token;

        statusText.textContent = "Bot is solving the Wordle...";
        await sleep(400);

        for (let row = 0; row < ROWS; row++) {
            const step = await callApi("/api/game/step", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ token })
            });

            if (step.error) {
                throw new Error(step.error);
            }

            displayGuess(step.guess, step.feedback, row);

            if (step.message) {
                statusText.textContent = step.message;
            }

            if (step.done) {
                statusText.textContent = step.won
                    ? `Bot solved the puzzle in ${step.guesses_used} guesses!`
                    : "Out of guesses. The bot did not solve this game.";

                break;
            }

            await sleep(650);
        }
    } catch (error) {
        statusText.textContent = "Game failed: " + error.message;
    }

    await refreshLiveStats();

    running = false;
    startButton.disabled = false;
    autoButton.disabled = false;
}

async function playFullGame() {
    if (running) {
        return;
    }

    running = true;
    startButton.disabled = true;
    autoButton.disabled = true;
    createBoard();

    statusText.textContent = "Registering bot and playing a full game...";

    try {
        const gameInfo = await callApi("/api/game/new", { method: "POST" });

        const result = await callApi("/api/game/auto", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ token: gameInfo.token })
        });

        if (result.error) {
            throw new Error(result.error);
        }

        result.steps
            .filter(step => step.guess)
            .forEach((step, row) => {
            displayGuess(step.guess, step.feedback, row);
        });

        statusText.textContent = result.won
            ? `Bot solved the puzzle in ${result.guesses_used} guesses!`
            : "Out of guesses. The bot did not solve this game.";
    } catch (error) {
        statusText.textContent = "Game failed: " + error.message;
    }

    await refreshLiveStats();

    running = false;
    startButton.disabled = false;
    autoButton.disabled = false;
}

function renderBenchmark(stats) {
    document.getElementById("bench-games").textContent = stats.total_games;
    document.getElementById("bench-wins").textContent = stats.wins;
    document.getElementById("bench-win-rate").textContent = stats.win_rate + "%";
    document.getElementById("bench-avg").textContent = stats.average_guesses;

    const distribution = document.getElementById("bench-distribution");
    distribution.innerHTML = "";

    const entries = Object.entries(stats.distribution || {});

    if (entries.length === 0) {
        distribution.innerHTML =
            '<div class="dist-row">No wins recorded</div>';
        return;
    }

    entries.forEach(([guesses, wins]) => {
        const row = document.createElement("div");
        row.className = "dist-row";
        row.textContent = `${guesses} guesses: ${wins} wins`;
        distribution.appendChild(row);
    });
}

async function pollBenchmark() {
    try {
        const snapshot = await callApi("/api/stats");

        if (snapshot.status === "running") {
            benchStatus.textContent =
                "Benchmark is running, this can take a minute or two...";
        } else if (snapshot.status === "done") {
            renderBenchmark(snapshot.stats);
            benchStatus.textContent =
                "Benchmark completed on " + snapshot.started;
            clearInterval(benchmarkPolling);
            benchmarkPolling = null;
            benchmarkButton.disabled = false;
        } else if (snapshot.status === "error") {
            benchStatus.textContent = "Benchmark failed: " + snapshot.error;
            clearInterval(benchmarkPolling);
            benchmarkPolling = null;
            benchmarkButton.disabled = false;
        }
    } catch (error) {
        benchStatus.textContent = "Benchmark check failed: " + error.message;
    }
}

async function loadExistingBenchmark() {
    try {
        const snapshot = await callApi("/api/stats");

        if (snapshot.status === "done" && snapshot.stats) {
            renderBenchmark(snapshot.stats);
            benchStatus.textContent =
                "Benchmark completed on " + snapshot.started;
        }
    } catch (error) {
        /* portal not reachable yet; the button can retry */
    }
}

async function runBenchmark() {
    try {
        const result = await callApi("/api/stats/run", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ games: 1000 })
        });

        benchStatus.textContent = result.started
            ? "Benchmark started for " + result.games + " games..."
            : "A benchmark is already running...";

        if (result.started && !benchmarkPolling) {
            benchmarkPolling = setInterval(pollBenchmark, 2000);
        }
    } catch (error) {
        benchStatus.textContent = "Could not start benchmark: " + error.message;
    }
}

function resetGame() {
    if (running) {
        return;
    }

    createBoard();
    statusText.textContent = "Ready to start the bot";
}

startButton.addEventListener("click", startGame);
autoButton.addEventListener("click", playFullGame);
resetButton.addEventListener("click", resetGame);
benchmarkButton.addEventListener("click", runBenchmark);

createBoard();
refreshLiveStats();
loadExistingBenchmark();
