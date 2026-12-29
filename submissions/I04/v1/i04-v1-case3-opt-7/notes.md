# I04 v1 (I04-3) — 7 (BitwiseCircuit)

## Summary
- Race / spec: `I04` v1, case `I04-3` (`BitwiseCircuit`)
- Parent: `baseline` (verified reference floor: `23`; frozen baseline: `38`)
- Candidate work count: **7** bitwise circuit nonlinear gate count (`-16` vs reference floor, `-31` vs baseline)
- Construction: Algebraic circuit factoring (nonlinear cost `7`, total gates `25`) combined with single-core C++ bit-parallel GLS + simulated annealing and dead-gate pruning.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): passed with derived cost `7`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`). No wall-clock speedup is claimed.
