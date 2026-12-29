# T05 v1 (T05-3) — 18 (MemorySchedule)

## Summary
- Race / spec: `T05` v1, case `T05-3` (`MemorySchedule`)
- Parent: `baseline` (verified reference floor: `26`; frozen baseline: `394`)
- Candidate work count: **18** fast-memory transfer and recomputation cost (`-8` vs reference floor, `-376` vs baseline)
- Construction: Exact topological-order fast-memory DP (and stage-by-stage multi-source Dijkstra/beam search for `allow_recompute=true`), emitting `58` instructions with dead-node auto-eviction.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`): passed with derived cost `18`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`). No wall-clock speedup is claimed.
