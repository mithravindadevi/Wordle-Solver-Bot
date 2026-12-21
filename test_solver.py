
from solver.wordle_solver import (
    load_words,
    get_feedback,
    filter_candidates,
    select_guess
)

# Test 1: Load words
words = load_words()
print("Total words loaded:", len(words))

# Test 2: Generate feedback
answer = "apple"
guess = "alley"

feedback = get_feedback(answer, guess)
print("Feedback:", feedback)

# Test 3: Filter candidates
candidates = ["apple", "angle", "amble", "apply"]

filtered = filter_candidates(candidates, guess, feedback)
print("Filtered candidates:", filtered)

# Test 4: Select a guess
best_guess = select_guess(words[:100])
print("Selected guess:", best_guess)

print("\nAll tests executed successfully!")
print("\nRepeated letter test:")

answer = "eerie"
guess = "eeeee"

print("Answer:", answer)
print("Guess:", guess)
print("Feedback:", get_feedback(answer, guess))