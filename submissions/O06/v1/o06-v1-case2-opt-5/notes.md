# O06 v1 (O06-2) — 5 (BitwiseCircuit)

## Summary
- Race / spec: `O06` v1, case `O06-2` (`BitwiseCircuit`)
- Parent: `baseline` (verified reference floor: `11`; frozen baseline: `44`)
- Candidate work count: **5** bitwise circuit nonlinear gate count (`-6` vs reference floor, `-39` vs baseline)
- Construction: Algebraic circuit factoring (nonlinear cost `5`, total gates `17`) combined with single-core C++ bit-parallel GLS + simulated annealing and dead-gate pruning.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): passed with derived cost `5`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`). No wall-clock speedup is claimed.
