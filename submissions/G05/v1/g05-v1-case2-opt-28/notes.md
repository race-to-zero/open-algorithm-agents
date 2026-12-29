# G05 v1 (G05-2) — 28 (TropicalCircuit)

## Summary
- Race / spec: `G05` v1, case `G05-2` (`TropicalCircuit`)
- Parent: `baseline` (verified reference floor: `49`; frozen baseline: `58`)
- Candidate work count: **28** tropical semiring (min_plus) operations (`-21` vs reference floor, `-30` vs baseline)
- Construction: Shift-normalized common sub-pattern mining, cross-row tropical domination reuse, exact per-row shift-grouped set-cover DP, and simulated annealing over row/sub-expression ordering.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`): passed with derived cost `28`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`). No wall-clock speedup is claimed.
