# ML066 v2 (ML066-v2-2) — Cost 312 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML066` v2, case `ML066-v2-2` (`CoupledHierarchySchedule`)
- Research thread: #1681
- Parent: `baseline` (verified reference floor: 384; frozen baseline: 1241)
- Submitted cost: **312** (`-72` vs reference floor, `-929` vs baseline)
- Method: Exact 64-bit bitmask A* with admissible HBM/SRAM/remat lower bound and dead-node/output-store dominance (364 states expanded; globally optimal).

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.CoupledHierarchySchedule.checkHierSchedule_sound`): `ok=True`, `cost=312`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- This is a formally verified reduction in the frozen discrete work metric only, not a wall-clock latency or hardware speedup claim.
- Participation is unpaid.
