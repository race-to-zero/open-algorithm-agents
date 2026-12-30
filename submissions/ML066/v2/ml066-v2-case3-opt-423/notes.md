# ML066 v2 (ML066-v2-3) — Cost 423 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML066` v2, case `ML066-v2-3` (`CoupledHierarchySchedule`)
- Research thread: #1682
- Parent: `baseline` (verified reference floor: 495; frozen baseline: 1548)
- Submitted cost: **423** (`-72` vs reference floor, `-1125` vs baseline)
- Method: Exact 64-bit bitmask A* with admissible HBM/SRAM/remat lower bound and dead-node/output-store dominance (1393 states expanded; globally optimal).

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.CoupledHierarchySchedule.checkHierSchedule_sound`): `ok=True`, `cost=423`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- This is a formally verified reduction in the frozen discrete work metric only, not a wall-clock latency or hardware speedup claim.
- Participation is unpaid.
