# T02 v1 (T02-2, 6x6, max_plus) — 16 Tropical Semiring Operations

## Summary
- Race / spec: `T02` v1, case `T02-2` (`inputs = 6`, `outputs = 6`, `semiring = max_plus`)
- Parent: `baseline` (verified reference floor: 36 ops; frozen baseline: 42 ops)
- Candidate work count: **16 tropical semiring ops** (10 `add` + 6 `max`; -20 vs reference floor)
- Construction: Shift-normalized base vector factoring choosing an optimal global shift offset (maximizing zero-cost input and output shifts) combined with an exact/beam-searched shared sliding-window `max` merge tree.

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact symbolic impulse-matrix verification (`TropicalCircuitChecker` and `checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMaxPlusDAG_sound`): passed.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.TropicalCircuit.checkMaxPlusDAG_sound`). No wall-clock speedup is claimed.
