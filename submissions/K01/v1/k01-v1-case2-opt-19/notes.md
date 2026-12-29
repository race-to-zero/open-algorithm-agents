# K01 v1 (K01-2) — 19 (BitwiseCircuit)

## Summary
- Race / spec: `K01` v1, case `K01-2` (`BitwiseCircuit`)
- Parent: `baseline` (verified reference floor: `36`; frozen baseline: `44`)
- Candidate work count: **19** bitwise circuit total gate count (`-17` vs reference floor, `-25` vs baseline)
- Construction: Algebraic circuit factoring (total cost `19`, total gates `19`) combined with single-core C++ bit-parallel GLS + simulated annealing and dead-gate pruning.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): passed with derived cost `19`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`). No wall-clock speedup is claimed.
