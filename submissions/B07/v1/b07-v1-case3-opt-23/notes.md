# B07 v1 (B07-3, 8x8, max_plus) — 23 Tropical Semiring Operations

## Summary
- Race / spec: `B07` v1, case `B07-3` (`inputs = 8`, `outputs = 8`, `semiring = max_plus`)
- Parent: `baseline` (verified reference floor: 38 ops; frozen baseline: 52 ops)
- Candidate work count: **23 tropical semiring ops** (12 `add` + 11 `max`; -15 vs reference floor)
- Construction: Shift-normalized base vector factoring choosing an optimal global shift offset (maximizing zero-cost input and output shifts) combined with an exact/beam-searched shared sliding-window `max` merge tree.

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact symbolic impulse-matrix verification (`TropicalCircuitChecker` and `checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMaxPlusDAG_sound`): passed.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.TropicalCircuit.checkMaxPlusDAG_sound`). No wall-clock speedup is claimed.
