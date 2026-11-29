"""Scoring for win probabilities: Brier score, log loss, calibration table and chart."""
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.odds_math import fair_probabilities

CLIP = 1e-6


# Average squared gap between the predicted probability and what happened (lower is better).
def brier_score(probabilities: pd.Series, outcomes: pd.Series) -> float:
    return float(np.mean((probabilities - outcomes) ** 2))


# Average penalty for confident wrong calls (lower is better).
def log_loss_score(probabilities: pd.Series, outcomes: pd.Series) -> float:
    clipped = probabilities.clip(CLIP, 1 - CLIP)
    return float(-np.mean(outcomes * np.log(clipped) + (1 - outcomes) * np.log(1 - clipped)))


# Groups predictions into equal-width bins and compares the average prediction to the real win rate.
def calibration_table(probabilities: pd.Series, outcomes: pd.Series, bins: int = 10) -> pd.DataFrame:
    edges = np.linspace(0, 1, bins + 1)
    labels = pd.cut(probabilities, edges, include_lowest=True)
    grouped = pd.DataFrame({"predicted": probabilities, "actual": outcomes}).groupby(labels, observed=True)
    table = grouped.agg(games=("actual", "size"), predicted=("predicted", "mean"), actual=("actual", "mean"))
    return table.reset_index(drop=True)


# Margin-free home win probability from the two moneylines; None if either is missing.
def market_home_probability(home_moneyline: float, away_moneyline: float) -> float | None:
    if pd.isna(home_moneyline) or pd.isna(away_moneyline):
        return None
    return fair_probabilities(home_moneyline, away_moneyline)[0]


# Adds the no-vig market probability column to a games table.
def add_market_probability(table: pd.DataFrame) -> pd.DataFrame:
    result = table.copy()
    result["market_prob"] = [
        market_home_probability(home, away) for home, away in zip(result["home_moneyline"], result["away_moneyline"])
    ]
    result["market_prob"] = result["market_prob"].astype(float)
    return result


# Draws every model's calibration curve against the perfect diagonal and saves it as a PNG.
def plot_calibration(curves: dict[str, pd.DataFrame], path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure, axis = plt.subplots(figsize=(6, 6))
    axis.plot([0, 1], [0, 1], "k--", label="perfect")
    for name, table in curves.items():
        axis.plot(table["predicted"], table["actual"], marker="o", label=name)
    axis.set_xlabel("Predicted home win probability")
    axis.set_ylabel("Actual home win rate")
    axis.set_title("Calibration on held-out seasons")
    axis.legend()
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(figure)


# Bootstrap 95% interval for the average of one number per game or per bet.
def mean_interval(values: pd.Series, draws: int = 10000, seed: int = 7) -> tuple[float, float]:
    if len(values) == 0:
        return float("nan"), float("nan")
    generator = np.random.default_rng(seed)
    numbers = np.asarray(values, dtype=float)
    means = generator.choice(numbers, (draws, len(numbers))).mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


# Per-game Brier gap between two forecasts; negative means the first one did better.
def squared_error_gap(first: pd.Series, second: pd.Series, outcomes: pd.Series) -> pd.Series:
    return (first - outcomes) ** 2 - (second - outcomes) ** 2


# Per-game log loss of one forecast, so two forecasts can be compared game by game.
def log_loss_per_game(probabilities: pd.Series, outcomes: pd.Series) -> pd.Series:
    clipped = probabilities.clip(CLIP, 1 - CLIP)
    return -(outcomes * np.log(clipped) + (1 - outcomes) * np.log(1 - clipped))


# Drops tied games and adds the 1/0 home_win column used for scoring.
def decided_games(predictions: pd.DataFrame) -> pd.DataFrame:
    table = predictions[predictions["home_score"] != predictions["away_score"]].copy()
    table["home_win"] = (table["home_score"] > table["away_score"]).astype(int)
    return table


# Brier and log loss of each probability column on one group of decided games.
def score_row(label: str, table: pd.DataFrame, columns: dict[str, str]) -> dict:
    row = {"season": label, "games": len(table)}
    for name, column in columns.items():
        row[f"{name}_brier"] = brier_score(table[column], table["home_win"])
        row[f"{name}_log_loss"] = log_loss_score(table[column], table["home_win"])
    return row


# One score row per season plus a pooled row for all seasons together.
def season_scores(predictions: pd.DataFrame, columns: dict[str, str]) -> pd.DataFrame:
    table = decided_games(predictions)
    rows = [score_row(str(season), group, columns) for season, group in table.groupby("season")]
    return pd.DataFrame(rows + [score_row("all", table, columns)])
