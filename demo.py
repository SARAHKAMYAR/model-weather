"""Optional local demo: python -m streamlit run demo.py."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from model_weather.data import make_house_data, FEATURES
from model_weather.corruption import corrupt_floor_area
from model_weather.evaluation import make_model, evaluate_noise, plot_results

st.set_page_config(page_title="Model Weather", page_icon="🌦️", layout="wide")
st.title("🌦️ Model Weather")
st.caption("Synthetic house data · A controlled learning experiment · Prices use synthetic currency units")
st.write("Move the slider to make floor-area measurements less accurate. The model, test houses and correct prices stay fixed.")

# Session-local state keeps one trained model per visitor. No file loading or deserialization.
if "experiment" not in st.session_state:
    data = make_house_data(500, seed=42)
    X_train, X_test, y_train, y_test = train_test_split(data[FEATURES], data.price, test_size=.25, random_state=42)
    model = make_model().fit(X_train, y_train)
    clean_predictions = model.predict(X_test)
    runs, summary = evaluate_noise(model, X_test, y_test)
    st.session_state.experiment = (model, X_test, y_test, clean_predictions, summary)
model, X_test, y_test, clean_predictions, summary = st.session_state.experiment

with st.sidebar:
    st.header("Try it yourself")
    noise_percent = st.slider("Floor-area noise SD (%)", min_value=0, max_value=80, value=20, step=5)
    seed = st.selectbox("Random damage seed", options=list(range(1000, 1020)), key="damage_seed")
    st.caption("For a 100 m² house, 20% means random error SD = 20 m². Individual errors can be positive or negative. Areas are clipped to at least 1 m².")
    st.write("Try 0%, then 20%, then 80%. Change the seed to see a different set of measurement errors.")

noise_fraction = noise_percent / 100
X_damaged = corrupt_floor_area(X_test, noise_fraction, seed)
damaged_predictions = model.predict(X_damaged)
clean_mae = mean_absolute_error(y_test, clean_predictions)
damaged_mae = mean_absolute_error(y_test, damaged_predictions)
# Twenty repeats at the slider's chosen level, independent of the displayed seed.
if noise_fraction == 0:
    selected_mean, selected_sd = clean_mae, 0.0
else:
    _, selected_summary = evaluate_noise(model, X_test, y_test, levels=(0, noise_fraction))
    selected_mean = selected_summary.iloc[1].mean_mae
    selected_sd = selected_summary.iloc[1].std_mae

left, middle, right = st.columns(3)
left.metric("Clean MAE", f"{clean_mae:,.0f}")
middle.metric("Damaged MAE · selected seed", f"{damaged_mae:,.0f}", delta=f"{damaged_mae - clean_mae:+,.0f}", delta_color="inverse")
right.metric("Mean MAE · 20 seeds", f"{selected_mean:,.0f}")
st.caption(f"Variation at {noise_percent}%: SD {selected_sd:,.0f} across 20 seeds. MAE is average absolute prediction error; lower is better. SD is not a confidence interval.")

chart_col, house_col = st.columns(2)
with chart_col:
    st.subheader("How error changes with damage")
    fig = plot_results(summary)
    ax = fig.axes[0]
    ax.scatter([noise_percent], [damaged_mae], color="#f97316", s=85, zorder=5, label="Your selected seed")
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)
    st.caption("Blue: original experiment with 20 seeds per level. Orange: your current setting. Error need not rise at every step or for every seed.")
with house_col:
    st.subheader("Inspect one test house")
    row_id = st.selectbox("House row ID", options=X_test.index.tolist(), key="house_row")
    position = X_test.index.get_loc(row_id)
    actual = y_test.loc[row_id]
    inspection = pd.DataFrame({"Clean input": X_test.loc[row_id], "Damaged input": X_damaged.loc[row_id]})
    st.dataframe(inspection.round(2), hide_index=False)
    st.write(f"**Correct price (unchanged):** {actual:,.0f}")
    st.write(f"**Clean prediction:** {clean_predictions[position]:,.0f}")
    st.write(f"**Damaged prediction:** {damaged_predictions[position]:,.0f}")
    st.caption("Only the measured floor area changes. The physical house and correct price do not change.")

st.subheader("Compare all 125 test houses")
comparison = pd.DataFrame({
    "House row ID": X_test.index,
    "Original area (m²)": X_test.floor_area_m2.to_numpy(),
    "Damaged area (m²)": X_damaged.floor_area_m2.to_numpy(),
    "Correct price": y_test.to_numpy(),
    "Clean prediction": clean_predictions,
    "Damaged prediction": damaged_predictions,
    "Clean absolute error": np.abs(y_test.to_numpy() - clean_predictions),
    "Damaged absolute error": np.abs(y_test.to_numpy() - damaged_predictions),
})
st.dataframe(comparison.round(2), hide_index=True)
st.download_button("Download this comparison as CSV", comparison.to_csv(index=False), file_name="model_weather_demo.csv", mime="text/csv")
with st.expander("What this experiment can and cannot tell us"):
    st.write("This model was trained on 375 synthetic houses once per session. All preprocessing used training data only. A linear price formula favors linear regression. Gaussian floor-area noise, one split and invented independent features cannot establish real-world reliability. This demo adds no missing-value experiment, neural network or real housing data.")
