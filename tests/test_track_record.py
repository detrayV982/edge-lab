"""Tests that the track record on the page matches the saved week 8 results and stays honest."""
from pathlib import Path

import pandas as pd
import pytest

from edgelab.track_record import check_claims, load_track_record

REPORTS = Path(__file__).resolve().parent.parent / "reports"


# The shown numbers are the week 8 pooled results.
def test_track_record_matches_week_8():
    record = load_track_record(REPORTS)
    assert record["games"] == 990
    assert record["scores"][0] == {"name": "Brier score", "model": "0.2220", "market": "0.2109"}
    assert record["scores"][1] == {"name": "Log loss", "model": "0.6337", "market": "0.6098"}
    assert [row["roi"] for row in record["bets"]] == ["-5.6%", "-7.3%", "-8.0%"]
    assert [row["edge_points"] for row in record["bets"]] == [2, 5, 8]
    assert "does not beat the market" in record["verdict"] and "lost money" in record["verdict"]


# The sentence written into the page itself is the same one the data carries.
def test_page_states_the_verdict():
    page = (REPORTS.parent / "docs" / "index.html").read_text()
    assert load_track_record(REPORTS)["verdict"] in page


# If the results ever stop supporting the claims, the build fails instead of printing them.
@pytest.mark.parametrize("model_score,profit", [(0.20, -1.0), (0.23, 5.0)])
def test_unsupported_claims_stop_the_build(model_score, profit):
    scores = pd.DataFrame([{"model_brier": model_score, "market_brier": 0.21,
                            "model_log_loss": 0.65, "market_log_loss": 0.61}])
    with pytest.raises(ValueError):
        check_claims(scores, pd.DataFrame([{"profit": profit}]))
