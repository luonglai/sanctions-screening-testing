"""
evaluation.py
-------------
Turns match scores into the metrics a screening-model tester actually
reports: precision/recall across thresholds, a confusion matrix at a
chosen operating point, and a simple drift check for re-testing after
a model or data change.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve, confusion_matrix


def threshold_sweep(y_true, scores, thresholds=None):
    """Compute precision/recall/F1 at each threshold in `thresholds`.
    Returns a DataFrame -- one row per threshold -- for plotting and
    for picking a recommended operating point."""
    if thresholds is None:
        thresholds = np.round(np.arange(0.50, 1.01, 0.05), 2)

    rows = []
    for t in thresholds:
        y_pred = (scores >= t).astype(int)
        tp = int(((y_pred == 1) & (y_true == 1)).sum())
        fp = int(((y_pred == 1) & (y_true == 0)).sum())
        fn = int(((y_pred == 0) & (y_true == 1)).sum())
        tn = int(((y_pred == 0) & (y_true == 0)).sum())

        precision = tp / (tp + fp) if (tp + fp) > 0 else np.nan
        recall = tp / (tp + fn) if (tp + fn) > 0 else np.nan
        f1 = (
            2 * precision * recall / (precision + recall)
            if precision and recall and (precision + recall) > 0
            else np.nan
        )

        rows.append(
            {
                "threshold": t,
                "precision": precision,
                "recall": recall,
                "f1": f1,
                "true_positives": tp,
                "false_positives": fp,
                "false_negatives": fn,
                "true_negatives": tn,
                "alerts_generated": tp + fp,
            }
        )
    return pd.DataFrame(rows)


def pr_curve_points(y_true, scores):
    """sklearn's precision_recall_curve, for a smooth PR curve plot
    (finer-grained than the threshold sweep table)."""
    precision, recall, thresholds = precision_recall_curve(y_true, scores)
    return precision, recall, thresholds


def confusion_at_threshold(y_true, scores, threshold):
    """Confusion matrix at a single chosen threshold -- the operating
    point you'd actually recommend in the executive summary."""
    y_pred = (scores >= threshold).astype(int)
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    return pd.DataFrame(
        cm,
        index=["actual_no_match", "actual_match"],
        columns=["predicted_no_match", "predicted_match"],
    )


def compare_runs(run_a: pd.DataFrame, run_b: pd.DataFrame, label_a="before", label_b="after"):
    """Side-by-side comparison of two threshold-sweep tables -- this is
    what backs the changelog entry when a model or threshold changes:
    'metric before' vs 'metric after' at the same threshold."""
    merged = run_a.merge(run_b, on="threshold", suffixes=(f"_{label_a}", f"_{label_b}"))
    merged["precision_delta"] = merged[f"precision_{label_b}"] - merged[f"precision_{label_a}"]
    merged["recall_delta"] = merged[f"recall_{label_b}"] - merged[f"recall_{label_a}"]
    return merged
