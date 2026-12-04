"""Builds the data file for the static web page in docs/ from cached nflverse files. Makes no network calls."""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd

from edgelab.games import GAMES_FILE, completed_games
from edgelab.site_data import game_records, predict_upcoming
from edgelab.team_stats import FIRST_SEASON, KEPT_COLUMNS, stats_path
from edgelab.track_record import load_track_record

DATA_FILE = ROOT / "docs" / "data.js"


# Reads the cached games and team stats, and fails instead of downloading if a file is missing.
def load_cached() -> tuple[pd.DataFrame, pd.DataFrame]:
    games = pd.read_csv(ROOT / GAMES_FILE)
    last_season = int(completed_games(games)["season"].max())
    paths = [ROOT / stats_path(season) for season in range(FIRST_SEASON, last_season + 1)]
    stats = pd.concat([pd.read_csv(path, usecols=KEPT_COLUMNS) for path in paths], ignore_index=True)
    return games, stats


# Everything the page shows, as plain values.
def site_content(games: pd.DataFrame, stats: pd.DataFrame, as_of: str) -> dict:
    return {"built_on": as_of,
            "results_through": str(completed_games(games)["gameday"].max()),
            "games": game_records(predict_upcoming(games, stats, as_of)),
            "track_record": load_track_record(ROOT / "reports")}


# Writes the content as a small script file, so the page also works when opened straight from disk.
def write_data_file(content: dict, path: Path) -> None:
    body = json.dumps(content, indent=1, allow_nan=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"window.EDGE_LAB = {body};\n", encoding="utf-8")


# Builds docs/data.js for the next games after the chosen date.
def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--as-of", default=date.today().isoformat())
    arguments = parser.parse_args()
    content = site_content(*load_cached(), arguments.as_of)
    write_data_file(content, DATA_FILE)
    print(f"{len(content['games'])} games written to {DATA_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
