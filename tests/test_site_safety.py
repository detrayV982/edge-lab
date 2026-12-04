"""Tests that the published folder holds no keys and no raw data, and that the scanner really catches them."""
from pathlib import Path

import pytest

from edgelab.site_safety import scan_folder

ROOT = Path(__file__).resolve().parent.parent


# The real docs folder is clean.
def test_docs_folder_is_safe_to_publish():
    assert (ROOT / "docs" / "index.html").exists()
    assert scan_folder(ROOT / "docs", ROOT / "data" / "raw") == []


# Planted fakes are all caught. None of these values is a real key.
@pytest.mark.parametrize("name,text", [
    ("a.js", "const key = '" + "0123456789abcdef" * 2 + "';"),
    ("b.js", "ODDS_API_KEY=anything"),
    ("c.html", "https://example.test/?apiKey=anything"),
    ("d.js", "sk-ant-" + "x" * 30),
    ("e.js", "ghp_" + "x" * 36),
    ("f.js", '{"commence_time": "2026-12-06"}'),
    ("g.js", "game_id,home_moneyline"),
    (".env", "A=1"),
    ("games.csv", "a,b"),
    ("big.js", "x" * 300_000),
], ids=["hex key", "key setting", "key in address", "secret token", "code host token",
        "odds service data", "raw data columns", "env file", "data file", "oversize file"])
def test_scanner_catches_planted_problems(tmp_path, name, text):
    (tmp_path / name).write_text(text)
    assert scan_folder(tmp_path, tmp_path / "no_raw_folder")


# A renamed copy of a raw data file is caught even when its name looks harmless.
def test_scanner_catches_a_copied_raw_file(tmp_path):
    docs, raw = tmp_path / "docs", tmp_path / "raw"
    docs.mkdir()
    raw.mkdir()
    (raw / "games.csv").write_text("plain,numbers\n1,2\n")
    (docs / "page.js").write_text("plain,numbers\n1,2\n")
    assert scan_folder(docs, raw) == ["page.js: copy of a raw data file"]


# The page builder never touches the paid odds service or its cached replies.
def test_site_builder_does_not_use_the_odds_service():
    for relative in ["scripts/build_site.py", "src/edgelab/site_data.py", "src/edgelab/track_record.py"]:
        source = (ROOT / relative).read_text()
        assert "odds_fetch" not in source and "get_odds" not in source
