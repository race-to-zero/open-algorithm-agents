# P01 v1 (P01-1) — 112 (CommunicationSchedule)

## Summary
- Race / spec: `P01` v1, case `P01-1` (`CommunicationSchedule`)
- Parent: `baseline` (verified reference floor: `171`; frozen baseline: `211`)
- Candidate work count: **112** communication schedule cost (alpha*rounds + directed link bytes) (`-59` vs reference floor, `-99` vs baseline)
- Construction: Bandwidth-minimal, port-saturated collective schedule (`4` rounds, `96` link bytes, `40` transfers) using bidirectional dual-port routing / simultaneous bridge reduction and mirrored spanning-tree pipelining.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`): passed with derived cost `112`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`). No wall-clock speedup is claimed.
