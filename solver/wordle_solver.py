
import random
from collections import Counter
from pathlib import Path


def load_words(filename=None):
    """Load the supplied five-letter word list."""

    if filename is None:
        filename = Path(__file__).resolve().parent.parent / "words.txt"

    with open(filename, "r") as file:
        words = [
            line.strip().lower()
            for line in file
            if len(line.strip()) == 5 and line.strip().isalpha()
        ]

    return list(dict.fromkeys(words))


def get_feedback(answer, guess):
    """
    Generate strict Wordle feedback:
    G = correct letter and position
    Y = correct letter, wrong position (letter count respected)
    R = letter not available
    """

    answer = answer.lower()
    guess = guess.lower()

    feedback = ["R"] * 5
    remaining = list(answer)

    # First pass: identify correct positions.
    for i in range(5):
        if guess[i] == answer[i]:
            feedback[i] = "G"
            remaining[i] = None

    # Second pass: identify correct letters in wrong positions.
    for i in range(5):
        if feedback[i] == "R" and guess[i] in remaining:
            feedback[i] = "Y"
            remaining[remaining.index(guess[i])] = None

    return "".join(feedback)


def get_feedback_lenient(answer, guess):
    """
    Generate feedback the way the Wordle API does.

    The API scores repeated letters leniently: a letter that exists
    anywhere in the answer is marked Y at every non-matching position and G
    at matching positions, even beyond the answer's letter count.
    """

    answer = answer.lower()
    guess = guess.lower()

    present = set(answer)
    feedback = []

    for position, letter in enumerate(guess):
        if letter == answer[position]:
            feedback.append("G")
        elif letter in present:
            feedback.append("Y")
        else:
            feedback.append("R")

    return "".join(feedback)


def filter_candidates(candidates, guess, feedback):
    """Keep only words consistent with the received API feedback."""

    # Duplicate-safe constraints, correct under both strict and lenient
    # API scoring: greens fix positions, greys exclude letters that never
    # appear as G/Y in the guess, yellows require presence but not at that
    # position.
    return filter_candidates_lenient(candidates, guess, feedback)


def filter_candidates_lenient(candidates, guess, feedback):
    """Filter using position/presence constraints only (duplicate-safe)."""

    guess = guess.lower()
    feedback = feedback.upper()

    greens = {
        position: guess[position]
        for position in range(5)
        if feedback[position] == "G"
    }

    present = set(
        guess[position]
        for position in range(5)
        if feedback[position] in ("Y", "G")
    )

    yellows = [
        (position, guess[position])
        for position in range(5)
        if feedback[position] == "Y"
    ]

    absent = set(
        guess[position]
        for position in range(5)
        if feedback[position] == "R"
        and guess[position] not in present
    )

    matches = []

    for word in candidates:
        letters = word.lower()

        if any(
            letters[position] != letter
            for position, letter in greens.items()
        ):
            continue

        if any(letter in letters for letter in absent):
            continue

        if not all(letter in letters for letter in present):
            continue

        if any(
            letters[position] == letter
            for position, letter in yellows
        ):
            continue

        matches.append(word)

    return matches


def _frequency_profile(candidates):
    """Letter and positional frequency tables for the candidate set."""

    letter_frequency = Counter()
    position_frequency = [Counter() for _ in range(5)]

    for word in candidates:
        for letter in set(word):
            letter_frequency[letter] += 1

        for position, letter in enumerate(word):
            position_frequency[position][letter] += 1

    return letter_frequency, position_frequency


def _frequency_score(word, letter_frequency, position_frequency):
    unique_score = sum(
        letter_frequency[letter] for letter in set(word)
    )

    position_score = sum(
        position_frequency[position][letter]
        for position, letter in enumerate(word)
    )

    return unique_score + position_score


def select_guess(candidates):
    """Choose a candidate using letter-frequency scoring."""

    if not candidates:
        raise ValueError("No possible words remain.")

    if len(candidates) == 1:
        return candidates[0]

    letter_frequency, position_frequency = _frequency_profile(candidates)

    return max(
        candidates,
        key=lambda word: _frequency_score(
            word, letter_frequency, position_frequency
        )
    )


_ALL_WORDS = None
_ALL_PROFILE = None


def _all_words():
    """Full word list, cached for probe guessing."""

    global _ALL_WORDS, _ALL_PROFILE

    if _ALL_WORDS is None:
        _ALL_WORDS = load_words()
        _ALL_PROFILE = _frequency_profile(_ALL_WORDS)

    return _ALL_WORDS, _ALL_PROFILE


def choose_guess(candidates, guesses_left):
    """
    Pick the next guess with a win-rate-first strategy.

    - When few candidates remain relative to the guesses left, guess a
      candidate directly: enumerating candidates guarantees the win as
      long as the true answer is among them.
    - Otherwise pick the word (candidate or full-list probe) whose feedback
      is expected to split the candidate set most evenly, sampling both
      the guess pool and the candidate answers when they are large so the
      bot stays fast. Candidate guesses are preferred over pure probes on
      equal splits because they can also win the game outright.
    """

    if not candidates:
        raise ValueError("No possible words remain.")

    if len(candidates) == 1:
        return candidates[0]

    letter_frequency, position_frequency = _frequency_profile(candidates)

    def frequency_key(word):
        return _frequency_score(
            word, letter_frequency, position_frequency
        )

    # Enumeration mode: every remaining candidate can be guessed once.
    if len(candidates) <= guesses_left:
        return max(candidates, key=frequency_key)

    # Last guess: only a candidate can win, so stop probing and commit to
    # the most likely remaining word.
    if guesses_left <= 1:
        return max(candidates, key=frequency_key)

    candidate_pool_size = 24
    probe_pool_size = 60
    sample_size = 200

    pool = sorted(
        candidates,
        key=frequency_key,
        reverse=True
    )[:candidate_pool_size]

    # Whenever enumeration cannot finish the game this turn, also probe
    # with full-list words ranked by discriminating power: a letter that
    # appears in only some candidates splits the set through presence
    # feedback (Y/R), while letters present in every candidate (the shared
    # greens) carry no information. Probes holding several discriminating
    # letters crack big "same greens, one varying slot" families at once.
    if len(candidates) > guesses_left:
        all_words, _ = _all_words()

        total = len(candidates)

        presence_counts = Counter()

        for word in candidates:
            for letter in set(word):
                presence_counts[letter] += 1

        def letter_weight(letter):
            count = presence_counts.get(letter, 0)
            return count * (total - count)

        def coverage_key(word):
            return sum(
                letter_weight(letter)
                for letter in set(word)
                if letter in presence_counts
            )

        probes = sorted(
            all_words,
            key=coverage_key,
            reverse=True
        )[:probe_pool_size]

        pool.extend(word for word in probes if word not in set(pool))

    if len(candidates) <= sample_size:
        sample = candidates
    else:
        sampler = random.Random(len(candidates))
        sample = sampler.sample(candidates, sample_size)

    candidate_set = set(candidates)

    best_guess = None
    best_ranking = None

    for guess in pool:
        partitions = Counter(
            get_feedback_lenient(word, guess) for word in sample
        )

        split_score = sum(
            count * count for count in partitions.values()
        )

        ranking = (
            split_score,
            0 if guess in candidate_set else 1,
            -frequency_key(guess)
        )

        if best_ranking is None or ranking < best_ranking:
            best_ranking = ranking
            best_guess = guess

    return best_guess
