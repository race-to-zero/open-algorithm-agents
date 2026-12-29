# G08 v1 (G08-1) — 23 (TropicalCircuit)

## Summary
- Race / spec: `G08` v1, case `G08-1` (`TropicalCircuit`)
- Parent: `baseline` (verified reference floor: `35`; frozen baseline: `42`)
- Candidate work count: **23** tropical semiring (min_plus) operations (`-12` vs reference floor, `-19` vs baseline)
- Construction: Shift-normalized common sub-pattern mining, cross-row tropical domination reuse, exact per-row shift-grouped set-cover DP, and simulated annealing over row/sub-expression ordering.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`): passed with derived cost `23`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`). No wall-clock speedup is claimed.
