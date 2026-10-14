"""Bound local experiment inputs before allocating work; never echo input values."""
from itertools import islice
from numbers import Integral, Real
import numpy as np
import pandas as pd
from .data import FEATURES

MAX_ROWS = 100_000
MAX_RUNS = 1_000
MAX_PREDICTIONS = 2_000_000

def integer(value, name, minimum=0, maximum=2**32-1):
    if isinstance(value, bool) or not isinstance(value, Integral) or not minimum <= value <= maximum:
        raise ValueError(f"{name} must be an integer within the supported range")
    return int(value)

def finite_number(value, name, minimum, maximum):
    if isinstance(value, bool) or not isinstance(value, Real) or not np.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError(f"{name} must be finite and within the supported range")
    return float(value)

def bounded_items(values, name, maximum):
    items = tuple(islice(iter(values), maximum + 1))
    if not items or len(items) > maximum:
        raise ValueError(f"{name} exceeds the supported item count or is empty")
    return items

def features(X):
    if not isinstance(X, pd.DataFrame) or X.columns.has_duplicates or list(X.columns) != FEATURES:
        raise ValueError("features must contain exactly the expected columns in order")
    integer(len(X), "row count", 1, MAX_ROWS)
    if any(not pd.api.types.is_numeric_dtype(t) or pd.api.types.is_bool_dtype(t) for t in X.dtypes):
        raise ValueError("features must be numeric")
    values = X.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("features must be finite")
    if (values[:, 0] < 1).any() or (values[:, 0] > 1_000_000).any():
        raise ValueError("floor area exceeds the supported range")
    if (values[:, 1] < 1).any() or (values[:, 1] > 1000).any() or (values[:, 1] % 1 != 0).any():
        raise ValueError("rooms must be positive integers within the supported range")
    if (values[:, 2] < 0).any() or (values[:, 2] > 1000).any():
        raise ValueError("building age exceeds the supported range")
