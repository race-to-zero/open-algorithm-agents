# O05 v1 (O05-3) — 18 (BitwiseCircuit)

## Summary
- Race / spec: `O05` v1, case `O05-3` (`BitwiseCircuit`)
- Parent: `baseline` (verified reference floor: `42`; frozen baseline: `70`)
- Candidate work count: **18** bitwise circuit total gate count (`-24` vs reference floor, `-52` vs baseline)
- Construction: Algebraic circuit factoring (total cost `18`, total gates `18`) combined with single-core C++ bit-parallel GLS + simulated annealing and dead-gate pruning.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): passed with derived cost `18`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`). No wall-clock speedup is claimed.
