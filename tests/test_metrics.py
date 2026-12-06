from datetime import date

import pytest

from backend.models import PortfolioSnapshot
from backend.services.metrics import _flow_adjusted_returns, _risk_stats


def _snap(d, value, invested):
    return PortfolioSnapshot(
        snapshot_date=date(2024, 1, d), total_value=value, total_invested=invested
    )


def test_flow_adjusted_ignores_deposits():
    snaps = [_snap(1, 100, 100), _snap(2, 210, 200)]  # +100 aportado, +10 mercado
    out = _flow_adjusted_returns(snaps)
    assert out[0]["r"] == pytest.approx(0.10)


def test_flow_adjusted_skips_zero_prev_value():
    assert _flow_adjusted_returns([_snap(1, 0, 0), _snap(2, 10, 10)]) == []


def test_risk_stats_needs_two_points():
    assert _risk_stats([{"date": "d", "r": 0.01}]) == {}


def test_risk_stats_drawdown():
    rets = [{"date": "a", "r": 0.10}, {"date": "b", "r": -0.20}, {"date": "c", "r": 0.05}]
    st = _risk_stats(rets)
    assert st["max_drawdown_pct"] == pytest.approx(-20.0)
    assert st["worst_day"]["date"] == "b"
    assert st["cumulative_pct"] == pytest.approx((1.1 * 0.8 * 1.05 - 1) * 100, abs=0.01)
