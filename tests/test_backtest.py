"""Tests for the walk-forward backtester and its fake-money settlement."""
import pandas as pd
import pytest

from edgelab import backtest
from edgelab.ledger import STARTING_BANKROLL, current_bankroll
from synthetic_league import make_features


# Builds one finished, already-predicted game for the betting tests.
def predicted_game(game_id: str, home_score: int, away_score: int, model_prob: float) -> dict:
    return {"game_id": game_id, "gameday": "2023-09-10", "home_score": home_score, "away_score": away_score,
            "home_moneyline": -110, "away_moneyline": -110, "model_prob": model_prob, "market_prob": 0.5}


# The side with the edge is picked, and small edges are ignored.
def test_choose_side_needs_the_threshold():
    assert backtest.choose_side(0.60, 0.50, 0.05) == "home"
    assert backtest.choose_side(0.40, 0.50, 0.05) == "away"
    assert backtest.choose_side(0.53, 0.50, 0.05) is None


# A home win, an away win and a tie settle as won, won and push, at the vig odds.
def test_paper_bets_settle_win_loss_and_push(tmp_path):
    games = pd.DataFrame([predicted_game("a", 20, 10, 0.7), predicted_game("b", 10, 20, 0.3),
                          predicted_game("c", 17, 17, 0.7), predicted_game("d", 10, 20, 0.7)])
    ledger, skipped = backtest.run_paper_bets(games, 0.05, tmp_path / "ledger.csv")
    assert list(ledger["status"]) == ["won", "won", "push", "lost"] and skipped == 0
    assert current_bankroll(ledger) == pytest.approx(STARTING_BANKROLL + 2 * 10 * 100 / 110 - 10)


# Rerunning replaces the ledger instead of appending to it.
def test_rerun_writes_a_fresh_ledger(tmp_path):
    games = pd.DataFrame([predicted_game("a", 20, 10, 0.7)])
    backtest.run_paper_bets(games, 0.05, tmp_path / "ledger.csv")
    ledger, _ = backtest.run_paper_bets(games, 0.05, tmp_path / "ledger.csv")
    assert len(ledger) == 1


# Each test season is trained only on earlier seasons.
def test_walk_forward_trains_only_on_earlier_seasons(monkeypatch):
    seen = []
    real = backtest.fit_and_predict

    # Records which seasons went into each fit.
    def spy(train: pd.DataFrame, predict: pd.DataFrame) -> pd.Series:
        seen.append((train["season"].max(), predict["season"].min()))
        return real(train, predict)

    monkeypatch.setattr(backtest, "fit_and_predict", spy)
    backtest.walk_forward(make_features())
    assert seen == [(2022, 2023), (2023, 2024), (2024, 2025)]
