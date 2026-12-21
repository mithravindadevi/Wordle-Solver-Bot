# Wordle Solver Bot

## Project Overview

The **Wordle Solver Bot** is a Python-based project that aims to automatically solve Wordle games by selecting appropriate guesses based on previous feedback.

The bot uses a predefined five-letter word list and a candidate-filtering algorithm to narrow down possible answers after each guess. It handles repeated letters correctly and selects subsequent guesses using letter-frequency scoring.

The project integrates a solver algorithm with a Wordle API to automate gameplay and evaluate the bot's performance.

## Objectives

- Develop an algorithm to solve five-letter Wordle puzzles.
- Load and process a predefined word list.
- Generate accurate feedback for each guess.
- Filter candidate words based on Wordle feedback.
- Select suitable guesses using letter-frequency scoring.
- Integrate the solver with the Wordle API.
- Evaluate the solver's performance through simulations.

## Project Structure

```text
batch2-ssc-project-5/
│
├── api/
│   ├── __init__.py
│   └── api_client.py
│
├── solver/
│   └── wordle_solver.py
│
├── testing/
│   ├── __init__.py
│   └── performance.py
│
├── words.txt
├── test_solver.py
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

*Note: The API, testing and main application files represent the planned team integration structure.*

## Technologies Used

- **Programming Language:** Python
- **Version Control:** Git
- **Repository Hosting:** GitLab
- **Development Environment:** Visual Studio Code
- **API Integration:** Python HTTP client
- **Testing:** Python testing utilities

## Solver Algorithm

The solver consists of the following main functions:

### 1. Load Words – `load_words()`

Loads the predefined five-letter word list from `words.txt`, removes invalid entries and eliminates duplicate words.

### 2. Generate Feedback – `get_feedback()`

Compares the guessed word with the actual answer and generates feedback:

| Symbol | Meaning |
|---|---|
| G | Correct letter in the correct position |
| Y | Correct letter in the wrong position |
| R | Letter not available in the remaining answer |

The function handles repeated letters using a two-pass approach.

### 3. Filter Candidates – `filter_candidates()`

Filters the list of possible answers by retaining only words that produce the same feedback as the submitted guess.

### 4. Select Guess – `select_guess()`

Uses letter-frequency and positional-frequency scoring to select a suitable candidate from the remaining possible words.

## Team Responsibilities

| Team Member | Responsibility |
|---|---|
| Member 1 | Wordle API integration |
| Member 2 | Wordle-solving algorithm |
| Member 3 | Testing, simulation and performance evaluation |

## Installation and Setup

### Prerequisites

- Python 3 installed
- Git installed
- Access to the project repository

### Clone the Repository

```bash
git clone <repository-url>
cd batch2-ssc-project-5
```

### Run the Solver Tests

```bash
python3 test_solver.py
```

The test script checks word loading, feedback generation, candidate filtering, guess selection and repeated-letter handling.

## Expected Functionality

The completed project is intended to:

1. Register the bot with the Wordle API.
2. Create a new Wordle game.
3. Retrieve or initialize the available candidate words.
4. Select a guess using the solver algorithm.
5. Submit the guess and receive feedback.
6. Filter the remaining candidates.
7. Repeat until the game is solved or the guess limit is reached.
8. Record and evaluate the results.

## Future Enhancements

- Improve guess selection using information-gain or entropy-based scoring.
- Optimize candidate filtering for faster execution.
- Evaluate performance over a large number of games.
- Generate detailed performance statistics and reports.
- Improve API error handling and integration.

## Conclusion

The Wordle Solver Bot combines word filtering, feedback processing and frequency-based guess selection to develop an automated Wordle-solving system. The project brings together algorithm development, API integration and performance testing to create a complete automated solution.