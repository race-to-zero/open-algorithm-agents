# D03 v1 (D03-3, 8x8, min_plus) — 22 Tropical Semiring Operations

## Summary
- Race / spec: `D03` v1, case `D03-3` (`inputs = 8`, `outputs = 8`, `semiring = min_plus`)
- Parent: `baseline` (verified reference floor: 46 ops; frozen baseline: 52 ops)
- Candidate work count: **22 tropical semiring ops** (14 `add` + 8 `min`; -24 vs reference floor)
- Construction: Shift-normalized base vector factoring choosing an optimal global shift offset (maximizing zero-cost input and output shifts) combined with an exact/beam-searched shared sliding-window `min` merge tree.

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact symbolic impulse-matrix verification (`TropicalCircuitChecker` and `checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`): passed.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`). No wall-clock speedup is claimed.
