# Show and tell, Mon Dec 7 (about 3 minutes)

## What it does (45 seconds)
Edge Lab is my NFL project. I built a model that guesses the chance the home team wins. It looks at four things: how strong each team has been, how its offense has played lately, how its defense has played lately, and how many days of rest it had.

Then I compare that guess with the betting market. I take the betting prices from a free public data set and remove the bookmaker's cut, which leaves the market's own chance. There is a web page that shows both numbers for the next games, the gap, and two plain sentences about each one.

Everything uses fake money. It never places a real bet, and it is not betting advice.

## What I found (60 seconds)
The model does not beat the market.

I tested it on 990 games from 2023 to November 12 of this season. Each season was predicted using only earlier seasons. I scored both with the Brier score, which measures how far the stated chances were from what happened. Lower is better. My model scored 0.222 and the market scored 0.211. The market was better in every season.

I also made pretend bets whenever my model liked a team clearly more than the market did. Those lost money: between 5.6 and 8.0 cents for every dollar staked. The likely range includes zero, so I cannot say exactly how bad it is, but nothing points to a profit.

So when my page shows a big gap, the best reading is that my model is probably the one that is wrong.

## What did not work (45 seconds)
My model gave some home underdogs too much of a chance. It said about 35 out of 100, and they won about 28. I tried to correct that using only earlier seasons. The miss shrank by about a quarter, but the overall scores did not improve. The market missed in a similar way on that group, and it may partly be luck.

I also wrote a test to catch the model peeking at the future. Then I planted a cheat on purpose, and my first test missed it. I had to fix the test. That taught me that a passing test means little until I have seen it fail.

Writing the explanations was harder than I expected. Simple enough sentences that still said something true took several tries, and they still sound stiff. I have not yet shown them to someone who does not bet.

## What I would try next (30 seconds)
- Give the model news the market has and it lacks, starting with a change of starting quarterback.
- Judge recent play by how good the opponents were, and count the newest games more.
- Choose any new idea using older seasons only, because I have now looked at the recent ones many times.

Honest summary: I built a careful way to test a model, and the test says the market is better than mine.
