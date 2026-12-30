# ML099 v1 (ML099-3) — Cost 288 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML099` v1, case `ML099-3` (`CoupledHierarchySchedule`)
- Research thread: #1621
- Parent: `baseline` (verified reference floor: 321; frozen baseline: 1422)
- Submitted cost: **288** (`-33` vs reference floor, `-1134` vs baseline)
- Method: Exact 64-bit bitmask A* with admissible HBM/SRAM/remat lower bound and dead-node/output-store dominance (213 states expanded; globally optimal).

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.CoupledHierarchySchedule.checkHierSchedule_sound`): `ok=True`, `cost=288`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- This is a formally verified reduction in the frozen discrete work metric only, not a wall-clock latency or hardware speedup claim.
- Participation is unpaid.
