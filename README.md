# Edge Lab

NFL betting analysis for a class project. It uses paper money only and never places real bets.
It turns sportsbook odds into implied probabilities, builds its own win-probability model, and compares the two.
The market is hard to beat, so finding the model does not beat it is a valid result.

## Setup
    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
    cp .env.example .env   # then paste your free The Odds API key into .env

## Run
    .venv/bin/python scripts/pull_odds.py          # one live call per day at most, then cached
    .venv/bin/python scripts/compare_upcoming.py   # model vs market table
    .venv/bin/pytest                               # unit tests

## Status (week 8)
Added: walk-forward backtester (train on past seasons only), data-leakage guard, season-by-season scoring, paper ROI with bootstrap intervals, and recalibration fit on earlier seasons.
Result: on 990 games (2023 to 2026) the model does not beat the no-vig market, and paper betting loses 5.6% to 8.0% at thresholds 0.02, 0.05 and 0.08 (intervals include zero). Recalibration did not improve Brier or log loss. The moneylines are not verified closing lines. See REPORT.md.

    .venv/bin/python scripts/run_week8.py          # backtest and recalibration from cached data, writes reports/
    .venv/bin/python scripts/evaluate_week7.py     # week 7 held-out comparison
    .venv/bin/python scripts/compare_live.py       # upcoming games: Elo vs model vs market (may use the 1 daily odds call)
