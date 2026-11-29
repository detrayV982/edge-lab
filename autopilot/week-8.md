# Autopilot log: week 8
Goal: every week-8 step in PLAN.md DONE, all tests pass, REPORT.md has pass or fail per test, pushed and merged. Time cap 3 hours.
Changes: walk-forward backtester, leakage guard and poison tests, season scores, paper ROI intervals, recalibration, docs. Details in autopilot/change_log.md.
Result: model does not beat the market (Brier 0.2220 vs 0.2109). Paper ROI -5.6% to -8.0%, intervals include zero. Recalibration did not improve scores.
To undo week 8 without rewriting history: git revert 0b65868..<week 8 tip>. Do not run restore.sh (week 7 script, resets to before week 7).
Next goal message (week 9): /autopilot resume 9
