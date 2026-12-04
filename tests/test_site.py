"""Tests for the upcoming-games data behind the web page. Uses the made-up league only."""
import numpy as np

from edgelab import site_data
from edgelab.features import FEATURE_COLUMNS, build_features
from synthetic_league import make_games, make_stats

AS_OF = "2025-10-01"


# The made-up league with every game on or after the cutoff turned into an unplayed one.
def unplayed_league():
    games = make_games().assign(gametime="13:00")
    stats = make_stats(games)
    later = games["gameday"] >= AS_OF
    games.loc[later, ["home_score", "away_score"]] = np.nan
    stats = stats[~stats["game_id"].isin(games.loc[later, "game_id"])]
    names = {"AAA": "BUF", "BBB": "MIA", "CCC": "NE", "DDD": "NYJ", "EEE": "GB", "FFF": "CHI"}
    games = games.replace({"home_team": names, "away_team": names})
    return games, stats.replace({"team": names, "opponent_team": names})


# Only the earliest unplayed week is shown.
def test_next_games_returns_only_the_next_week():
    games, _ = unplayed_league()
    upcoming = site_data.next_games(games, AS_OF)
    assert len(upcoming) == 3
    assert upcoming["week"].nunique() == 1
    assert upcoming["gameday"].min() >= AS_OF


# Upcoming inputs match what the training feature builder produces for the same game.
def test_upcoming_inputs_match_the_training_features():
    games, stats = unplayed_league()
    table = site_data.predict_upcoming(games, stats, AS_OF)
    finished = games.dropna(subset=["home_score"])
    full = build_features(games, stats, finished).set_index("game_id")
    first = table.iloc[0]
    assert first["rest_diff"] == full.loc[first["game_id"], "rest_diff"]
    assert table["model_prob"].between(0, 1).all()
    assert not table[FEATURE_COLUMNS].isna().any().any()


# A game without prices shows the model alone.
def test_missing_moneyline_shows_the_model_only():
    games, stats = unplayed_league()
    games["home_moneyline"] = games["home_moneyline"].astype(float)
    games.loc[games["gameday"] >= AS_OF, "home_moneyline"] = np.nan
    record = site_data.game_records(site_data.predict_upcoming(games, stats, AS_OF))[0]
    assert record["market_percent"] is None and record["gap_points"] is None
    assert 0 <= record["model_percent"] <= 100


# With both prices, the market chance has the margin removed and the gap is model minus market.
def test_market_chance_has_margin_removed():
    games, stats = unplayed_league()
    record = site_data.game_records(site_data.predict_upcoming(games, stats, AS_OF))[0]
    assert record["market_percent"] == 54  # -130 against +110 once the margin is removed
    assert record["gap_points"] == record["model_percent"] - 54


# No future games means an empty list, not a crash.
def test_no_upcoming_games_gives_an_empty_list():
    games, stats = unplayed_league()
    assert site_data.game_records(site_data.predict_upcoming(games, stats, "2099-01-01")) == []
