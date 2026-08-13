# Model Changelog

Every change to the matching method, threshold, or watchlist source gets logged here
with before/after metrics. This is how updates in the model are documented.

Use the `compare_runs()` function in `src/evaluation.py` to generate the before/after
numbers for a new entry (see notebook Section 7 for a worked example).

---

## v1.0 — 2026-08-13 — Initial method selection

**Change:** Selected Jaro-Winkler as the primary matching method, threshold 0.85.

**Reason:** Tested four candidate methods (exact, Levenshtein, Jaro-Winkler, phonetic)
against the same 1,000-pair labeled test set. Jaro-Winkler showed the clearest separation between true-match and non-match scores (0.967 vs. 0.514 mean). At the selected 0.85 threshold specifically, it matched Levenshtein's perfect precision while catching meaningfully more true matches (99.3% vs. 80.0% recall).

| Metric | Value |
|---|---|
| Precision @ 0.85 | 1.00 |
| Recall @ 0.85 | 0.993 |

**Full detail:** `docs/model_documentation.md`, Sections 3–4

---

## Template for future entries

```
## vX.X — YYYY-MM-DD — [short description]

**Change:** [what changed — method, threshold, watchlist source, test-set generation]

**Reason:** [what triggered this — scheduled re-test, observed drift, new data source]

| Metric | Before | After | Delta |
|---|---|---|---|
| Precision @ threshold | | | |
| Recall @ threshold | | | |

**Author:**
**Full detail:**
```
