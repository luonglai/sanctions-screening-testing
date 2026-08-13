# Sanctions Screening: Model Testing & Evaluation

A self-contained project simulating a sanctions name-screening model testing workflow:
building a labeled ground truth, testing multiple matching approaches, evaluating them
with precision/recall, documenting results for two different audiences, and
re-testing after a change.

## Why this project exists

This project is structured around the day-to-day of a screening/model-testing analyst role:

| Task | Where it's addressed |
|---|---|
| Model testing activities | `notebooks/01_model_testing_and_evaluation.ipynb`, Sections 2–4 |
| Evaluating recall & precision metrics | Notebook Section 4; `src/evaluation.py` |
| Analysing datasets | Notebook Section 1 (watchlist EDA) |
| Critically assessing models | Notebook Section 6 (failure-mode analysis) |
| Preparing executive summaries for stakeholders | `reports/executive_summary.md` |
| Maintaining accurate documentation | `docs/model_documentation.md` |
| Updating documentation after model changes | `docs/changelog.md` |
| Ongoing effectiveness of model monitoring | Notebook Section 7 (re-test simulation) |

## Structure

```
├── notebooks/
│   └── 01_model_testing_and_evaluation.ipynb   # main analysis — start here
├── src/
│   ├── data_loader.py          # watchlist loading (real OFAC data or sample fallback)
│   ├── synthetic_testset.py    # labeled ground-truth generation
│   ├── matching.py             # matching methods (exact, Levenshtein, Jaro-Winkler, phonetic)
│   └── evaluation.py           # precision/recall, confusion matrix, before/after comparison
├── data/
│   ├── raw/                    # real OFAC download goes here (gitignored, not checked in)
│   └── sample/                 # small bundled fallback, clearly fictional entities
├── docs/
│   ├── model_documentation.md  # technical methodology, results, limitations
│   └── changelog.md            # model/threshold change log with before/after metrics
└── reports/
    └── executive_summary.md    # one-page, non-technical stakeholder summary
```

## Data

- **Watchlist:** [OFAC's Specially Designated Nationals (SDN) list](https://sanctionslist.ofac.treas.gov/Home/SdnList) —
  the U.S. Treasury's real, public sanctions list. Download instructions are in
  `src/data_loader.py`. The notebook runs out of the box on a small bundled sample
  (`data/sample/sample_watchlist.csv`) of clearly fictional placeholder entities, so
  no download is required just to see the methodology run end-to-end.
- **Customer names:** synthetically generated (`Faker`) with controlled near-duplicates
  of watchlist names injected as labeled true positives. This is what makes honest
  precision/recall possible. It represents real screening logs rarely come pre-labeled with ground truth.

No real customer or transaction data is used anywhere in this project.

## Running it

```bash
pip install -r requirements.txt
jupyter notebook notebooks/01_model_testing_and_evaluation.ipynb
```

To use the real OFAC list instead of the sample, see the download instructions at the
top of `src/data_loader.py`, then save the file to `data/raw/sdn.csv`.

## Results (this run, on the sample watchlist)

Jaro-Winkler similarity at a 0.85 threshold caught 149/150 known matches with zero
false alerts. Full results, methodology, and limitations are in
`docs/model_documentation.md`; the stakeholder-facing version is in
`reports/executive_summary.md`.
