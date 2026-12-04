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

## 2026-12-04 (Fri), Week 9
- Instructor feedback: Chris asked me to note how the explanation reads to someone who does not bet.
- No real non-bettor has read it yet. Everything below is Claude's own check (Claude wrote the code and the sentences), so it is not independent.
- TODO for me: show one person who does not bet and record what they said.

### Own check of the 13 explanations on the page (week 13 games)
- Reading grade (Flesch-Kincaid, computed in src/edgelab/readability.py with estimated syllables): 6.3 to 7.4, average 6.9. Each is 2 sentences, 32 to 35 words.
- Banned jargon (Brier, vig, EPA, Elo, moneyline, logit) found in the explanations: 0.
- Words that are not banned but may still trip up a non-bettor: "betting market", "our model", "lead", "team strength", "rest" (it means days off since the last game), "recent offense", "recent defense", "season we tested".
- The track record section does use "Brier score" and "log loss", with one line saying what they measure. I expect a non-bettor to skip that table.

Example sentences:
- "Our model picks the Bengals, with a lead in team strength and recent offense, not rest or recent defense. The betting market likes them more, and it beat our model each season we tested."
- "Our model picks the Bears, with a lead in rest, not team strength, recent offense or recent defense. The betting market likes them more, and it beat our model each season we tested."
- "Our model picks the Steelers, with a lead in rest and recent defense, not team strength or recent offense. The betting market picks the other team, and it beat our model each season we tested."

What reads badly to me:
- "Picks" could sound like a tip. It only means the team the model rates higher.
- "A lead in rest" is odd English, and "not rest or recent defense" takes a second read.
- The Bears sentence is confusing: their only lead is rest, yet the model picks them. It does not say that playing at home is why.
- "It beat our model" is vague: it means the market's chances were closer to what happened, not that it won a game.
- The second sentence is nearly the same on every card, so a reader may stop reading it, which is the honest part.
- The percentages are only in the boxes above the text, not in the sentences. With them in, the text read at grade 10 to 12.
- A good grade level only means short words and sentences. It does not show that anyone understands it.
