"""Property tests for the risk-gate contract properties.

These check the same invariants the Rattle contracts state, over
random inputs plus the boundary cases where rounding bites.
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "reference"))

from risk_gate import (  # noqa: E402
    BPS,
    MAX_EQUITY_CENTS,
    cap_value_cents,
    risk_gate,
    shares_for_risk,
    stop_price_cents,
)


def test_cap_never_exceeded_and_maximal():
    rng = random.Random(42)
    for _ in range(10_000):
        equity = rng.randint(0, MAX_EQUITY_CENTS)
        cap_bps = rng.randint(1, BPS)
        result = cap_value_cents(equity, cap_bps)
        assert 0 <= result <= equity
        assert result * BPS <= equity * cap_bps < (result + 1) * BPS


def test_cap_boundaries():
    assert cap_value_cents(0) == 0
    assert cap_value_cents(10_000, 2_500) == 2_500
    assert cap_value_cents(3, 2_500) == 0  # rounds down, never over
    assert cap_value_cents(MAX_EQUITY_CENTS, BPS) == MAX_EQUITY_CENTS


def test_stop_never_wider_than_stated():
    rng = random.Random(7)
    for _ in range(10_000):
        entry = rng.randint(1, MAX_EQUITY_CENTS)
        stop_bps = rng.randint(1, BPS - 1)
        result = stop_price_cents(entry, stop_bps)
        assert 1 <= result <= entry
        assert result * BPS >= entry * (BPS - stop_bps)


def test_stop_boundaries():
    assert stop_price_cents(10_000, 500) == 9_500
    assert stop_price_cents(1, 9_999) == 1  # never zero, never above entry


def test_gate_exactly_matches_limits():
    rng = random.Random(11)
    for _ in range(10_000):
        equity = rng.randint(0, 10_000_000)
        open_positions = rng.randint(0, 6)
        proposed = rng.randint(-100, 5_000_000)
        expected = (
            proposed > 0
            and open_positions < 3
            and proposed <= cap_value_cents(equity, 2_500)
        )
        assert risk_gate(equity, open_positions, proposed) == expected


def test_gate_boundaries():
    assert risk_gate(10_000, 2, 2_500) is True   # exactly at cap
    assert risk_gate(10_000, 2, 2_501) is False  # one cent over cap
    assert risk_gate(10_000, 3, 1) is False      # position limit
    assert risk_gate(10_000, 0, 0) is False      # zero size


def test_shares_respect_both_limits():
    rng = random.Random(13)
    for _ in range(10_000):
        equity = rng.randint(0, MAX_EQUITY_CENTS)
        entry = rng.randint(2, 1_000_000)
        stop = rng.randint(0, entry - 1)
        shares = shares_for_risk(equity, entry, stop)
        assert shares * (entry - stop) <= equity * 100 // BPS
        assert shares * entry <= cap_value_cents(equity, 2_500)


def test_shares_worked_example():
    # $10,000 equity, 1% risk = $100 budget, $50 entry, $47.50 stop:
    # per-share risk $2.50 allows 40 shares; 25% cap allows 50.
    assert shares_for_risk(1_000_000, 5_000, 4_750) == 40
    # Tight stop: risk allows many, cap binds at 50 shares.
    assert shares_for_risk(1_000_000, 5_000, 4_990) == 50


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"{len(tests)}/{len(tests)} passed")
