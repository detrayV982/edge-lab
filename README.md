# Edge Lab

NFL betting analysis for a class project. It uses paper money only and never places real bets.
It turns sportsbook odds into implied probabilities, builds its own win-probability model, and compares the two.
The market is hard to beat, so finding the model does not beat it is a valid result.

## Setup
    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
    cp .env.example .env   # then paste your free The Odds API key into .env

## Web page
    .venv/bin/python scripts/refresh_data.py       # newest nflverse files from GitHub (old copies are kept)
    .venv/bin/python scripts/build_site.py         # rebuilds docs/data.js from the cached files, no network
    open docs/index.html                           # view it locally

The page is static (plain HTML, CSS and JavaScript, no server, no key). To publish it: GitHub Settings, Pages, deploy from branch main, folder /docs.
The cached files must already include every season since 2006; on a new computer, run scripts/run_week8.py once to download them, then `git checkout reports/` to keep the saved results.

## Run
    .venv/bin/python scripts/pull_odds.py          # one live call per day at most, then cached
    .venv/bin/python scripts/compare_upcoming.py   # model vs market table
    .venv/bin/pytest                               # unit tests
    .venv/bin/python scripts/run_week8.py          # backtest and recalibration, writes reports/
    .venv/bin/python scripts/evaluate_week7.py     # week 7 held-out comparison
    .venv/bin/python scripts/compare_live.py       # upcoming games: Elo vs model vs market (may use the 1 daily odds call)

The last two and run_week8.py overwrite files in reports/. With refreshed data their numbers will differ from the ones in REPORT.md.

## Status (week 9)
Added: web page for the next games with a plain explanation of each pick, a track record section, a reading-level check, a safety scan of docs/, and show and tell notes (SHOWANDTELL.md).
Result so far: on 990 games (2023 to 2026-11-12) the model does not beat the no-vig market, and paper betting lost 5.6% to 8.0% (intervals include zero). The moneylines are not verified closing lines. Paper money only, not betting advice. See REPORT.md.
