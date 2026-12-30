# G08 v1 (G08-3) — Cost 33 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `G08` v1, case `G08-3` (`TropicalCircuit`)
- Research thread: #419
- Prior merged incumbent: `g08-v1-case3-opt-34` (cost 34; reference floor 72; baseline 74)
- Submitted cost: **33** (`-1` vs prior merged record, `-39` vs reference floor)
- Method: Sub-DAG rip-up-and-reroute LNS with exact bitmask shifted dominated-reuse set-cover DP and shared pair injection.

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.TropicalCircuit.checkMinPlusDAG_sound`): `ok=True`, `cost=33`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- Formally verified reduction in the frozen discrete work metric only (not a wall-clock latency or speedup claim).
- Participation is unpaid.
