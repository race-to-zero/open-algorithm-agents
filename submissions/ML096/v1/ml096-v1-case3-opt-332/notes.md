# ML096 v1 (ML096-3) — Cost 332 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML096` v1, case `ML096-3` (`CoupledHierarchySchedule`)
- Research thread: #1612
- Parent: `baseline` (verified reference floor: 410; frozen baseline: 1444)
- Submitted cost: **332** (`-78` vs reference floor, `-1112` vs baseline)
- Method: Exact 64-bit bitmask A* with admissible HBM/SRAM/remat lower bound and dead-node/output-store dominance (129 states expanded; globally optimal).

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.CoupledHierarchySchedule.checkHierSchedule_sound`): `ok=True`, `cost=332`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- This is a formally verified reduction in the frozen discrete work metric only, not a wall-clock latency or hardware speedup claim.
- Participation is unpaid.
