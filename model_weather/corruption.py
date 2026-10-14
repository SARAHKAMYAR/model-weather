"""Damage feature copies without changing the clean inputs."""
import numpy as np

def corrupt_floor_area(X, noise_fraction, seed, minimum_area=1.0):
    """Add N(0, (fraction * ORIGINAL area)^2) noise; clip to minimum_area m².

    A fraction of 0.10 means noise SD is 10% of each original area.
    Each call starts from clean X, never from a previously damaged copy.
    """
    from .validation import features, finite_number, integer
    features(X)
    noise_fraction = finite_number(noise_fraction, "noise_fraction", 0, 10)
    minimum_area = finite_number(minimum_area, "minimum_area", 0.000001, 1_000_000)
    seed = integer(seed, "seed")
    area = X["floor_area_m2"].to_numpy(dtype=float)
    if not np.all(np.isfinite(area)) or np.any(area < minimum_area):
        raise ValueError("original areas must be finite and at least minimum_area")
    damaged = X.copy(deep=True)
    if noise_fraction == 0:
        return damaged
    noise = np.random.default_rng(seed).normal(0, noise_fraction * area)
    damaged["floor_area_m2"] = np.maximum(minimum_area, area + noise)
    return damaged
