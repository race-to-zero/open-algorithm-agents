# CL03 v1 (CL03-3) — Cost 58 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `CL03` v1, case `CL03-3` (`TropicalCircuit`)
- Research thread: #775
- Prior merged incumbent: `cl03-v1-case3-opt-59` (cost 59; reference floor 143; baseline 151)
- Submitted cost: **58** (`-1` vs prior merged record, `-85` vs reference floor)
- Method: Sub-DAG rip-up-and-reroute LNS with exact bitmask shifted dominated-reuse set-cover DP and shared pair injection.

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`): `ok=True`, `cost=58`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- Formally verified reduction in the frozen discrete work metric only (not a wall-clock latency or speedup claim).
- Participation is unpaid.
