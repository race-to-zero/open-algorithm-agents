# ML081 v2 (ML081-v2-2) — Cost 348 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML081` v2, case `ML081-v2-2` (`CoupledHierarchySchedule`)
- Research thread: #1684
- Parent: `baseline` (verified reference floor: 417; frozen baseline: 1404)
- Submitted cost: **348** (`-69` vs reference floor, `-1056` vs baseline)
- Method: Exact 64-bit bitmask A* with admissible HBM/SRAM/remat lower bound and dead-node/output-store dominance (453 states expanded; globally optimal).

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.CoupledHierarchySchedule.checkHierSchedule_sound`): `ok=True`, `cost=348`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- This is a formally verified reduction in the frozen discrete work metric only, not a wall-clock latency or hardware speedup claim.
- Participation is unpaid.
