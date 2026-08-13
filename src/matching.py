"""
matching.py
-----------
Name-matching functions for sanctions screening testing.

Each function takes two names and returns a similarity score in [0, 1],
where 1.0 = identical. Keeping every method on the same 0-1 scale means
they can be compared directly and swapped into the same threshold-testing
pipeline in the notebook.
"""

import jellyfish


def exact_match(name_a: str, name_b: str) -> float:
    """Exact, case-insensitive match. 1.0 or 0.0 only -- the baseline
    every other method should beat."""
    return 1.0 if name_a.strip().lower() == name_b.strip().lower() else 0.0


def levenshtein_similarity(name_a: str, name_b: str) -> float:
    """Edit-distance similarity, normalised by the longer string's length."""
    a, b = name_a.strip().lower(), name_b.strip().lower()
    if not a and not b:
        return 1.0
    distance = jellyfish.levenshtein_distance(a, b)
    return 1 - distance / max(len(a), len(b), 1)


def jaro_winkler_similarity(name_a: str, name_b: str) -> float:
    """Jaro-Winkler similarity -- weights matching prefixes more heavily,
    which tends to suit personal names better than raw edit distance."""
    return jellyfish.jaro_winkler_similarity(name_a.strip().lower(), name_b.strip().lower())


def phonetic_match(name_a: str, name_b: str) -> float:
    """Soundex-based phonetic match. Binary (1.0 / 0.0) since Soundex
    itself doesn't produce a graded score -- useful for catching
    transliteration variants that spelling-based methods miss."""
    a, b = name_a.strip(), name_b.strip()
    if not a or not b:
        return 0.0
    return 1.0 if jellyfish.soundex(a) == jellyfish.soundex(b) else 0.0


METHODS = {
    "exact": exact_match,
    "levenshtein": levenshtein_similarity,
    "jaro_winkler": jaro_winkler_similarity,
    "phonetic": phonetic_match,
}


def score_pairs(pairs_df, name_col_a="customer_name", name_col_b="watchlist_name", method="jaro_winkler"):
    """Apply a scoring method across a DataFrame of candidate name pairs.
    Returns the DataFrame with a `score` column added."""
    scorer = METHODS[method]
    pairs_df = pairs_df.copy()
    pairs_df["score"] = pairs_df.apply(
        lambda row: scorer(row[name_col_a], row[name_col_b]), axis=1
    )
    return pairs_df
