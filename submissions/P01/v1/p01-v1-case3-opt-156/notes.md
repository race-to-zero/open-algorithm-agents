# P01 v1 (P01-3) — 156 (CommunicationSchedule)

## Summary
- Race / spec: `P01` v1, case `P01-3` (`CommunicationSchedule`)
- Parent: `baseline` (verified reference floor: `249`; frozen baseline: `321`)
- Candidate work count: **156** communication schedule cost (alpha*rounds + directed link bytes) (`-93` vs reference floor, `-165` vs baseline)
- Construction: Bandwidth-minimal, port-saturated collective schedule (`7` rounds, `128` link bytes, `72` transfers) using bidirectional dual-port routing / simultaneous bridge reduction and mirrored spanning-tree pipelining.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`): passed with derived cost `156`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`). No wall-clock speedup is claimed.
