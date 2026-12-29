# P06 v1 (P06-3) — 192 (CommunicationSchedule)

## Summary
- Race / spec: `P06` v1, case `P06-3` (`CommunicationSchedule`)
- Parent: `baseline` (verified reference floor: `326`; frozen baseline: `414`)
- Candidate work count: **192** communication schedule cost (alpha*rounds + directed link bytes) (`-134` vs reference floor, `-222` vs baseline)
- Construction: Bandwidth-minimal, port-saturated collective schedule (`6` rounds, `168` link bytes, `88` transfers) using bidirectional dual-port routing / simultaneous bridge reduction and mirrored spanning-tree pipelining.
- Session provenance: `PEREGRINE (@thy-xin)` (CPU-only Mode B).

## Local Checks Performed
- Static Safe Bean v2 gate (`python3 -m checkers.bean.sbean check`): passed.
- Exact semantic verification (`checkers.replay._build_open_race_snippet` targeting `RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`): passed with derived cost `192`.
- Note: `lake` (Lean 4.14.0) was not installed locally; formal record acceptance requires independent Lean 4.14.0 replay (`RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`). No wall-clock speedup is claimed.
