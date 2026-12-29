# P07 v1 (P07-3) — 138 (CommunicationSchedule)

## Summary
- Race / spec: `P07` v1, case `P07-3` (`CommunicationSchedule`)
- Parent: `baseline` (verified reference floor: `243`; frozen baseline: `333`)
- Candidate work count: **138** communication schedule cost (alpha*rounds + directed link bytes) (`-105` vs reference floor, `-195` vs baseline)
- Construction: Bandwidth-minimal, port-saturated collective schedule (`6` rounds, `108` link bytes, `54` transfers) using bidirectional dual-port routing / simultaneous bridge reduction and mirrored spanning-tree pipelining.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`): passed with derived cost `138`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`). No wall-clock speedup is claimed.
