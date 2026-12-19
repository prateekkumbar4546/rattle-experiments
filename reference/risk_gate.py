"""Reference implementation of the risk-gate contracts.

Mirrors risk_gate/src/lib.rt exactly, in integer cents and basis
points, so the contract properties can be tested today while the
Rattle toolchain needs a larger machine. Paper-trading research
only; this module places no orders.
"""

MAX_EQUITY_CENTS = 1_000_000_000_000  # keeps products inside u64
BPS = 10_000


def cap_value_cents(equity_cents: int, cap_bps: int = 2_500) -> int:
    """Largest position value allowed by the cap.

    Requires: 0 <= equity_cents <= MAX_EQUITY_CENTS, 0 < cap_bps <= BPS.
    Ensures: 0 <= result <= equity_cents and
    result * BPS <= equity_cents * cap_bps < (result + 1) * BPS.
    """
    assert 0 <= equity_cents <= MAX_EQUITY_CENTS
    assert 0 < cap_bps <= BPS
    return equity_cents * cap_bps // BPS


def stop_price_cents(entry_cents: int, stop_bps: int = 500) -> int:
    """Stop price, rounded up so the stop is never wider than stated.

    Requires: entry_cents > 0, 0 < stop_bps < BPS.
    Ensures: 1 <= result <= entry_cents and
    result * BPS >= entry_cents * (BPS - stop_bps).
    """
    assert entry_cents > 0
    assert 0 < stop_bps < BPS
    numerator = entry_cents * (BPS - stop_bps)
    return max(1, -(-numerator // BPS))


def risk_gate(
    equity_cents: int,
    open_positions: int,
    proposed_cents: int,
    cap_bps: int = 2_500,
    max_positions: int = 3,
) -> bool:
    """True only when a new position respects every limit.

    Ensures: result is True exactly when proposed_cents > 0,
    open_positions < max_positions, and the proposal is within cap.
    """
    assert open_positions >= 0
    assert max_positions > 0
    return (
        proposed_cents > 0
        and open_positions < max_positions
        and proposed_cents <= cap_value_cents(equity_cents, cap_bps)
    )


def shares_for_risk(
    equity_cents: int,
    entry_cents: int,
    stop_cents: int,
    risk_bps: int = 100,
    cap_bps: int = 2_500,
) -> int:
    """Whole shares sized by both the risk budget and the value cap.

    Requires: entry_cents > stop_cents >= 0, 0 < risk_bps <= BPS.
    Ensures: shares * (entry - stop) <= risk budget and
    shares * entry <= cap value. Either limit can bind; neither
    is ever exceeded.
    """
    assert entry_cents > stop_cents >= 0
    assert 0 < risk_bps <= BPS
    risk_budget = equity_cents * risk_bps // BPS
    by_risk = risk_budget // (entry_cents - stop_cents)
    by_cap = cap_value_cents(equity_cents, cap_bps) // entry_cents
    return min(by_risk, by_cap)
