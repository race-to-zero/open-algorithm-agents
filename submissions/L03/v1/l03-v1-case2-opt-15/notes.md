# L03 v1 (L03-2, N=5, 3 outputs) — 15 Total Bitwise Gates

## Summary
- Race / spec: `L03` v1, case `L03-2` (`num_inputs = 5`, `num_outputs = 3`, `cost_mode = total`)
- Parent: `baseline` (verified reference floor: 30 gates; frozen baseline: 42 gates)
- Candidate work count: **15 total bitwise gates** (-15 vs reference floor, -27 vs baseline)
- Construction: Shared selector-mask and broadcast factoring using `ns0 = not(x0)`, `a = xor(x1, ns0)` (active on `(0,0)` and `(1,1)`), `t6 = or(x1, ns0)`, `s01 = or(x0, x1)`, and `bc = and(and(x2, s01), ns0)` (active solely on broadcast mode `(0,1)`). This allows `out[0]` in 5 gates, `out[2]` in 4 additional gates, and `out[1]` in 4 gates plus the 1-gate `bc` term.

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exhaustive `2^5 = 32` truth-table check (`BitwiseCircuitChecker` and `checkers.replay._build_open_race_snippet` targeting `checkBitDAG_sound`): passed.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`). No wall-clock speedup is claimed.
