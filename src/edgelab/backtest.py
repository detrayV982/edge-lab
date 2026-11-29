"""Walk-forward backtest: train on past seasons only, predict the next one, settle fake bets."""
from pathlib import Path

import pandas as pd

from edgelab.evaluate import add_market_probability, mean_interval
from edgelab.features import FEATURE_COLUMNS
from edgelab.ledger import (FLAT_STAKE, current_bankroll, load_ledger, place_paper_bet,
                            push_paper_bet, settle_paper_bet)
from edgelab.model import FIRST_TEST_SEASON, FIRST_TRAIN_SEASON, fit_model, labeled_games, predict_home_probability

THRESHOLDS = [0.02, 0.05, 0.08]


class LeakageError(ValueError):
    """Raised when a training game is not strictly earlier than every game being predicted."""


# Refuses to continue if any training game is dated on or after a game it will predict.
def assert_no_leakage(train: pd.DataFrame, predict: pd.DataFrame) -> None:
    train_dates, predict_dates = pd.to_datetime(train["gameday"]), pd.to_datetime(predict["gameday"])
    if train_dates.isna().any() or predict_dates.isna().any():
        raise LeakageError("A game has no date, so its order cannot be checked")
    if train_dates.max() >= predict_dates.min():
        raise LeakageError(f"Training game dated {train_dates.max().date()} is not before "
                           f"predicted game dated {predict_dates.min().date()}")


# Finished games from the training years before the given season; ties are dropped.
def training_games(features: pd.DataFrame, season: int) -> pd.DataFrame:
    labeled = labeled_games(features)
    return labeled[(labeled["season"] >= FIRST_TRAIN_SEASON) & (labeled["season"] < season)]


# Finished games of one season that have every feature; ties stay because a bet on them still happens.
def season_games(features: pd.DataFrame, season: int) -> pd.DataFrame:
    finished = features.dropna(subset=["home_score", "away_score"] + FEATURE_COLUMNS)
    return finished[finished["season"] == season]


# Checks for leakage, fits on the training games and returns home win probabilities.
def fit_and_predict(train: pd.DataFrame, predict: pd.DataFrame) -> pd.Series:
    assert_no_leakage(train, predict)
    return predict_home_probability(fit_model(train), predict)


# Predicts every test season with a model that was trained only on the seasons before it.
def walk_forward(features: pd.DataFrame, first_season: int = FIRST_TEST_SEASON) -> pd.DataFrame:
    seasons = sorted(season for season in features["season"].unique() if season >= first_season)
    results = []
    for season in seasons:
        predict = season_games(features, season)
        probability = fit_and_predict(training_games(features, season), predict)
        results.append(predict.assign(model_prob=probability))
    return add_market_probability(pd.concat(results)).dropna(subset=["market_prob"])


# Picks the side the model rates at least the threshold above the no-vig market, or no bet.
def choose_side(model_probability: float, market_probability: float, threshold: float) -> str | None:
    edge = model_probability - market_probability
    if edge >= threshold:
        return "home"
    if -edge >= threshold:
        return "away"
    return None


# Settles one fake bet from the final score; a tie is a push.
def settle_from_score(bet_id: int, side: str, home_score: float, away_score: float, path: Path) -> None:
    if home_score == away_score:
        push_paper_bet(bet_id, path)
        return
    home_won = home_score > away_score
    settle_paper_bet(bet_id, home_won == (side == "home"), path)


# Places and settles one game's fake bet; returns False only if the fake bankroll cannot cover it.
def bet_on_game(game, side: str, path: Path) -> bool:
    if current_bankroll(load_ledger(path)) < FLAT_STAKE:
        return False
    odds = game.home_moneyline if side == "home" else game.away_moneyline
    ledger = place_paper_bet(game.game_id, side, odds, FLAT_STAKE, path)
    settle_from_score(int(ledger["bet_id"].iloc[-1]), side, game.home_score, game.away_score, path)
    return True


# Runs one threshold over all predictions in date order, writing a fresh paper ledger.
def run_paper_bets(predictions: pd.DataFrame, threshold: float, path: Path) -> tuple[pd.DataFrame, int]:
    path.unlink(missing_ok=True)
    skipped = 0
    for game in predictions.sort_values(["gameday", "game_id"]).itertuples():
        side = choose_side(game.model_prob, game.market_prob, threshold)
        if side is not None and not bet_on_game(game, side, path):
            skipped += 1
    return load_ledger(path), skipped


# Paper results for one ledger: counts, profit, return on money staked and its bootstrap 95% interval.
def roi_summary(ledger: pd.DataFrame) -> dict:
    returns = (ledger["profit"].astype(float) / ledger["stake"].astype(float))
    low, high = mean_interval(returns)
    staked = float(ledger["stake"].sum())
    profit = float(ledger["profit"].sum())
    return {"bets": len(ledger), "won": int((ledger["status"] == "won").sum()),
            "lost": int((ledger["status"] == "lost").sum()), "push": int((ledger["status"] == "push").sum()),
            "staked": staked, "profit": profit, "roi": profit / staked if staked else float("nan"),
            "roi_low": low, "roi_high": high}
