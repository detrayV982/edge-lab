"""Downloads the newest nflverse games file and current-season team stats from GitHub, keeping the old copies."""
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from edgelab.games import GAMES_FILE, completed_games, load_games
from edgelab.team_stats import STATS_FOLDER, download_season, stats_path


# Renames a cached file with a time stamp so a refresh never destroys the earlier copy.
def keep_old_copy(path: Path) -> None:
    if not path.exists():
        return
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.move(path, path.with_name(f"{path.stem}_before_{stamp}.csv"))


# Refreshes the schedule first, then the stats for the newest season that has results.
def main() -> None:
    games_path = ROOT / GAMES_FILE
    keep_old_copy(games_path)
    season = int(completed_games(load_games(games_path, refresh=True))["season"].max())
    keep_old_copy(ROOT / stats_path(season))
    download_season(season, ROOT / STATS_FOLDER)
    print(f"Refreshed games and {season} team stats. Now run scripts/build_site.py")


if __name__ == "__main__":
    main()
