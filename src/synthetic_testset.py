"""
synthetic_testset.py
---------------------
Generates a LABELED test set of customer names against a watchlist.

This is the piece that makes honest precision/recall possible: real-world
screening data rarely comes with ground truth, so we build our own by
deliberately injecting near-duplicates of watchlist names (true positives)
alongside clearly unrelated names (true negatives) at a known ratio.
"""

import random
import re

from faker import Faker

fake = Faker()

# Character-level perturbations that mimic realistic screening near-misses:
# misspellings, transliteration variants, missing/extra characters.
_TRANSLITERATION_SWAPS = {"ph": "f", "v": "w", "c": "k", "y": "i", "th": "t"}


def _typo(name: str) -> str:
    """Swap two adjacent characters -- simulates a data-entry error."""
    if len(name) < 4:
        return name
    i = random.randint(1, len(name) - 3)
    chars = list(name)
    chars[i], chars[i + 1] = chars[i + 1], chars[i]
    return "".join(chars)


def _drop_char(name: str) -> str:
    """Drop one non-space character -- simulates truncation/OCR error."""
    idxs = [i for i, c in enumerate(name) if c != " "]
    if not idxs:
        return name
    i = random.choice(idxs)
    return name[:i] + name[i + 1 :]


def _transliterate(name: str) -> str:
    """Apply a transliteration-style substitution -- simulates romanised
    spelling variants of the same underlying name."""
    result = name.lower()
    for src, dst in _TRANSLITERATION_SWAPS.items():
        if src in result:
            result = result.replace(src, dst, 1)
            break
    return result.title()

def _initialise_middle(name: str) -> str:
    """'John Michael Smith' -> 'John M Smith' -- a common legitimate
    variant that a good matcher should still catch."""
    parts = name.split()
    if len(parts) < 3:
        return name
    parts[1] = parts[1][0]
    return " ".join(parts)


_PERTURBATIONS = [_typo, _drop_char, _transliterate, _initialise_middle]


def make_near_duplicate(watchlist_name: str) -> str:
    """Apply one random perturbation to a watchlist name to create a
    realistic true-positive test case."""
    perturb = random.choice(_PERTURBATIONS)
    return perturb(watchlist_name)


def build_test_set(watchlist_names, n_positive=150, n_negative=850, seed=42):
    """Build a labeled test set of (customer_name, watchlist_name, label)
    triples.

    - Positives: near-duplicates of a randomly sampled watchlist name
      (label = 1 -- SHOULD be flagged as a match).
    - Negatives: freshly generated fake customer names, paired with a
      random watchlist name they do NOT correspond to (label = 0 --
      should NOT be flagged).

    Returns a pandas DataFrame ready for scoring.
    """
    random.seed(seed)
    Faker.seed(seed)

    import pandas as pd

    rows = []

    positive_sources = random.choices(watchlist_names, k=n_positive)
    for watchlist_name in positive_sources:
        rows.append(
            {
                "customer_name": make_near_duplicate(watchlist_name),
                "watchlist_name": watchlist_name,
                "label": 1,
            }
        )

    for _ in range(n_negative):
        customer_name = fake.name()
        watchlist_name = random.choice(watchlist_names)
        # Guard against an accidental true match landing in the negative set.
        if customer_name.strip().lower() == watchlist_name.strip().lower():
            continue
        rows.append(
            {
                "customer_name": customer_name,
                "watchlist_name": watchlist_name,
                "label": 0,
            }
        )

    df = pd.DataFrame(rows).sample(frac=1, random_state=seed).reset_index(drop=True)
    return df
