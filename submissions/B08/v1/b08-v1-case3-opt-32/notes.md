# B08 v1 (B08-3) — 32 (TropicalCircuit)

## Summary
- Race / spec: `B08` v1, case `B08-3` (`TropicalCircuit`)
- Parent: `baseline` (verified reference floor: `65`; frozen baseline: `74`)
- Candidate work count: **32** tropical semiring (max_plus) operations (`-33` vs reference floor, `-42` vs baseline)
- Construction: Shift-normalized common sub-pattern mining, cross-row tropical domination reuse, exact per-row shift-grouped set-cover DP, and simulated annealing over row/sub-expression ordering.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMaxPlusDAG_sound`): passed with derived cost `32`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.TropicalCircuit.checkMaxPlusDAG_sound`). No wall-clock speedup is claimed.
