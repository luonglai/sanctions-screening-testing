# Model Documentation: Sanctions Name-Screening Test

**Status:** Example run on bundled sample watchlist. Re-run against the real OFAC SDN
list (see `src/data_loader.py` for download instructions) and update the numbers
below before treating this as a real assessment.

**Last updated:** 2026-08-13
**Notebook:** `notebooks/01_model_testing_and_evaluation.ipynb`

---

## 1. Purpose & Scope

This document records the methodology, results, and known limitations of a name-matching
approach for sanctions screening: deciding whether a customer name is a likely match to
an entity on a sanctions watchlist.

**In scope:** matching algorithm selection, threshold testing, precision/recall
evaluation, failure-mode analysis.
**Out of scope:** production deployment, real-time integration, alias/address matching
(see Limitations), case-management workflow.

## 2. Data Sources

| Source | Description | Status |
|---|---|---|
| Watchlist | OFAC Specially Designated Nationals (SDN) List | Sample used in this run — see note below |
| Test set | Synthetically generated customer names with labeled near-duplicates | Generated, seed=42 |

**Sample vs. real data:** this run used the small bundled sample in `data/sample/`
(15 clearly fictional placeholder entities), not the real OFAC list, so the notebook
runs without requiring a manual download first. The methodology is identical either
way — only the watchlist size changes. Swap in the real SDN list (instructions in
`src/data_loader.py`) and re-run before treating results as representative.

**Test set construction:** 1,000 labeled pairs (150 positive / 850 negative, 15%
positive rate). Positives are near-duplicates of a randomly sampled watchlist name,
generated via one of: character transposition (typo), character drop (truncation/OCR
error), transliteration-style substitution, or middle-name initialisation. Negatives
are freshly generated names paired with a random watchlist entry they do not match.

## 3. Methodology

Four matching methods were tested against the same labeled test set:

| Method | Description |
|---|---|
| Exact | Case-insensitive string equality — baseline |
| Levenshtein | Edit-distance similarity, normalised by string length |
| Jaro-Winkler | Prefix-weighted string similarity, tuned for personal names |
| Phonetic (Soundex) | Sound-based matching, catches transliteration variants spelling-based methods miss |

Each method produces a similarity score in [0, 1]. Precision, recall, and F1 were
computed at threshold increments of 0.05 from 0.50 to 1.00.

## 4. Results

**Mean score separation** (higher gap = better discrimination between true and false matches):

| Method | Mean score — true matches | Mean score — non-matches |
|---|---|---|
| Exact | 0.007 | 0.000 |
| Levenshtein | 0.908 | 0.189 |
| Jaro-Winkler | 0.967 | 0.514 |
| Phonetic | 0.840 | 0.002 |

**Selected method:** Jaro-Winkler: best precision/recall trade-off across the
threshold sweep (see notebook Section 4 for the full PR curve).

**Recommended operating threshold: 0.85**

| Metric | Value |
|---|---|
| Precision | 1.00 |
| Recall | 0.993 (149/150) |
| False positives | 0 |
| False negatives | 1 |
| Alerts generated (of 1,000 pairs tested) | 149 |

## 5. Assumptions & Limitations

- **Single-name matching only.** This tests full-name-to-full-name matching. It does
  not use address, date of birth, nationality, or other identifying fields that a real
  screening system would combine with name matching to reduce false positives.
- **No alias data.** OFAC's SDN list has a one-to-many relationship with an aliases
  file (`ALT.CSV`) — a real sanctioned entity may be listed under multiple known
  aliases. This project uses only primary names; a production system must join in
  alias data or it will systematically under-match.
- **Synthetic ground truth.** The labeled test set is generated, not observed from
  real screening logs. It's designed to be realistic (common near-miss patterns) but
  is not a substitute for testing against real historical alert data.
- **Small watchlist in this run.** The sample watchlist has 15 entities. Precision at
  scale (the real SDN list has ~19,000+ entities) may differ — more entities means
  more opportunities for coincidental similarity, which typically *lowers* precision
  at a fixed threshold. Re-test against the full list before drawing conclusions at
  production scale.

## 6. Monitoring Plan

Re-run the test-set generation with a new random seed periodically (see notebook
Section 7) and compare precision/recall against this baseline. A meaningful drop
at the recommended threshold (see `evaluation.compare_runs`) should trigger:
1. Investigation into what changed (data drift vs. genuine model degradation)
2. A logged entry in `docs/changelog.md` with before/after metrics
3. A threshold or method review if the drop persists across re-tests

## 7. Change History

See `docs/changelog.md` for the full log of method/threshold changes and their
before/after impact on precision and recall.
