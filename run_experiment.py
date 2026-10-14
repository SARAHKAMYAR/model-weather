"""Run from the project root: python run_experiment.py"""
from pathlib import Path
import json
import platform
import numpy as np
import pandas as pd
import sklearn
import matplotlib
matplotlib.use("Agg")
from sklearn.model_selection import train_test_split
from model_weather.config import dataset_rows
from model_weather.data import make_house_data, FEATURES
from model_weather.evaluation import make_model, evaluate_noise, plot_results

def main():
    out = Path(__file__).resolve().parent / "results"
    # Fixed output location; reject symlinks before writing any artifact.
    if out.is_symlink():
        raise ValueError("results directory must not be a symlink")
    out.mkdir(exist_ok=True)
    for name in ("synthetic_houses.csv", "split.csv", "noise_runs.csv", "noise_summary.csv", "noise_vs_mae.png", "environment.json"):
        if (out / name).is_symlink():
            raise ValueError("result files must not be symlinks")
    data = make_house_data(n_rows=dataset_rows())
    X_train, X_test, y_train, y_test = train_test_split(
        data[FEATURES], data.price, test_size=0.25, random_state=42)
    model = make_model()
    model.fit(X_train, y_train)
    runs, summary = evaluate_noise(model, X_test, y_test)
    data.to_csv(out / "synthetic_houses.csv", index=False)
    pd.DataFrame({"row_id": data.index, "split": np.where(data.index.isin(X_train.index), "train", "test")}).to_csv(out / "split.csv", index=False)
    runs.to_csv(out / "noise_runs.csv", index=False)
    summary.to_csv(out / "noise_summary.csv", index=False)
    fig = plot_results(summary)
    fig.savefig(out / "noise_vs_mae.png", dpi=160)
    import matplotlib.pyplot as plt
    plt.close(fig)
    (out / "environment.json").write_text(json.dumps({"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__, "scikit-learn": sklearn.__version__, "matplotlib": matplotlib.__version__}, indent=2))
    print(summary.to_string(index=False))

if __name__ == "__main__":
    main()
