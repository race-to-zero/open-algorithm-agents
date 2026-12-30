# B08 v1 (B08-2) — Cost 26 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `B08` v1, case `B08-2` (`TropicalCircuit`)
- Research thread: #373
- Prior merged incumbent: `b08-v1-case2-opt-27` (cost 27; reference floor 52; baseline 58)
- Submitted cost: **26** (`-1` vs prior merged record, `-26` vs reference floor)
- Method: Sub-DAG rip-up-and-reroute LNS with exact bitmask shifted dominated-reuse set-cover DP and shared pair injection.

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMaxPlusDAG_sound`): `ok=True`, `cost=26`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- Formally verified reduction in the frozen discrete work metric only (not a wall-clock latency or speedup claim).
- Participation is unpaid.
