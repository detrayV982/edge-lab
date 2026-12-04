"""Writes a two-sentence plain-English explanation of one pick. The pick is the team the model rates higher."""

# Smallest gap, for each model input, that counts as one team being ahead (smaller gaps read as no lead).
LEAD_NEEDED = {"elo_diff": 25.0, "offense_diff": 0.02, "defense_diff": 0.02, "rest_diff": 0.5}
FACTOR_NAMES = {"elo_diff": "team strength", "rest_diff": "rest",
                "offense_diff": "recent offense", "defense_diff": "recent defense"}
RECORD = "beat our model each season we tested."
CLOSE_POINTS = 2  # a market chance within this many points of the model counts as about the same


# Splits the four things the model looks at into those where the picked team leads and the rest.
def split_factors(features: dict, picked_home: bool) -> tuple[list[str], list[str]]:
    direction = 1 if picked_home else -1
    ahead, not_ahead = [], []
    for column, name in FACTOR_NAMES.items():
        leads = direction * features[column] > LEAD_NEEDED[column]
        (ahead if leads else not_ahead).append(name)
    return ahead, not_ahead


# Joins names into readable English, such as "rest, recent offense or recent defense".
def join_names(names: list[str], last_word: str) -> str:
    if len(names) == 1:
        return names[0]
    return f"{', '.join(names[:-1])} {last_word} {names[-1]}"


# First sentence: the team the model picks and where it thinks that team does or does not lead.
def model_sentence(team: str, features: dict, picked_home: bool) -> str:
    ahead, not_ahead = split_factors(features, picked_home)
    start = f"Our model picks the {team}"
    if not ahead:
        reason = " as the home team" if picked_home else ""
        return f"{start}{reason}, with no lead in {join_names(not_ahead, 'or')}."
    if not not_ahead:
        return f"{start}, with a lead in {join_names(ahead, 'and')}."
    return f"{start}, with a lead in {join_names(ahead, 'and')}, not {join_names(not_ahead, 'or')}."


# Second sentence: how the market differs, with the honest record of the model against it.
def market_sentence(model_percent: int, market_percent: int | None) -> str:
    if market_percent is None:
        return f"We have no betting line yet, but the market {RECORD}"
    if abs(market_percent - model_percent) <= CLOSE_POINTS:
        return f"The betting market is close to our view, and it {RECORD}"
    if market_percent > model_percent:
        return f"The betting market likes them more, and it {RECORD}"
    if market_percent < 50:
        return f"The betting market picks the other team, and it {RECORD}"
    return f"The betting market likes them less, and it {RECORD}"


# The full explanation for one game, written about whichever team the model rates higher.
def explain_pick(home: str, away: str, home_percent: int, home_market_percent: int | None, features: dict) -> str:
    picked_home = home_percent >= 50
    team = home if picked_home else away
    percent = home_percent if picked_home else 100 - home_percent
    market = home_market_percent
    if market is not None and not picked_home:
        market = 100 - market
    return f"{model_sentence(team, features, picked_home)} {market_sentence(percent, market)}"
