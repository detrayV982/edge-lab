"""Tests for the plain-language explanations and the reading-level check."""
import itertools
import re

import pytest

from edgelab.explain import LEAD_NEEDED, explain_pick
from edgelab.readability import count_syllables, flesch_kincaid_grade, split_sentences
from edgelab.site_data import TEAM_NICKNAMES

JARGON = re.compile(r"\b(brier|vig|vigorish|epa|elo|money ?lines?|logit|logistic)\b", re.IGNORECASE)
BET_ADVICE = re.compile(r"\b(bet|bets|wager|you should|should take|back the|lock)\b", re.IGNORECASE)


# Model inputs where the home side leads, trails or is level on each of the four things.
def feature_cases() -> list[dict]:
    choices = [[2 * lead, -2 * lead, 0.0] for lead in LEAD_NEEDED.values()]
    return [dict(zip(LEAD_NEEDED, values)) for values in itertools.product(*choices)]


# Every shape of explanation: each lead pattern, either side picked, market above, below, equal or missing.
def every_explanation() -> list[str]:
    longest = sorted(TEAM_NICKNAMES.values(), key=len)[-3:] + ["49ers", "Eagles"]
    cases = itertools.product(longest, feature_cases(), [73, 27, 50], [88, 12, 73, 60, 40, None])
    return [explain_pick(team, team, percent, market, features) for team, features, percent, market in cases]


@pytest.fixture(scope="module")
def explanations() -> list[str]:
    return every_explanation()


# Two sentences, every time.
def test_every_explanation_is_two_sentences(explanations):
    assert all(len(split_sentences(text)) == 2 for text in explanations)


# None of the banned terms appear.
def test_no_jargon(explanations):
    assert not [text for text in explanations if JARGON.search(text)]


# Nothing reads as advice to bet; "betting market" and "betting line" are only names.
def test_never_tells_anyone_to_bet(explanations):
    assert not [text for text in explanations if BET_ADVICE.search(text)]


# Every explanation reads at grade 8 or lower.
def test_reading_grade_is_eight_or_lower(explanations):
    assert max(flesch_kincaid_grade(text) for text in explanations) <= 8.0


# Every explanation admits the model's record and mentions all four things it looks at.
def test_says_the_record_and_all_four_factors(explanations):
    for text in explanations:
        assert "beat our model each season we tested" in text
        assert all(word in text for word in ["team strength", "offense", "defense", "rest"])


# An away pick is described from the away team's side, market included.
def test_away_pick_flips_the_market_and_leads():
    features = {"elo_diff": -100.0, "offense_diff": -0.1, "defense_diff": 0.1, "rest_diff": 0.0}
    text = explain_pick("Browns", "Bengals", 37, 25, features)
    assert text.startswith("Our model picks the Bengals, with a lead in team strength and recent offense, ")
    assert "not rest or recent defense." in text
    assert "The betting market likes them more" in text


# Each way the market can differ gets its own wording.
@pytest.mark.parametrize("market,wording", [(66, "likes them more"), (53, "likes them less"),
                                            (45, "picks the other team"), (59, "close to our view")])
def test_market_difference_wording(market, wording):
    assert wording in explain_pick("Browns", "Bengals", 60, market, dict.fromkeys(LEAD_NEEDED, 0.0))


# A missing line is stated plainly.
def test_missing_line_is_stated():
    text = explain_pick("Browns", "Bengals", 55, None, dict.fromkeys(LEAD_NEEDED, 0.0))
    assert "We have no betting line yet" in text
    assert "as the home team" in text


# The syllable estimate is right on the words these sentences lean on.
@pytest.mark.parametrize("word,syllables", [("offense", 2), ("defense", 2), ("strength", 1), ("recent", 2),
                                            ("model", 2), ("season", 2), ("every", 3), ("63%", 5)])
def test_syllable_estimate(word, syllables):
    assert count_syllables(word) == syllables


# The formula on a hand-worked case: 6 one-syllable words in 2 sentences.
def test_grade_formula_by_hand():
    assert flesch_kincaid_grade("The cat sat. The dog ran.") == pytest.approx(0.39 * 3 + 11.8 - 15.59)
