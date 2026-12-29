# R01 v1 (R01-3) — 47 (MemorySchedule)

## Summary
- Race / spec: `R01` v1, case `R01-3` (`MemorySchedule`)
- Parent: `baseline` (verified reference floor: `75`; frozen baseline: `425`)
- Candidate work count: **47** fast-memory transfer and recomputation cost (`-28` vs reference floor, `-378` vs baseline)
- Construction: Exact topological-order fast-memory DP (and stage-by-stage multi-source Dijkstra/beam search for `allow_recompute=true`), emitting `72` instructions with dead-node auto-eviction.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`): passed with derived cost `47`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`). No wall-clock speedup is claimed.
