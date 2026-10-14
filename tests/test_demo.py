"""Optional UI checks: run after installing requirements-demo.lock.txt."""
import importlib.util
from pathlib import Path
import unittest
import numpy as np
import pandas as pd

@unittest.skipUnless(importlib.util.find_spec("streamlit"), "optional Streamlit dependency not installed")
class DemoChecks(unittest.TestCase):
    def test_slider_seed_and_house_preserve_model_and_targets(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "demo.py"), default_timeout=30).run()
        self.assertEqual(len(app.exception), 0)
        model, X, y, predictions, _ = app.session_state["experiment"]
        clean_X, clean_y = X.copy(deep=True), y.copy(deep=True)
        coef = model.named_steps['regression'].coef_.copy()
        app.slider[0].set_value(0).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.metric[0].value, app.metric[1].value)
        app.slider[0].set_value(80).run()
        self.assertEqual(len(app.exception), 0)
        self.assertNotEqual(app.metric[0].value, app.metric[1].value)
        app.selectbox(key="damage_seed").select(1001).run()
        app.selectbox(key="house_row").select(X.index[1]).run()
        self.assertEqual(len(app.exception), 0)
        current_model, current_X, current_y, current_predictions, _ = app.session_state["experiment"]
        self.assertIs(model, current_model)
        pd.testing.assert_frame_equal(clean_X, current_X)
        pd.testing.assert_series_equal(clean_y, current_y)
        np.testing.assert_array_equal(coef, current_model.named_steps['regression'].coef_)
        np.testing.assert_array_equal(predictions, current_predictions)
