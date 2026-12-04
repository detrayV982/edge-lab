"""Reads the saved week 8 results for the track record shown on the web page."""
from pathlib import Path

import pandas as pd

SCORES_FILE = "week8_season_scores.csv"
BETS_FILE = "week8_backtest.csv"
PERIOD = "2023 season to November 12, 2026"  # the cached results the week 8 run used
VERDICT = "The model does not beat the market, and paper betting with it lost money."


# Stops the build if the saved numbers no longer support what the page and explanations claim.
def check_claims(scores: pd.DataFrame, bets: pd.DataFrame) -> None:
    for score in ["brier", "log_loss"]:
        if not (scores[f"model_{score}"] > scores[f"market_{score}"]).all():
            raise ValueError(f"The model no longer trails the market on {score} in every season")
    if not (bets["profit"] < 0).all():
        raise ValueError("Paper betting no longer lost money at every threshold")


# The pooled model and market scores, rounded for display.
def score_rows(scores: pd.DataFrame) -> list[dict]:
    pooled = scores[scores["season"] == "all"].iloc[0]
    return [{"name": name, "model": f"{pooled[f'model_{key}']:.4f}", "market": f"{pooled[f'market_{key}']:.4f}"}
            for name, key in [("Brier score", "brier"), ("Log loss", "log_loss")]]


# One paper betting row per threshold, in percent.
def bet_rows(bets: pd.DataFrame) -> list[dict]:
    return [{"edge_points": int(round(row.threshold * 100)), "bets": int(row.bets),
             "roi": f"{row.roi:+.1%}", "interval": f"{row.roi_low:+.1%} to {row.roi_high:+.1%}"}
            for row in bets.itertuples()]


# Everything the track record section shows.
def load_track_record(report_folder: Path) -> dict:
    scores = pd.read_csv(report_folder / SCORES_FILE, dtype={"season": str})
    bets = pd.read_csv(report_folder / BETS_FILE, dtype={"season": str})
    pooled_bets = bets[bets["season"] == "all"]
    check_claims(scores, pooled_bets)
    games = int(scores.loc[scores["season"] == "all", "games"].iloc[0])
    return {"verdict": VERDICT, "period": PERIOD, "games": games,
            "scores": score_rows(scores), "bets": bet_rows(pooled_bets)}
