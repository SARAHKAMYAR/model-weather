"""Synthetic data only; these are not real houses or market prices."""
import numpy as np
import pandas as pd

FEATURES = ["floor_area_m2", "rooms", "building_age_years"]

def make_house_data(n_rows=500, seed=42):
    """Return reproducible invented houses and prices in synthetic currency units."""
    from .validation import integer, MAX_ROWS
    n_rows = integer(n_rows, "n_rows", 4, MAX_ROWS)
    seed = integer(seed, "seed")
    rng = np.random.default_rng(seed)
    area = rng.uniform(30, 250, n_rows)
    rooms = rng.integers(1, 7, n_rows)
    age = rng.uniform(0, 80, n_rows)
    price = 50_000 + 3_000 * area + 10_000 * rooms - 800 * age + rng.normal(0, 15_000, n_rows)
    return pd.DataFrame({"floor_area_m2": area, "rooms": rooms,
                         "building_age_years": age, "price": price})
