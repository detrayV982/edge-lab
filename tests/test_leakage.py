"""Leakage tests: poisoned future rows must not move earlier predictions, and the guard must fire."""
import numpy as np
import pandas as pd
import pytest

from edgelab.backtest import LeakageError, assert_no_leakage, walk_forward
from edgelab.recalibrate import add_recalibrated
from synthetic_league import make_features, make_games, make_stats

CUTOFFS = ["2023-10-06", "2024-10-06", "2025-09-01"]  # each one is a game day in the made-up league


# Rewrites every score, stat line and moneyline of games dated on or after the cutoff.
def poison_from(cutoff: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    games = make_games()
    stats = make_stats(games)
    future = games["gameday"] >= cutoff
    random = np.random.default_rng(99)
    games.loc[future, "home_score"] = random.integers(50, 99, future.sum())
    games.loc[future, "away_score"] = 0
    games.loc[future, ["home_moneyline", "away_moneyline"]] = [-900, 600]
    future_stats = stats["game_id"].isin(games.loc[future, "game_id"])
    for column in ["passing_epa", "rushing_epa"]:
        stats.loc[future_stats, column] = random.normal(30, 50, future_stats.sum())
    return games, stats


# Predictions indexed by game so two runs can be compared row by row.
def predictions_by_game(features: pd.DataFrame) -> pd.DataFrame:
    predictions = add_recalibrated(features, walk_forward(features))
    return predictions.set_index("game_id")[["gameday", "model_prob", "recal_prob"]]


# A game's own result and everything after it can change without moving any prediction made by kickoff.
@pytest.mark.parametrize("cutoff", CUTOFFS)
def test_poisoned_future_does_not_change_earlier_predictions(cutoff):
    clean = predictions_by_game(make_features())
    poisoned = predictions_by_game(make_features(*poison_from(cutoff)))
    earlier = clean["gameday"] <= cutoff
    assert (clean["gameday"] == cutoff).any() and (~earlier).any()
    pd.testing.assert_frame_equal(clean[earlier], poisoned.loc[clean[earlier].index], check_exact=True)
    for column in ["model_prob", "recal_prob"]:
        assert not np.allclose(clean.loc[~earlier, column], poisoned.loc[clean[~earlier].index, column])


# A two-column table of game dates for calling the guard directly.
def dated(*days: str | None) -> pd.DataFrame:
    return pd.DataFrame({"gameday": list(days)})


# Strictly earlier training dates are accepted.
def test_guard_accepts_strictly_earlier_training():
    assert_no_leakage(dated("2022-12-01", "2023-02-12"), dated("2023-09-07"))


# A later game, a same-day game and an undated game are all refused.
@pytest.mark.parametrize("bad_day", ["2023-12-01", "2023-09-07", None])
def test_guard_refuses_late_same_day_and_undated_games(bad_day):
    with pytest.raises(LeakageError):
        assert_no_leakage(dated("2022-12-01", bad_day), dated("2023-09-07"))


# A future game disguised as an old season slips into training and the backtester stops.
def test_guard_fires_inside_the_backtester():
    features = make_features()
    victim = features.index[(features["season"] == 2022) & features["elo_diff"].notna()
                            & (features["home_score"] != features["away_score"])][-1]
    features.loc[victim, "gameday"] = "2024-10-01"
    with pytest.raises(LeakageError):
        walk_forward(features)


# The recalibration path stops too when a future game sits inside its validation window.
def test_guard_fires_inside_recalibration():
    features = make_features()
    predictions = walk_forward(features)
    victim = features.index[(features["season"] == 2020) & features["elo_diff"].notna()][-1]
    features.loc[victim, "gameday"] = "2024-10-01"
    with pytest.raises(LeakageError):
        add_recalibrated(features, predictions)
