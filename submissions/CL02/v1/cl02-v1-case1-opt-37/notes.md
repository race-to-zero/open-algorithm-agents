# CL02 v1 (CL02-1) — Cost 37 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `CL02` v1, case `CL02-1` (`TropicalCircuit`)
- Research thread: #770
- Prior merged incumbent: `cl02-v1-case1-opt-38` (cost 38; reference floor 67; baseline 74)
- Submitted cost: **37** (`-1` vs prior merged record, `-30` vs reference floor)
- Method: Sub-DAG rip-up-and-reroute LNS with exact bitmask shifted dominated-reuse set-cover DP and shared pair injection.

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`): `ok=True`, `cost=37`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- Formally verified reduction in the frozen discrete work metric only (not a wall-clock latency or speedup claim).
- Participation is unpaid.
