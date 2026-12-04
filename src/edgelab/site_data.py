"""Turns cached nflverse files into the list of upcoming games shown on the web page."""
import pandas as pd

from edgelab.backtest import fit_and_predict, training_games
from edgelab.elo import build_ratings
from edgelab.evaluate import market_home_probability
from edgelab.explain import explain_pick
from edgelab.features import FEATURE_COLUMNS, build_features
from edgelab.games import completed_games, normalize_team_codes
from edgelab.teams import TEAM_ABBREVIATIONS
from edgelab.upcoming import latest_form, upcoming_features

TEAM_NICKNAMES = {code: full_name.split()[-1] for full_name, code in TEAM_ABBREVIATIONS.items()}


# The unplayed games of the earliest week that still has a game on or after the given date.
def next_games(games: pd.DataFrame, as_of: str) -> pd.DataFrame:
    unplayed = games[games["home_score"].isna() & (games["gameday"] >= as_of)]
    if unplayed.empty:
        return unplayed
    first = unplayed.sort_values(["gameday", "game_id"]).iloc[0]
    same_week = (unplayed["season"] == first["season"]) & (unplayed["week"] == first["week"])
    return unplayed[same_week].sort_values(["gameday", "gametime", "game_id"])


# Model inputs for one scheduled game, using real rest days from the schedule.
def scheduled_features(game: pd.Series, ratings: dict[str, float], form: pd.DataFrame) -> dict:
    features = upcoming_features(game["home_team"], game["away_team"], ratings, form)
    if features is None:
        raise ValueError(f"No team history for {game['game_id']}")
    features["rest_diff"] = float(min(game["home_rest"], 14) - min(game["away_rest"], 14))
    return features


# The upcoming games with model inputs attached, built only from finished games.
def upcoming_table(upcoming: pd.DataFrame, finished: pd.DataFrame, stats: pd.DataFrame) -> pd.DataFrame:
    ratings, form = build_ratings(finished), latest_form(stats, finished)
    rows = [scheduled_features(game, ratings, form) for _, game in upcoming.iterrows()]
    return pd.concat([upcoming.reset_index(drop=True), pd.DataFrame(rows)], axis=1)


# Home win chance for each upcoming game from a model trained only on earlier seasons.
def predict_upcoming(games: pd.DataFrame, stats: pd.DataFrame, as_of: str) -> pd.DataFrame:
    games = normalize_team_codes(games)
    finished = completed_games(games)
    upcoming = next_games(games, as_of)
    if upcoming.empty:
        return upcoming
    table = upcoming_table(upcoming, finished, stats)
    train = training_games(build_features(finished, stats, finished), int(table["season"].iloc[0]))
    return table.assign(model_prob=fit_and_predict(train, table))


# A probability as a whole percent.
def to_percent(probability: float) -> int:
    return int(round(probability * 100))


# The numbers for one game card; market values stay empty when either price is missing.
def game_record(game: pd.Series) -> dict:
    market = market_home_probability(game["home_moneyline"], game["away_moneyline"])
    model_percent = to_percent(game["model_prob"])
    market_percent = None if market is None else to_percent(market)
    home, away = TEAM_NICKNAMES[game["home_team"]], TEAM_NICKNAMES[game["away_team"]]
    explanation = explain_pick(home, away, model_percent, market_percent, game[FEATURE_COLUMNS].to_dict())
    return {"game_id": game["game_id"], "week": int(game["week"]), "date": game["gameday"],
            "home": home, "away": away, "model_percent": model_percent, "market_percent": market_percent,
            "gap_points": None if market_percent is None else model_percent - market_percent,
            "explanation": explanation}


# One record per upcoming game, in kickoff order.
def game_records(table: pd.DataFrame) -> list[dict]:
    return [game_record(game) for _, game in table.iterrows()]
