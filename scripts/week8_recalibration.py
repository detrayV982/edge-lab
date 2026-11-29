"""Step 4 report: does recalibrating on earlier seasons improve the held-out scores?"""
from pathlib import Path

import pandas as pd

from edgelab.evaluate import (calibration_table, decided_games, log_loss_per_game, mean_interval,
                              plot_calibration, season_scores, squared_error_gap)

SOURCES = {"model": "model_prob", "recalibrated": "recal_prob", "market": "market_prob"}
BIN_LOW, BIN_HIGH = 0.3, 0.4


# Change in each score (recalibrated minus raw) with its bootstrap interval; negative is better.
def change_lines(table: pd.DataFrame) -> list[str]:
    brier = squared_error_gap(table["recal_prob"], table["model_prob"], table["home_win"])
    loss = (log_loss_per_game(table["recal_prob"], table["home_win"])
            - log_loss_per_game(table["model_prob"], table["home_win"]))
    lines = []
    for name, change in [("Brier", brier), ("log loss", loss)]:
        low, high = mean_interval(change)
        lines.append(f"{name} change, recalibrated minus raw: {change.mean():+.5f}, "
                     f"95% interval {low:+.5f} to {high:+.5f}")
    return lines


# Predicted rate, real rate and gap for one set of games.
def bin_row(label: str, probabilities: pd.Series, outcomes: pd.Series) -> dict:
    low, high = mean_interval(outcomes)
    return {"view": label, "games": len(outcomes), "predicted": probabilities.mean(), "actual": outcomes.mean(),
            "gap": probabilities.mean() - outcomes.mean(), "actual_low": low, "actual_high": high}


# Games whose probability falls in the 0.3 to 0.4 calibration bin.
def in_bin(table: pd.DataFrame, column: str) -> pd.DataFrame:
    return table[(table[column] > BIN_LOW) & (table[column] <= BIN_HIGH)]


# The problem bin before and after, both as each forecast bins it and on the same original games.
def bin_table(table: pd.DataFrame) -> pd.DataFrame:
    raw, corrected = in_bin(table, "model_prob"), in_bin(table, "recal_prob")
    return pd.DataFrame([
        bin_row("raw model, its own 0.3-0.4 bin", raw["model_prob"], raw["home_win"]),
        bin_row("recalibrated, its own 0.3-0.4 bin", corrected["recal_prob"], corrected["home_win"]),
        bin_row("recalibrated, same games as raw bin", raw["recal_prob"], raw["home_win"]),
    ])


# Prints and saves the recalibration tables and the three-curve calibration chart.
def report_recalibration(predictions: pd.DataFrame, folder: Path) -> None:
    table = decided_games(predictions)
    scores = season_scores(predictions, SOURCES)
    bins = bin_table(table)
    curves = {name: calibration_table(table[column], table["home_win"]) for name, column in SOURCES.items()}
    scores.to_csv(folder / "week8_recalibration_scores.csv", index=False)
    bins.to_csv(folder / "week8_recalibration_bin.csv", index=False)
    pd.concat(curves, names=["source", "bin"]).to_csv(folder / "week8_calibration_bins.csv")
    plot_calibration(curves, folder / "week8_calibration.png")
    print(scores.round(4).to_string(index=False))
    print("\n".join(change_lines(table)))
    print(bins.round(4).to_string(index=False))
    print(predictions.groupby("season")[["recal_shift", "recal_stretch"]].first().round(4).to_string())
    print(f"mean home win: actual {table.home_win.mean():.4f}, raw {table.model_prob.mean():.4f}, "
          f"recalibrated {table.recal_prob.mean():.4f}")
    print(pd.concat(curves, names=["source", "bin"]).round(3).to_string())
