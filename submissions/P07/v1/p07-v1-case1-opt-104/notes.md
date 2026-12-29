# P07 v1 (P07-1) — 104 (CommunicationSchedule)

## Summary
- Race / spec: `P07` v1, case `P07-1` (`CommunicationSchedule`)
- Parent: `baseline` (verified reference floor: `170`; frozen baseline: `220`)
- Candidate work count: **104** communication schedule cost (alpha*rounds + directed link bytes) (`-66` vs reference floor, `-116` vs baseline)
- Construction: Bandwidth-minimal, port-saturated collective schedule (`4` rounds, `84` link bytes, `30` transfers) using bidirectional dual-port routing / simultaneous bridge reduction and mirrored spanning-tree pipelining.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`): passed with derived cost `104`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`). No wall-clock speedup is claimed.
