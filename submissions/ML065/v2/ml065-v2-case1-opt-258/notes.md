# ML065 v2 (ML065-v2-1) — Cost 258 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML065` v2, case `ML065-v2-1` (`CoupledHierarchySchedule`)
- Research thread: #1677
- Parent: `baseline` (verified reference floor: 292; frozen baseline: 1037)
- Submitted cost: **258** (`-34` vs reference floor, `-779` vs baseline)
- Method: Exact 64-bit bitmask A* with admissible HBM/SRAM/remat lower bound and dead-node/output-store dominance (356 states expanded; globally optimal).

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.CoupledHierarchySchedule.checkHierSchedule_sound`): `ok=True`, `cost=258`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- This is a formally verified reduction in the frozen discrete work metric only, not a wall-clock latency or hardware speedup claim.
- Participation is unpaid.
