# Model Weather

**Synthetic data — a controlled learning experiment, not evidence of real-world reliability.**

## Research question
How does prediction error change as test input quality gets worse?

## Setup and run
Use Python 3.14 (the recorded run used 3.14). From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.lock.txt
python run_experiment.py
python -m unittest discover -s tests -v
python -m ipykernel install --user --name model-weather --display-name "Model Weather"
```

Open `notebooks/experiment.ipynb` in your notebook editor and select the Model Weather kernel. The saved notebook already includes executed outputs. Restart and run all cells to reproduce it. The script writes the CSVs and chart in `results/`; the notebook independently reproduces and checks them.

## Experiment design
- Generate 500 invented houses with seed 42: area 30–250 m², rooms 1–6, age 0–80 years.
- Synthetic price = 50,000 + 3,000 × area + 10,000 × rooms − 800 × age + Gaussian price noise (SD 15,000). Prices use synthetic currency units.
- Split once: 375 training rows, 125 test rows, split seed 42. Saved row IDs are in `results/split.csv`.
- Fit StandardScaler and LinearRegression in one pipeline on training rows only. Scaling learns feature means and spread; linear regression learns a weighted sum. No refitting during damage evaluation.
- MAE is the average absolute prediction error, in the same units as price.
- Damage levels: 0%, 5%, 10%, 20%, 40%, 80%. Each test area gets zero-mean Gaussian noise whose SD is that fraction of its **original** area. For a 100 m² house, 20% means SD 20 m²; it does not mean every error is exactly 20 m².
- Clip damaged area to at least 1 m². This prevents impossible nonpositive values but changes the noise distribution, particularly at high damage levels.
- At each level, use 20 distinct seeds (1000–1019), always starting from clean inputs. Seeds are paired across levels. Keep model, rows, other features and correct prices fixed.
- Summarize mean MAE and sample SD across repetitions. SD reflects corruption variability conditional on this split and model; it is not a confidence interval. The repeated clean baseline is identical, with SD zero.

## Actual findings
The clean-test MAE was 14,295.53 synthetic currency units. At 80% floor-area noise SD, mean MAE was 239,352.34 (SD 15,207.77). The mean increased at every tested level in this run. That is an observation, not a rule: individual runs or other datasets can improve by chance when noise cancels existing errors.

| Noise SD / original area | Mean MAE | SD across runs |
| --- | ---: | ---: |
| 0% | 14,295.53 | 0.00 |
| 5% | 21,986.80 | 1,597.75 |
| 10% | 35,554.04 | 2,672.64 |
| 20% | 65,744.70 | 4,826.56 |
| 40% | 128,149.31 | 9,279.98 |
| 80% | 239,352.34 | 15,207.77 |

![Noise versus MAE](results/noise_vs_mae.png)

Full per-run values: `results/noise_runs.csv`. Summary: `results/noise_summary.csv`. Recorded package versions: `results/environment.json`.

## Meaningful checks
Experiment and security checks include tests that verify deterministic corruption, independent copies, unchanged clean features and targets, unchanged fitted coefficients and scaler statistics, zero-noise identity, positive damaged areas, invalid-level rejection, repeat counts, and training-only scaler means. No test requires increasing error.

## Limitations
The synthetic target is linear, favoring linear regression. Rooms and area are sampled independently, unlike realistic housing data. One split, one model and one noise mechanism cannot establish general performance. Clipping affects large-noise behavior. This measures feature measurement error while true price stays fixed; it does not simulate houses physically changing size. It excludes missingness, correlated errors, shifts in market prices and real-world deployment conditions. Results may differ with seeds and versions.

## Learning path
The notebook explains each step before its code and ends with small exercises and hints. Reusable code lives in `model_weather/`. Future missing-value, feature-specific, PyTorch and Streamlit work is described separately in `extensions/README.md`; none is part of this initial experiment.

## Security and local configuration
See [SECURITY.md](SECURITY.md) for implemented safeguards, verified scan/audit results, remaining risks and hook/CI setup. No secrets are needed. An optional `MODEL_WEATHER_ROWS` environment variable controls dataset size; `.env.example` contains only a nonsecret example. The default experiment and findings are unchanged.

## Hands-on local demo (optional extension)

From the project folder, with `.venv` activated:

```bash
python -m pip install --require-hashes -r requirements-demo.lock.txt
python scripts/run_demo.py
```

Open http://127.0.0.1:8501 in your browser. Stop the server with Ctrl+C.

Try the floor-area noise slider at 0%, 20% and 80%. Change the random seed to see different measurement errors. Select a test house and compare its original area, damaged area, unchanged correct price and the two predictions. The orange point on the chart represents your selected seed; the blue curve summarizes the original experiment's 20 repetitions. The metrics also show the 20-seed mean and SD at the slider's selected level. Download the current comparison as CSV if useful.

The fixed synthetic dataset and model are created once per browser session. Slider and seed changes never retrain the model or overwrite saved experiment files. This optional Streamlit interface is separate from the first-version notebook and CLI. No credentials, file uploads, external datasets or model deserialization are used. The local launcher binds to loopback. Hosted configuration supports external access while retaining CORS/XSRF protection and hiding detailed errors. No private data or credentials are used. See [DEPLOYMENT.md](DEPLOYMENT.md) for the reviewed Community Cloud setup and its limitations.

Run `python -m unittest discover -s tests -v` after installing the demo dependency to include the interactive-control regression check (13 tests total). Without Streamlit, the optional check is skipped.

## Public Streamlit deployment
Follow [DEPLOYMENT.md](DEPLOYMENT.md). Root `requirements.txt` automatically selects the complete hashed demo lock. Choose Python **3.14**, branch `main`, and entrypoint `demo.py`. The deployment tests guard dependency selection and the safe local launcher. Commit and push only after reviewing the diff and passing checks; hosting is a separate manual step.
