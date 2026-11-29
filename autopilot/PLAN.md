# Edge Lab week 8 autopilot plan
Re-read this file and PLAN.md after every compaction.

## Where things stand
- Started 2026-11-29 12:56 PST. Time cap 3 hours (stop by 15:56).
- Base commit on main: 0b65868 (equal to origin/main after a fetch). Work branch: week-8.
- Baseline before any change: 41 of 41 tests pass.
- data/raw holds nflverse_games.csv and team stats 2006 to 2026. No new data downloads needed.

## Done means
Every week 8 step in PLAN.md DONE, all tests pass (weeks 6 and 7 included), REPORT.md has pass or fail per week 8 test plus a short honest "Card 5 progress" paragraph, work on GitHub.
A step that still fails after 3 attempts is undone and explained in REPORT.md, and then counts as done.

## Approved
Branch week-8 from main; commit after each tested step; git push -u origin week-8; after all tests pass, ff-merge into main and git push origin main. Existing .venv and data/raw cache; any download only from github.com or raw.githubusercontent.com. Local git identity only.

## Off limits
Reading, printing or committing .env or keys; sportsbook accounts; real money or bets; paid APIs; scraping; deploying; force-push; deleting history; anything outside ~/edge-lab; live odds calls; week 9 work; anything not named in the goal.

## Choices fixed before seeing any week 8 result
- Walk-forward: for test season S (2023 on), train on seasons 2007 to S-1.
- Bet the side whose model probability is at least the threshold above the no-vig market probability. Stake 10 fake dollars. Ties are pushes. One ledger per threshold, starting at 1000 fake dollars, settled in date order.
- Bootstrap: resample bets, 10000 draws, fixed seed.
- Recalibration: Platt scaling (logistic fit on the model's log-odds). Window: the 5 seasons before S, each predicted by a model trained only on seasons before it. No other method or window gets tried.

## Steps
1. Backtester and ledger settlement.
2. Leakage guard and poison tests.
3. Season-by-season scores, ROI intervals, moneyline column check.
4. Recalibration and re-score.
5. Docs, REPORT.md, reports/, push, merge.

## Status
Steps 1 to 5 done. 60 of 60 tests pass, cold start included.

## Goal message
The /goal message pasted on 2026-11-29 (week 8).
