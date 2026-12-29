# P02 v1 (P02-2) — 80 (CommunicationSchedule)

## Summary
- Race / spec: `P02` v1, case `P02-2` (`CommunicationSchedule`)
- Parent: `baseline` (verified reference floor: `98`; frozen baseline: `140`)
- Candidate work count: **80** communication schedule cost (alpha*rounds + directed link bytes) (`-18` vs reference floor, `-60` vs baseline)
- Construction: Bandwidth-minimal, port-saturated collective schedule (`4` rounds, `56` link bytes, `56` transfers) using bidirectional dual-port routing / simultaneous bridge reduction and mirrored spanning-tree pipelining.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`): passed with derived cost `80`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`). No wall-clock speedup is claimed.
