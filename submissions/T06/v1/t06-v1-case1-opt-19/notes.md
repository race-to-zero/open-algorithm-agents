# T06 v1 (T06-1) — 19 (TropicalCircuit)

## Summary
- Race / spec: `T06` v1, case `T06-1` (`TropicalCircuit`)
- Parent: `baseline` (verified reference floor: `35`; frozen baseline: `42`)
- Candidate work count: **19** tropical semiring (max_plus) operations (`-16` vs reference floor, `-23` vs baseline)
- Construction: Shift-normalized common sub-pattern mining, cross-row tropical domination reuse, exact per-row shift-grouped set-cover DP, and simulated annealing over row/sub-expression ordering.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMaxPlusDAG_sound`): passed with derived cost `19`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.TropicalCircuit.checkMaxPlusDAG_sound`). No wall-clock speedup is claimed.
