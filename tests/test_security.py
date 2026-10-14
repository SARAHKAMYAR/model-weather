import itertools
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from model_weather.data import make_house_data, FEATURES
from model_weather.corruption import corrupt_floor_area
from model_weather.evaluation import evaluate_noise, make_model
from model_weather.config import dataset_rows
import run_experiment

class SecurityChecks(unittest.TestCase):
    def setUp(self):
        data = make_house_data(20)
        self.X, self.y = data[FEATURES], data.price
        self.model = make_model().fit(self.X, self.y)

    def test_generation_limits(self):
        for rows in (0, -1, 100001, True, 4.5):
            with self.assertRaises(ValueError): make_house_data(rows)
        for seed in (-1, True, 'secret-input'):
            with self.assertRaises(ValueError): make_house_data(seed=seed)

    def test_schema_and_nonfinite_rejected(self):
        for X in (self.X.rename(columns={'rooms': 'unexpected'}),
                  self.X.assign(rooms=1.5), self.X.assign(building_age_years=-1),
                  self.X.assign(floor_area_m2=np.inf)):
            with self.assertRaises(ValueError): corrupt_floor_area(X, .2, 1)
        with self.assertRaises(ValueError): corrupt_floor_area(self.X, 11, 1)

    def test_unbounded_iterators_and_work_budget(self):
        with self.assertRaises(ValueError): evaluate_noise(self.model, self.X, self.y, levels=itertools.repeat(0))
        with self.assertRaises(ValueError): evaluate_noise(self.model, self.X, self.y, seeds=itertools.count())
        with self.assertRaises(ValueError): evaluate_noise(self.model, self.X, self.y, levels=np.linspace(0,1,100), seeds=range(100))
        with self.assertRaises(ValueError): evaluate_noise(self.model, self.X, self.y, levels=[.2])

    def test_target_alignment(self):
        with self.assertRaises(ValueError): evaluate_noise(self.model, self.X, self.y.iloc[::-1])
        with self.assertRaises(ValueError): evaluate_noise(self.model, self.X, self.y * np.nan)

    def test_environment_errors_do_not_echo_values(self):
        with patch.dict(os.environ, {'MODEL_WEATHER_ROWS': 'private-invalid-input'}):
            with self.assertRaises(ValueError) as ctx: dataset_rows()
            self.assertNotIn('private-invalid-input', str(ctx.exception))
        with patch.dict(os.environ, {'MODEL_WEATHER_ROWS': '500'}): self.assertEqual(dataset_rows(), 500)

    def test_symlink_outputs_rejected_without_overwriting(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'run_experiment.py').touch()
            target = root / 'outside.txt'
            target.write_text('untouched')
            (root / 'results').mkdir()
            (root / 'results/noise_runs.csv').symlink_to(target)
            with patch.object(run_experiment, '__file__', str(root / 'run_experiment.py')):
                with self.assertRaises(ValueError): run_experiment.main()
            self.assertEqual(target.read_text(), 'untouched')
            (root / 'results/noise_runs.csv').unlink()
            (root / 'results').rmdir()
            (root / 'results').symlink_to(root, target_is_directory=True)
            with patch.object(run_experiment, '__file__', str(root / 'run_experiment.py')):
                with self.assertRaises(ValueError): run_experiment.main()
