# Q02 v1 (Q02-2) — 11 (BitwiseCircuit)

## Summary
- Race / spec: `Q02` v1, case `Q02-2` (`BitwiseCircuit`)
- Parent: `baseline` (verified reference floor: `21`; frozen baseline: `26`)
- Candidate work count: **11** bitwise circuit total gate count (`-10` vs reference floor, `-15` vs baseline)
- Construction: Algebraic circuit factoring (total cost `11`, total gates `11`) combined with single-core C++ bit-parallel GLS + simulated annealing and dead-gate pruning.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): passed with derived cost `11`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`). No wall-clock speedup is claimed.
