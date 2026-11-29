"""Runs the week 8 walk-forward backtest from cached data and saves the tables, ledgers and charts."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd

from edgelab.backtest import THRESHOLDS, roi_summary, run_paper_bets, walk_forward
from edgelab.evaluate import decided_games, mean_interval, season_scores, squared_error_gap
from edgelab.features import build_features
from edgelab.games import completed_games, load_games
from edgelab.recalibrate import add_recalibrated
from edgelab.team_stats import load_team_stats
from week8_recalibration import report_recalibration

REPORT_FOLDER = Path("reports")


# Pre-game features for every finished game, ties included.
def load_features() -> pd.DataFrame:
    finished = completed_games(load_games())
    stats = load_team_stats(2006, int(finished["season"].max()))
    return build_features(finished, stats, finished)


# Runs every threshold, once per season and once pooled, from one ledger per threshold.
def backtest_table(predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    season_of_game = predictions.set_index("game_id")["season"]
    for threshold in THRESHOLDS:
        path = REPORT_FOLDER / f"backtest_ledger_{threshold:.2f}.csv"
        ledger, skipped = run_paper_bets(predictions, threshold, path)
        for season, group in ledger.groupby(ledger["game_id"].map(season_of_game)):
            rows.append({"threshold": threshold, "season": str(season), **roi_summary(group), "skipped": 0})
        rows.append({"threshold": threshold, "season": "all", **roi_summary(ledger), "skipped": skipped})
    return pd.DataFrame(rows)


# Text line giving the average Brier gap between two columns and its bootstrap interval.
def gap_line(predictions: pd.DataFrame, first: str, second: str) -> str:
    table = decided_games(predictions)
    gap = squared_error_gap(table[first], table[second], table["home_win"])
    low, high = mean_interval(gap)
    return f"Brier {first} minus {second}: {gap.mean():+.4f}, 95% interval {low:+.4f} to {high:+.4f}"


# Prints and saves the step 1 and step 3 results.
def report_backtest(predictions: pd.DataFrame) -> None:
    scores = season_scores(predictions, {"model": "model_prob", "market": "market_prob"})
    bets = backtest_table(predictions)
    scores.to_csv(REPORT_FOLDER / "week8_season_scores.csv", index=False)
    bets.to_csv(REPORT_FOLDER / "week8_backtest.csv", index=False)
    print(f"predicted games {len(predictions)}, decided {len(decided_games(predictions))}")
    print(scores.round(4).to_string(index=False))
    print(gap_line(predictions, "model_prob", "market_prob"))
    print(bets.round(4).to_string(index=False))


# Runs the walk-forward predictions and every week 8 report.
def main() -> None:
    REPORT_FOLDER.mkdir(exist_ok=True)
    features = load_features()
    predictions = walk_forward(features)
    report_backtest(predictions)
    report_recalibration(add_recalibrated(features, predictions), REPORT_FOLDER)


if __name__ == "__main__":
    main()
