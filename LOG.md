# Log

## 2026-11-13 (Fri), Week 6
- Built the scaffold, odds math, Elo baseline, cached odds script, comparison table, tests, README.
- Interview answers that changed the plan:
  - No Odds API key yet, so the live odds pull is blocked this week. Everything is tested against a made-up sample response, and the cache logic is tested with no network.
  - No GitHub origin yet, so the week-6 branch is committed locally and not pushed.
- Interview answers that did not change the plan: NFL confirmed; default python3 (3.11); live odds calls capped at 1 per day, all responses cached to data/raw/.
- nflverse games.csv downloaded once (read-only) and used to build Elo ratings; top team by rating sanity-checked (BUF).
- GitHub repo was created on Nov 13. Week 6 was pushed and merged to main on Nov 15.

## 2026-11-18 (Wed), Week 7
- Instructor feedback: do a first real model-versus-market comparison now, not later. Run it on held-out seasons with the moneylines in nflverse_games.csv as the market, report Brier score, log loss and calibration for both, and say plainly if the model does not beat the market.
- Added that as a week 7 step in PLAN.md. Also confirm in REPORT.md whether those moneylines are closing lines.
- Choices made without asking: logistic regression on pre-game features; train through 2022, test 2023 onward; CSV ledger with a fake bankroll.

## 2026-11-29 (Sun), Week 8
- Instructor feedback: asked what I will try to close the gap to the market, starting with the home-team overconfidence in the calibration curve (the 0.3 to 0.4 bin predicts 0.35 but home teams won 0.28).
- Added a recalibration step to PLAN.md. Method and window were committed before any week 8 result.
- Result: Brier and log loss did not improve. The bin gap on the same games went from 0.068 to 0.050. The market has a similar miss in that bin, so my week 7 claim about the market curve was wrong; corrected in REPORT.md.
- Built the walk-forward backtester and leakage guard. Paper betting lost money at every threshold.
- An injected leak got past my first poison test; fixed the test.

### What I will try next
These are ideas, none built or tested yet:
- Add information the market has and the model lacks, starting with starting-quarterback changes (the games file may have what is needed).
- Opponent-adjusted EPA, and form that weights recent games more instead of a flat 8-game window.
- Choose any new feature on seasons before 2023, because the 2023 to 2026 test games have now been looked at several times.
