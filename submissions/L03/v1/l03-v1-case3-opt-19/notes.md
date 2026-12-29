# L03 v1 (L03-3, N=6, 4 outputs) — 19 Total Bitwise Gates

## Summary
- Race / spec: `L03` v1, case `L03-3` (`num_inputs = 6`, `num_outputs = 4`, `cost_mode = total`)
- Parent: `baseline` (verified reference floor: 38 gates; frozen baseline: 56 gates)
- Candidate work count: **19 total bitwise gates** (-19 vs reference floor, -37 vs baseline)
- Construction: Shared selector-mask and broadcast factoring using `ns0 = not(x0)`, `a = xor(x1, ns0)` (active on `(0,0)` and `(1,1)`), `t6 = or(x1, ns0)`, `s01 = or(x0, x1)`, and `bc = and(and(x2, s01), ns0)` (active solely on broadcast mode `(0,1)`). Computes `out[0]` and `out[3]` in 10 gates total, then computes each interior lane (`out[1]`, `out[2]`) in 4 gates each using the shared 1-gate `bc` broadcast term.

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exhaustive `2^6 = 64` truth-table check (`BitwiseCircuitChecker` and `checkers.replay._build_open_race_snippet` targeting `checkBitDAG_sound`): passed.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`). No wall-clock speedup is claimed.
