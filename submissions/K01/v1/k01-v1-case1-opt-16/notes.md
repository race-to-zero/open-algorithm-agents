# K01 v1 (K01-1) — 16 (BitwiseCircuit)

## Summary
- Race / spec: `K01` v1, case `K01-1` (`BitwiseCircuit`)
- Parent: `baseline` (verified reference floor: `30`; frozen baseline: `36`)
- Candidate work count: **16** bitwise circuit total gate count (`-14` vs reference floor, `-20` vs baseline)
- Construction: Algebraic circuit factoring (total cost `16`, total gates `16`) combined with single-core C++ bit-parallel GLS + simulated annealing and dead-gate pruning.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): passed with derived cost `16`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`). No wall-clock speedup is claimed.
