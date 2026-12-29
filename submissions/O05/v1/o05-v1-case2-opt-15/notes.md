# O05 v1 (O05-2) — 15 (BitwiseCircuit)

## Summary
- Race / spec: `O05` v1, case `O05-2` (`BitwiseCircuit`)
- Parent: `baseline` (verified reference floor: `33`; frozen baseline: `57`)
- Candidate work count: **15** bitwise circuit total gate count (`-18` vs reference floor, `-42` vs baseline)
- Construction: Algebraic circuit factoring (total cost `15`, total gates `15`) combined with single-core C++ bit-parallel GLS + simulated annealing and dead-gate pruning.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): passed with derived cost `15`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`). No wall-clock speedup is claimed.
