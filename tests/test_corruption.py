import unittest
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from model_weather.data import make_house_data, FEATURES
from model_weather.corruption import corrupt_floor_area
from model_weather.evaluation import make_model, evaluate_noise

class ExperimentChecks(unittest.TestCase):
    def setUp(self):
        data = make_house_data()
        self.X, self.Xt, self.y, self.yt = train_test_split(data[FEATURES], data.price, test_size=.25, random_state=42)

    def test_copy_reproducibility_and_unchanged_columns(self):
        before = self.Xt.copy(deep=True)
        damaged = corrupt_floor_area(self.Xt, .4, 1000)
        pd.testing.assert_frame_equal(self.Xt, before)
        pd.testing.assert_frame_equal(damaged, corrupt_floor_area(self.Xt, .4, 1000))
        pd.testing.assert_frame_equal(damaged.drop(columns="floor_area_m2"), before.drop(columns="floor_area_m2"))
        self.assertFalse(np.array_equal(damaged.floor_area_m2, before.floor_area_m2))
        pd.testing.assert_frame_equal(corrupt_floor_area(self.Xt, 0, 2), before)
        damaged.iloc[0, 0] = 99999
        pd.testing.assert_frame_equal(self.Xt, before)

    def test_positive_areas_and_invalid_levels(self):
        self.assertTrue((corrupt_floor_area(self.Xt, 10, 1).floor_area_m2 >= 1).all())
        for value in [-1, float("nan"), float("inf")]:
            with self.assertRaises(ValueError):
                corrupt_floor_area(self.Xt, value, 1)

    def test_evaluation_preserves_inputs_targets_and_fitted_model(self):
        model = make_model().fit(self.X, self.y)
        before_X, before_y = self.Xt.copy(deep=True), self.yt.copy(deep=True)
        coef = model.named_steps["regression"].coef_.copy()
        scaler = model.named_steps["scale"].mean_.copy()
        runs, summary = evaluate_noise(model, self.Xt, self.yt)
        pd.testing.assert_frame_equal(self.Xt, before_X)
        pd.testing.assert_series_equal(self.yt, before_y)
        np.testing.assert_array_equal(coef, model.named_steps["regression"].coef_)
        np.testing.assert_array_equal(scaler, model.named_steps["scale"].mean_)
        np.testing.assert_allclose(scaler, self.X.mean().to_numpy())
        self.assertEqual(len(runs), 120)
        self.assertTrue((summary.repeats == 20).all())
        self.assertAlmostEqual(summary.iloc[0].std_mae, 0)

if __name__ == "__main__":
    unittest.main()
