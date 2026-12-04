# Edge Lab week 9 autopilot plan
Re-read this file and PLAN.md after every compaction.

## Where things stand
- Started 2026-12-04 10:31 PST. Time cap 3 hours (stop by 13:31).
- Base commit on main: fe2f4bf (equal to origin/main after a fetch). Work branch: week-9.
- Baseline before any change: 60 of 60 tests pass.
- data/raw held nflverse files through 2026-11-12; week 9 refreshes games and 2026 team stats from GitHub, keeping dated copies of the old files.

## Done means
Every week 9 step in PLAN.md DONE, all tests pass (the 60 from weeks 6 to 8 included), REPORT.md has pass or fail per week 9 test plus a short honest "Card 5 progress" paragraph, work on GitHub.
A step that still fails after 3 attempts is undone and explained in REPORT.md, and then counts as done.

## Approved
Branch week-9 from main; commit after each tested step; git push -u origin week-9; after all tests pass, ff-merge into main and git push origin main. Existing .venv and data/raw cache. Downloads only from github.com or raw.githubusercontent.com. Local git identity only. Deploy only as GitHub Pages from docs/ on main (the user switches Pages on).

## Off limits
Reading, printing or committing .env or keys; sportsbook accounts; real money or bets; paid APIs; scraping; live Odds API calls or publishing its data; any other host, account or paid service; force-push; deleting history; anything outside ~/edge-lab; week 10 work.

## Steps
1. Static site in docs/ and scripts/build_site.py.
2. Explanations (src/edgelab/explain.py) with tests.
3. Track record section.
4. LOG.md instructor entry.
5. docs/ safety test, push (deploy).
6. SHOWANDTELL.md.
7. README, REPORT.md, merge.

## Status
Steps 1 to 4 done; docs/ safety test written (102 tests pass); week-9 pushed. Steps 1 to 7 done, merged into main and pushed. 102 of 102 tests pass. Goal complete. Pages goes live only after the merge to main and the user's setting. Reading check needed several wording passes; say so in REPORT.md.

## Goal message
The /goal message pasted on 2026-12-04 (week 9).
