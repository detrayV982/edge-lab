"""Tests for season-by-season scoring and the bootstrap intervals."""
import pandas as pd
import pytest

from edgelab.backtest import roi_summary
from edgelab.evaluate import mean_interval, season_scores


# Ties are left out of scoring and the pooled row covers every decided game.
def test_season_scores_drop_ties_and_pool_all_seasons():
    table = pd.DataFrame({"season": [2023, 2023, 2024], "home_score": [20, 10, 7], "away_score": [10, 10, 14],
                          "p": [1.0, 0.5, 0.0]})
    result = season_scores(table, {"model": "p"})
    assert list(result["season"]) == ["2023", "2024", "all"]
    assert list(result["games"]) == [1, 1, 2] and result["model_brier"].iloc[-1] == 0.0


# A constant series has a zero-width interval and an empty one has none.
def test_mean_interval_on_known_cases():
    assert mean_interval(pd.Series([0.5] * 20)) == (0.5, 0.5)
    assert all(pd.isna(value) for value in mean_interval(pd.Series([], dtype=float)))


# The interval surrounds the average and is the same on every run.
def test_mean_interval_brackets_the_mean_and_repeats():
    values = pd.Series([-1.0, 0.9] * 50)
    low, high = mean_interval(values)
    assert low < values.mean() < high and (low, high) == mean_interval(values)


# ROI is profit divided by money staked, with pushes counted as staked.
def test_roi_summary_counts_pushes_as_staked():
    ledger = pd.DataFrame({"status": ["won", "lost", "push"], "stake": [10, 10, 10], "profit": [9.0, -10.0, 0.0]})
    result = roi_summary(ledger)
    assert result["roi"] == pytest.approx(-1 / 30) and (result["won"], result["lost"], result["push"]) == (1, 1, 1)
    assert result["roi_low"] <= result["roi"] <= result["roi_high"]
