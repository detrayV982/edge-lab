"""Tests for the recalibration step."""
import numpy as np
import pandas as pd

from edgelab import recalibrate
from synthetic_league import make_features


# Forecasts that run too high for the home team are pulled down toward the real win rate.
def test_recalibrator_corrects_a_known_overconfidence():
    random = np.random.default_rng(3)
    stated = pd.Series(random.uniform(0.2, 0.8, 5000))
    outcomes = pd.Series((random.uniform(size=5000) < stated - 0.1).astype(int))
    corrected = recalibrate.apply_recalibrator(recalibrate.fit_recalibrator(stated, outcomes), stated)
    assert abs(corrected.mean() - outcomes.mean()) < 0.005 and corrected.mean() < stated.mean() - 0.07


# The validation window is exactly the five seasons before the test season.
def test_validation_window_is_the_five_earlier_seasons():
    validation = recalibrate.validation_predictions(make_features(), 2023)
    assert sorted(validation["season"].unique()) == [2018, 2019, 2020, 2021, 2022]
