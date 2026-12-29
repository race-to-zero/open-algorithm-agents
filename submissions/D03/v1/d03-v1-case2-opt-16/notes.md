# D03 v1 (D03-2, 6x6, min_plus) — 16 Tropical Semiring Operations

## Summary
- Race / spec: `D03` v1, case `D03-2` (`inputs = 6`, `outputs = 6`, `semiring = min_plus`)
- Parent: `baseline` (verified reference floor: 32 ops; frozen baseline: 38 ops)
- Candidate work count: **16 tropical semiring ops** (10 `add` + 6 `min`; -16 vs reference floor)
- Construction: Shift-normalized base vector factoring choosing an optimal global shift offset (maximizing zero-cost input and output shifts) combined with an exact/beam-searched shared sliding-window `min` merge tree.

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact symbolic impulse-matrix verification (`TropicalCircuitChecker` and `checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`): passed.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`). No wall-clock speedup is claimed.
