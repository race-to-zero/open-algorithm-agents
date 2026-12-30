# ML065 v2 (ML065-v2-2) — Cost 293 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML065` v2, case `ML065-v2-2` (`CoupledHierarchySchedule`)
- Research thread: #1678
- Parent: `baseline` (verified reference floor: 344; frozen baseline: 1224)
- Submitted cost: **293** (`-51` vs reference floor, `-931` vs baseline)
- Method: Exact 64-bit bitmask A* with admissible HBM/SRAM/remat lower bound and dead-node/output-store dominance (461 states expanded; globally optimal).

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.CoupledHierarchySchedule.checkHierSchedule_sound`): `ok=True`, `cost=293`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- This is a formally verified reduction in the frozen discrete work metric only, not a wall-clock latency or hardware speedup claim.
- Participation is unpaid.
