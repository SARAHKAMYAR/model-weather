# Later experiments (not implemented in version 1)

1. Missing values: add SimpleImputer before StandardScaler, fit the pipeline on training data only, and replace selected test features with NaN at fixed rates. Measure and repeat as in version 1.
2. Feature sensitivity: corrupt area, rooms, and age separately. Define meaningful units, rounding and bounds for each feature; equal percentages need not mean equal damage.
3. PyTorch: train a small network on the same train/test row IDs. Fit its preprocessing on training only, fix training seeds, and give both models exactly the same damaged inputs. Record optimization and initialization variation separately.
4. Streamlit: implemented as the separate optional `demo.py` extension. Its model is trained locally once per session; a noise slider, seed selector and house inspector reuse that model. See the main README for launch instructions.

Complete and understand the first experiment before adding these dependencies.
