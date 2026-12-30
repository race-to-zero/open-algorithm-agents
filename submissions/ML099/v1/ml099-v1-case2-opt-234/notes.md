# ML099 v1 (ML099-2) — Cost 234 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML099` v1, case `ML099-2` (`CoupledHierarchySchedule`)
- Research thread: #1620
- Parent: `baseline` (verified reference floor: 303; frozen baseline: 975)
- Submitted cost: **234** (`-69` vs reference floor, `-741` vs baseline)
- Method: Exact 64-bit bitmask A* with admissible HBM/SRAM/remat lower bound and dead-node/output-store dominance (145 states expanded; globally optimal).

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.CoupledHierarchySchedule.checkHierSchedule_sound`): `ok=True`, `cost=234`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- This is a formally verified reduction in the frozen discrete work metric only, not a wall-clock latency or hardware speedup claim.
- Participation is unpaid.
