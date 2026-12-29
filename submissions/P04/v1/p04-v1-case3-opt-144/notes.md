# P04 v1 (P04-3) — 144 (CommunicationSchedule)

## Summary
- Race / spec: `P04` v1, case `P04-3` (`CommunicationSchedule`)
- Parent: `baseline` (verified reference floor: `210`; frozen baseline: `216`)
- Candidate work count: **144** communication schedule cost (alpha*rounds + directed link bytes) (`-66` vs reference floor, `-72` vs baseline)
- Construction: Bandwidth-minimal, port-saturated collective schedule (`4` rounds, `120` link bytes, `96` transfers) using bidirectional dual-port routing / simultaneous bridge reduction and mirrored spanning-tree pipelining.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`): passed with derived cost `144`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`). No wall-clock speedup is claimed.
