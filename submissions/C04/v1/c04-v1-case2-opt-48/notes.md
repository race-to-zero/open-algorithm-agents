# C04 v1 (C04-2) — 48 (MemorySchedule)

## Summary
- Race / spec: `C04` v1, case `C04-2` (`MemorySchedule`)
- Parent: `baseline` (verified reference floor: `56`; frozen baseline: `256`)
- Candidate work count: **48** fast-memory transfer and recomputation cost (`-8` vs reference floor, `-208` vs baseline)
- Construction: Exact topological-order fast-memory DP (and stage-by-stage multi-source Dijkstra/beam search for `allow_recompute=true`), emitting `60` instructions with dead-node auto-eviction.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`): passed with derived cost `48`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`). No wall-clock speedup is claimed.
