# K01 v1 (K01-3) — 22 (BitwiseCircuit)

## Summary
- Race / spec: `K01` v1, case `K01-3` (`BitwiseCircuit`)
- Parent: `baseline` (verified reference floor: `42`; frozen baseline: `52`)
- Candidate work count: **22** bitwise circuit total gate count (`-20` vs reference floor, `-30` vs baseline)
- Construction: Algebraic circuit factoring (total cost `22`, total gates `22`) combined with single-core C++ bit-parallel GLS + simulated annealing and dead-gate pruning.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): passed with derived cost `22`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`). No wall-clock speedup is claimed.
