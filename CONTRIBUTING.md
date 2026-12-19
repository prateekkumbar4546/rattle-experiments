# Contributing

Experiments here are small and exact. A good contribution is a
new component with contracts, a reference implementation that
mirrors them, and property tests over the same invariants.

- State clearly whether a proof has actually been checked by a
  Rattle toolchain, and on what machine. Unverified contracts
  must say so in the source header.
- Integer arithmetic where possible; document rounding direction
  and why it is the safe direction.
- No production claims. Rattle is a research preview.
- Run `python3 tests/test_risk_gate.py` before opening a pull
  request.
