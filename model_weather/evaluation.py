"""Train once and evaluate fixed test rows and correct targets."""
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from .corruption import corrupt_floor_area

NOISE_LEVELS = (0.0, 0.05, 0.10, 0.20, 0.40, 0.80)
NOISE_SEEDS = tuple(range(1000, 1020))

def make_model():
    return Pipeline([("scale", StandardScaler()), ("regression", LinearRegression())])

def evaluate_noise(model, X_test, y_test, levels=NOISE_LEVELS, seeds=NOISE_SEEDS):
    """Return per-run MAE and summaries; never fit or change targets here.

    SD measures variation across simulated corruptions, not a confidence interval.
    Reusing seeds across levels pairs the underlying random draws.
    """
    from .validation import features, bounded_items, finite_number, integer, MAX_RUNS, MAX_PREDICTIONS
    features(X_test)
    if not isinstance(y_test, pd.Series) or not y_test.index.equals(X_test.index):
        raise ValueError("targets must be a Series aligned with test rows")
    if not pd.api.types.is_numeric_dtype(y_test.dtype) or not np.isfinite(y_test.to_numpy(dtype=float)).all():
        raise ValueError("targets must be finite numeric values")
    levels = tuple(finite_number(v, "noise_fraction", 0, 10) for v in bounded_items(levels, "levels", 100))
    seeds = tuple(integer(v, "seed") for v in bounded_items(seeds, "seeds", 100))
    if len(seeds) < 2 or len(set(seeds)) != len(seeds):
        raise ValueError("provide at least two distinct seeds")
    if len(set(levels)) != len(levels) or 0 not in levels:
        raise ValueError("levels must be distinct and include the clean baseline")
    if len(seeds) * len(levels) > MAX_RUNS or len(seeds) * len(levels) * len(X_test) > MAX_PREDICTIONS:
        raise ValueError("experiment exceeds the supported work budget")
    records = []
    for level in levels:
        for seed in seeds:
            damaged = corrupt_floor_area(X_test, level, seed)
            records.append({"noise_fraction": level, "noise_percent": level * 100,
                            "seed": seed, "mae": mean_absolute_error(y_test, model.predict(damaged))})
    runs = pd.DataFrame(records)
    summary = runs.groupby(["noise_fraction", "noise_percent"], as_index=False).agg(
        mean_mae=("mae", "mean"), std_mae=("mae", "std"),
        min_mae=("mae", "min"), max_mae=("mae", "max"), repeats=("mae", "size"))
    return runs, summary

def plot_results(summary):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.errorbar(summary.noise_percent, summary.mean_mae, yerr=summary.std_mae,
                fmt="o-", capsize=5, color="#2563eb", label="Mean MAE ± 1 SD across repeats")
    baseline = summary.loc[summary.noise_percent == 0, "mean_mae"].iloc[0]
    ax.axhline(baseline, color="#64748b", linestyle="--", label="Clean baseline")
    ax.set(xlabel="Floor-area noise SD (% of each original area)",
           ylabel="MAE (synthetic currency units)", title="Model Weather — synthetic house data")
    ax.grid(alpha=0.2)
    ax.legend()
    fig.tight_layout()
    return fig
