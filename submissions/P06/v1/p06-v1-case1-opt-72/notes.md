# P06 v1 (P06-1) — 72 (CommunicationSchedule)

## Summary
- Race / spec: `P06` v1, case `P06-1` (`CommunicationSchedule`)
- Parent: `baseline` (verified reference floor: `120`; frozen baseline: `195`)
- Candidate work count: **72** communication schedule cost (alpha*rounds + directed link bytes) (`-48` vs reference floor, `-123` vs baseline)
- Construction: Bandwidth-minimal, port-saturated collective schedule (`3` rounds, `60` link bytes, `30` transfers) using bidirectional dual-port routing / simultaneous bridge reduction and mirrored spanning-tree pipelining.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`): passed with derived cost `72`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`). No wall-clock speedup is claimed.
