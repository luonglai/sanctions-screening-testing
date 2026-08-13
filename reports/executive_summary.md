# Executive Summary: Sanctions Name-Screening Test

**Audience:** business & compliance stakeholders (non-technical)
**Full technical detail:** `docs/model_documentation.md`

---

## The question

When a customer's name is checked against a sanctions watchlist, how do we decide
whether it's a real match — closely enough to trust the decision, without burying
analysts in false alerts?

## The recommendation

Use **Jaro-Winkler name similarity** with an alert threshold of **0.85**.

At this setting, in a controlled test of 1,000 name pairs (150 known matches, 850
known non-matches):

- **Every genuine match but one was caught** (99.3% recall)
- **Zero false alerts were generated** (100% precision)

## Why this threshold, not a stricter or looser one

- **Looser threshold (e.g. 0.70):** catches slightly more edge cases, but starts
  generating false alerts, which requires more analyst review time spent on names that aren't real matches.
- **Stricter threshold (e.g. 0.95):** cuts false alerts to zero but starts missing
  real near-duplicate matches (misspellings, transliteration variants). This is the
  costlier failure mode, since a missed sanctioned entity is a regulatory risk,
  not just wasted time.
- **0.85 was the point where both error types were effectively minimised together**
  — see the precision-recall chart in the notebook for the full trade-off curve.

## What this doesn't cover yet

- Tested on a small sample watchlist, not the full ~19,000-entity OFAC list. Therefore, results should be re-confirmed at full scale before this threshold is treated as final.
- Name-only matching. This pipeline doesn't yet incorporate date of birth, nationality, or address, which a production system would use to reduce false positives further.
- One-time test, not continuous monitoring — see "Next steps."

## Next steps

1. Re-run against the full OFAC SDN list to confirm the threshold holds at scale.
2. Establish a recurring re-test cadence (see `docs/model_documentation.md`,
   Section 6) to catch performance drift before it becomes a live gap.
3. Extend matching to include alias data, not just primary names.
