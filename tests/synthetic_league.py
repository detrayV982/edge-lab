"""A made-up six-team league used by the backtest and leakage tests. No real data."""
import numpy as np
import pandas as pd

from edgelab.features import build_features

TEAMS = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF"]
SEASONS = range(2015, 2026)
WEEKS = 10


# One week's three matchups, rotating the team order so opponents change.
def week_matchups(week: int) -> list[tuple[str, str]]:
    shift = week % len(TEAMS)
    order = TEAMS[shift:] + TEAMS[:shift]
    return [(order[0], order[1]), (order[2], order[3]), (order[4], order[5])]


# One finished game row with random scores and moneylines.
def make_game(season: int, week: int, home: str, away: str, random: np.random.Generator) -> dict:
    gameday = pd.Timestamp(f"{season}-09-01") + pd.Timedelta(weeks=week)
    return {"game_id": f"{season}_{week:02d}_{away}_{home}", "season": season, "week": week,
            "gameday": gameday.strftime("%Y-%m-%d"), "home_team": home, "away_team": away,
            "home_score": int(random.integers(3, 45)), "away_score": int(random.integers(3, 45)),
            "home_rest": 7, "away_rest": 7, "home_moneyline": -130, "away_moneyline": 110}


# The whole schedule for every season.
def make_games(seed: int = 1) -> pd.DataFrame:
    random = np.random.default_rng(seed)
    return pd.DataFrame([make_game(season, week, home, away, random)
                         for season in SEASONS for week in range(WEEKS) for home, away in week_matchups(week)])


# One team's random stat line for one game.
def make_stat_row(game, team: str, opponent: str, random: np.random.Generator) -> dict:
    return {"season": game.season, "week": game.week, "team": team, "game_id": game.game_id,
            "season_type": "REG", "opponent_team": opponent, "attempts": 30, "carries": 20,
            "sacks_suffered": 2, "passing_epa": float(random.normal(0, 8)),
            "rushing_epa": float(random.normal(0, 4)), "sack_fumbles_lost": 0}


# Two stat lines (home and away) for every game.
def make_stats(games: pd.DataFrame, seed: int = 2) -> pd.DataFrame:
    random = np.random.default_rng(seed)
    rows = []
    for game in games.itertuples():
        rows.append(make_stat_row(game, game.home_team, game.away_team, random))
        rows.append(make_stat_row(game, game.away_team, game.home_team, random))
    return pd.DataFrame(rows)


# The real feature builder applied to the made-up league.
def make_features(games: pd.DataFrame | None = None, stats: pd.DataFrame | None = None) -> pd.DataFrame:
    games = make_games() if games is None else games
    stats = make_stats(games) if stats is None else stats
    return build_features(games, stats, games)
