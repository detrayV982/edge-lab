"""Platt recalibration fit only on seasons before the one being predicted."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from edgelab.backtest import assert_no_leakage, fit_and_predict, season_games, training_games
from edgelab.evaluate import decided_games

VALIDATION_SEASONS = 5  # how many earlier seasons teach the correction (fixed before looking at results)
CLIP = 1e-6


# Turns probabilities into log-odds, the scale the correction is fit on.
def log_odds(probabilities: pd.Series) -> np.ndarray:
    clipped = np.clip(np.asarray(probabilities, dtype=float), CLIP, 1 - CLIP)
    return np.log(clipped / (1 - clipped)).reshape(-1, 1)


# Learns a shift and a stretch of the log-odds that best match what actually happened.
def fit_recalibrator(probabilities: pd.Series, outcomes: pd.Series) -> LogisticRegression:
    return LogisticRegression(C=np.inf).fit(log_odds(probabilities), outcomes)


# Applies a fitted correction to new probabilities.
def apply_recalibrator(recalibrator: LogisticRegression, probabilities: pd.Series) -> pd.Series:
    corrected = recalibrator.predict_proba(log_odds(probabilities))[:, 1]
    return pd.Series(corrected, index=probabilities.index)


# Honest past predictions: each validation season is predicted by a model trained only on seasons before it.
def validation_predictions(features: pd.DataFrame, test_season: int) -> pd.DataFrame:
    results = []
    for season in range(test_season - VALIDATION_SEASONS, test_season):
        games = season_games(features, season)
        probability = fit_and_predict(training_games(features, season), games)
        results.append(games.assign(model_prob=probability))
    return decided_games(pd.concat(results))


# Corrects one test season using only the validation window that ends before it starts.
def recalibrate_season(features: pd.DataFrame, season_predictions: pd.DataFrame, season: int) -> pd.DataFrame:
    validation = validation_predictions(features, season)
    assert_no_leakage(validation, season_predictions)
    recalibrator = fit_recalibrator(validation["model_prob"], validation["home_win"])
    corrected = apply_recalibrator(recalibrator, season_predictions["model_prob"])
    return season_predictions.assign(
        recal_prob=corrected, recal_shift=float(recalibrator.intercept_[0]),
        recal_stretch=float(recalibrator.coef_[0][0]))


# Adds the recalibrated probability to every walk-forward prediction.
def add_recalibrated(features: pd.DataFrame, predictions: pd.DataFrame) -> pd.DataFrame:
    parts = [recalibrate_season(features, group, season) for season, group in predictions.groupby("season")]
    return pd.concat(parts)
