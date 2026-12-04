# Edge Lab Plan

Active week: 9

Edge Lab is an NFL betting analysis tool. It never places real bets or touches real money. Paper bets use fake money only.
Goal: compare my own win-probability model to the market. Finding that the model does not beat the market is a valid result and gets reported honestly.

## Week 6 (due Sun Nov 15): scaffold and first slice
- [DONE] Repo layout, venv, .gitignore, .env.example
- [DONE] CLAUDE.md, PLAN.md (all five weeks), LOG.md
- [DONE] Odds pull script with on-disk cache (scripts/pull_odds.py) -- code and cache logic tested; live pull BLOCKED until the API key is in .env
- [DONE] American odds to implied probability, and margin removal (src/edgelab/odds_math.py)
- [DONE] Baseline model: home field plus Elo (src/edgelab/elo.py)
- [DONE] Model vs market table (scripts/compare_upcoming.py), tested on a made-up sample event; needs the live pull to show real numbers
- [DONE] Unit tests and README

## Week 7: data and model
- [DONE] Real stats pipeline from nflverse
- [DONE] Better model than plain Elo
- [DONE] Time-based train/test split
- [DONE] Calibration curve
- [DONE] Paper-bet ledger (fake money)
- [DONE] Added (instructor request): first real model-vs-market comparison on held-out seasons, using moneylines in nflverse_games.csv as the market; Brier, log loss, calibration side by side; optional cached live pull if a key exists

## Week 8: backtest (light scope, Thanksgiving week)
- [DONE] Walk-forward backtester (src/edgelab/backtest.py), flat fake stake, thresholds 0.02, 0.05, 0.08
- [DONE] Data-leakage guard, with poisoned-future-row tests
- [DONE] Compare to the closing line: Brier and log loss by season, paper ROI after vig with bootstrap 95% interval
- [DONE] Added (instructor question: what will you try to close the gap?): recalibration fit only on earlier seasons, then re-score
- [DONE] Docs: README, REPORT.md, reports/

## Week 9 (due Sun Dec 6): UI and show and tell
- [DONE] Simple web UI (static page in docs/, built by scripts/build_site.py from cached data)
- [DONE] Plain-language explanation for each pick (src/edgelab/explain.py), with jargon and reading-level tests
- [DONE] Track record section on the site (model vs market scores and week 8 paper ROI)
- [DONE] Added (instructor request): note how the explanation reads to someone who does not bet (LOG.md)
- [DONE] Deploy (first week this is allowed): docs/ pushed to main for GitHub Pages; switching Pages on is done by hand and is still to do
- [DONE] Prep show and tell for Mon Dec 7 (SHOWANDTELL.md)
- [DONE] README and REPORT.md

## Week 10 (final due Sun Dec 13): polish
- [ ] Polish
- [ ] Honest final analysis
- [ ] Final README
