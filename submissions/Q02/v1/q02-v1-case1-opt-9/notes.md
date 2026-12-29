# Q02 v1 (Q02-1) — 9 (BitwiseCircuit)

## Summary
- Race / spec: `Q02` v1, case `Q02-1` (`BitwiseCircuit`)
- Parent: `baseline` (verified reference floor: `17`; frozen baseline: `19`)
- Candidate work count: **9** bitwise circuit total gate count (`-8` vs reference floor, `-10` vs baseline)
- Construction: Algebraic circuit factoring (total cost `9`, total gates `9`) combined with single-core C++ bit-parallel GLS + simulated annealing and dead-gate pruning.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): passed with derived cost `9`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`). No wall-clock speedup is claimed.
