# Rattle experiments

Small components written for [Rattle](https://github.com/anthropics/rattle),
a Rust-like dependently-typed language with `requires`/`ensures`
contracts, published as a research preview in December 2026.

**Status: experimental and unverified.** Rattle is not maintained,
not accepting contributions, and not security audited; its own
documentation says not to use it for production. Nothing here is
used in production either. This repository is a place to learn
what contract-first development feels like on small, exact
components, and to keep the specifications honest.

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

## License

MIT. Rattle itself is Apache-2.0; this repository contains no
Rattle source code, only programs written against its documented
contract syntax.
