# Rattle experiments: contract-first components with property tests

Small components written for [Rattle](https://github.com/anthropics/rattle),
a Rust-like dependently-typed language with `requires`/`ensures`
contracts, published as a research preview in December 2026.

**Status: experimental and unverified.** Rattle is not maintained,
not accepting contributions, and not security audited; its own
documentation says not to use it for production. Nothing here is
used in production either. This repository is a place to learn
what contract-first development feels like on small, exact
components, and to keep the specifications honest.

## Demo (Python reference, no installs)

The Rattle toolchain is not built (see below), but the Python
reference implementations run anywhere with Python 3:

```sh
$ python3 tests/test_risk_gate.py
PASS test_cap_boundaries
PASS test_cap_never_exceeded_and_maximal
PASS test_gate_boundaries
PASS test_gate_exactly_matches_limits
PASS test_shares_respect_both_limits
PASS test_shares_worked_example
PASS test_stop_boundaries
PASS test_stop_never_wider_than_stated
8/8 passed

$ python3 -c "
import sys; sys.path.insert(0, 'reference')
from risk_gate import shares_for_risk, cap_value_cents
from csv_field import parse_field
print('shares, 47.50 stop:', shares_for_risk(1_000_000, 5_000, 4_750))
print('shares, 49.90 stop:', shares_for_risk(1_000_000, 5_000, 4_990))
print('25% cap on 10000.00:', cap_value_cents(1_000_000))
print(parse_field(b'\"a,\"\"b\"\"\"'))
print(parse_field(b'\"unterminated'))
"
shares, 47.50 stop: 40
shares, 49.90 stop: 50
25% cap on 10000.00: 250000
b'a,"b"'
None
```

Money is integer cents throughout, so the cap on $10,000.00 at
25% comes back as 250000 cents, and a tighter stop makes the
value cap bind at 50 shares instead of the risk budget at 40.

## Why nothing here is proved yet

Building the Rattle compiler from source takes four to six hours
on 12 cores with 32 GiB of memory, and running programs needs
16 GiB. The machine this was written on has 4 cores and 8 GiB,
so the toolchain has not been built and no proof has been
checked. Each experiment therefore ships three things:

1. Rattle source with contracts (`risk_gate/src/lib.rt`)
2. The AnTT specifications those contracts use (`risk_gate/specs/`)
3. A reference implementation in Python that mirrors the
   contracts exactly, with property tests over the same
   invariants (`reference/`, `tests/`)

When a suitable machine is available, the build is a Bazel
module pointing at a Rattle checkout, following `tests/outside`
in that repository. Until a build passes, treat every contract
here as a specification, not a proof.

## Experiment 1: risk gate

Paper-trading risk rules as exact integer arithmetic: money in
cents, percentages in basis points, no floating point anywhere.

| Function | Contract in plain words |
|---|---|
| `cap_value_cents` | Largest position value within a percentage cap, rounded down so rounding never exceeds the cap, and maximal |
| `stop_price_cents` | Stop price rounded up, so the stop is never wider than stated, never zero, never above entry |
| `risk_gate` | A new position is allowed exactly when size is positive, open positions are below the maximum, and size is within cap |
| `shares_for_risk` | Whole shares sized by both a risk budget and the value cap; either limit can bind, neither is exceeded |

Run the reference tests:

```sh
python3 tests/test_risk_gate.py
```

Worked example: $10,000 equity, 1% risk budget, $50 entry,
$47.50 stop gives 40 shares by risk; a tighter $49.90 stop
makes the 25% value cap bind at 50 shares instead.

## Experiment 2: one CSV field

Decode a single field, not a whole record. A bare field cannot
contain a comma, double quote, CR or LF. Inside quotes, commas
and line breaks are data and a pair of quotes means one quote.
For example, `"a,""b"""` decodes to `a,"b"`. An empty field
is valid; an unterminated quote is not.

The [unverified Rattle parser](csv_field/src/lib.rt) writes into
a buffer at least as long as the input. On success, use just the
returned prefix length; on failure, discard the buffer. The
[Python reference](reference/csv_field.py) returns those bytes
or `None`. Its tests include round trips with Python's CSV writer:

```sh
python3 tests/test_csv_field.py
```

## Where this style fits, and where it does not

Good fits are small, exact, high-consequence components:
bounds checks, parsers for untrusted input, risk and limit
rules, encoding/decoding round-trips. Poor fits are anything
statistical, anything needing a package ecosystem, and anything
that must run on macOS, Windows, or ARM today, since Rattle
targets x86-64 Linux without glibc and has no package registry.

## Citation

If you use this software, please cite it:

```bibtex
@software{rattleexperiments2026,
  author = {Kumbar, Prateek Kumar},
  title = {Rattle experiments},
  year = {2026},
  url = {https://github.com/prateekkumbar4546/rattle-experiments}
}
```

## License

MIT. Rattle itself is Apache-2.0; this repository contains no
Rattle source code, only programs written against its documented
contract syntax.
