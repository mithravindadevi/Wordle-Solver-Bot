
const board = document.getElementById("board");
const startButton = document.getElementById("start-button");
const resetButton = document.getElementById("reset-button");
const statusText = document.getElementById("status");
const attemptCount = document.getElementById("attempt-count");

const gamesPlayed = document.getElementById("games-played");
const wins = document.getElementById("wins");
const losses = document.getElementById("losses");
const winRate = document.getElementById("win-rate");

const sampleResults = [
    { guess: "TRACE", feedback: "RRYYR" },
    { guess: "CRANE", feedback: "GRYRR" },
    { guess: "SLATE", feedback: "RRYRR" },
    { guess: "AUDIO", feedback: "YRRYR" },
    { guess: "POINT", feedback: "YRYRR" }
];

let totalGames = 0;
let totalWins = 0;
let totalLosses = 0;
let running = false;

function createBoard() {
    board.innerHTML = "";

    for (let row = 0; row < 5; row++) {
        for (let column = 0; column < 5; column++) {
            const tile = document.createElement("div");
            tile.className = "tile";
            board.appendChild(tile);
        }
    }

    attemptCount.textContent = "0 / 5";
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

    attemptCount.textContent = `${row + 1} / 5`;
}

function updateStatistics(won) {
    totalGames++;

    if (won) {
        totalWins++;
    } else {
        totalLosses++;
    }

    gamesPlayed.textContent = totalGames;
    wins.textContent = totalWins;
    losses.textContent = totalLosses;

    winRate.textContent =
        ((totalWins / totalGames) * 100).toFixed(1) + "%";
}

async function startGame() {
    if (running) {
        return;
    }

    running = true;
    startButton.disabled = true;
    createBoard();

    statusText.textContent = "Bot is solving the Wordle...";

    let won = false;

    for (let row = 0; row < sampleResults.length; row++) {
        const result = sampleResults[row];

        displayGuess(result.guess, result.feedback, row);

        await new Promise(resolve => setTimeout(resolve, 650));

        if (result.feedback === "GGGGG") {
            won = true;
            break;
        }
    }

    statusText.textContent = won
        ? "Bot solved the puzzle successfully!"
        : "Puzzle complete. Bot did not solve this sample game.";

    updateStatistics(won);

    running = false;
    startButton.disabled = false;
}

function resetGame() {
    if (running) {
        return;
    }

    createBoard();
    statusText.textContent = "Ready to start the bot";
}

startButton.addEventListener("click", startGame);
resetButton.addEventListener("click", resetGame);

createBoard();
