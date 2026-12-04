# Change log (week 7)
- 2026-11-18 09:36:58 branch week-7 created; pip install matplotlib; requirements.txt updated; PLAN.md active week 7; LOG.md updated. Result: ok.
- 2026-11-18 09:38:21 steps 1-2: team_stats.py, features.py, elo_history, normalize_team_codes, tests/test_features.py. Cause found: old codes OAK/SD/STL caused 9.4% NaN features; fixed by normalizing. 26 pass.
- 2026-11-18 09:40:07 steps 3-6 built: model.py, evaluate.py, ledger.py, scripts/evaluate_week7.py; 38 tests pass. Held-out 2023-2026 (990 games): model brier .2219 ll .6336, elo .2267/.6448, market .2109/.6098. Model does not beat market.
- 2026-11-18 09:40:14 Mistake: stats CSVs in data/raw were committed locally (unpushed). Fixed by soft reset of that one unpushed commit, ignoring data/raw/*.csv, recommitting. Never pushed.
- 2026-11-18 09:41:14 steps 7-8: compare_live.py, upcoming.py, tests (41 pass), docs, REPORT.md. Live pull ok (29 games, 499 left).

# Change log (week 8)
- 2026-11-29 12:56:58 branch week-8 created from main (0b65868); plans updated. Baseline 41 pass.
- 2026-11-29 12:58:05 step 1: backtest.py, push_paper_bet, synthetic league, 4 backtest tests. 45 pass.
- 2026-11-29 12:58:42 step 2: leakage guard and poison tests. First poison test missed an injected leak (removed shift) because it never poisoned the predicted game itself; fixed to poison on-or-after the cutoff, now fails under that injected leak. 53 pass.
- 2026-11-29 12:59:01 step 3: season scores, ROI intervals, run_week8.py; ledgers cross-checked against the games file. Moneyline columns re-checked in the nflreadr dictionary and nfldata DATASETS.md: no timing or closing statement. 57 pass.
- 2026-11-29 12:59:50 step 4: recalibrate.py (Platt, 5 prior seasons), report script, 3 new tests. Result: Brier and log loss effectively unchanged; bin gap smaller. Found that the week 7 claim about the market curve was wrong (market 0.3-0.4 bin: 0.352 predicted, 0.282 actual). 60 pass.
- 2026-11-29 13:00:55 step 5: README, REPORT.md, LOG.md, PLAN.md, week-8.md. Cold start in a fresh shell: 60 pass, run_week8.py reproduces results (only ledger timestamps differ).

# Change log (week 9)
- 2026-12-04 10:31 branch week-9 created from main (fe2f4bf); plans updated. Baseline 60 pass.
- 2026-12-04 step 1: refreshed nflverse games and 2026 stats from GitHub (results through 2026-12-03; dated copies of the old files kept in data/raw). site_data.py, build_site.py, docs/, 5 tests. 65 pass.
- 2026-12-04 step 2: explain.py, readability.py, tests. Reading check failed on drafts at grade 12.0, 9.6, 9.1 and 8.2 (worst case over all sentence shapes); one draft also produced 3 sentences. Final wording drops the percentages (shown on the card) and tops out at 7.6. This was more than 3 tries; the grade formula and limit were not changed. 85 pass.
- 2026-12-04 step 3: track_record.py reads the saved week 8 reports and stops the build if they stop supporting the claims; site section; 4 tests. 89 pass.
- 2026-12-04 step 4: LOG.md entry from own check; states no non-bettor has read it; TODO left for the user.
- 2026-12-04 step 5: site_safety.py and tests scanning docs/; week-9 pushed. 102 pass.
- 2026-12-04 step 6: SHOWANDTELL.md.
- 2026-12-04 step 7: README, REPORT.md, week-9.md, refresh_data.py (run once, same data.js). Cold start: 102 pass, docs unchanged. evaluate_week7.py was also run and rewrote two week 7 report files with newer data; both restored from git.
- 2026-12-04 10:37 week-9 fast-forwarded into main and pushed.
