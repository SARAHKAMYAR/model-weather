"""Nonsecret local configuration. This project needs no credentials."""
import os
from .validation import integer

def dataset_rows():
    raw = os.environ.get("MODEL_WEATHER_ROWS", "500")
    if len(raw) > 6 or not raw.isascii() or not raw.isdecimal():
        raise ValueError("MODEL_WEATHER_ROWS must be an integer from 4 to 100000")
    return integer(int(raw), "MODEL_WEATHER_ROWS", 4, 100_000)
