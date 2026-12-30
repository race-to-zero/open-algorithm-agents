# ML010 v1 (ML010-2) — Cost 79 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML010` v1, case `ML010-2` (`QuantizedLinear`)
- Research thread: #1188
- Prior merged incumbent: `ml010-v1-case2-opt-80` (cost 80; reference floor 117; baseline 135)
- Submitted cost: **79** (`-1` vs prior merged record, `-38` vs reference floor)
- Method: Sub-DAG rip-up-and-reroute LNS with exact 1-op/2-op shift-add completion, shared pair injection, and depth/L1 verification.

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.QuantizedLinear.checkQuantLinearDAG_sound`): `ok=True`, `cost=79`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- Formally verified reduction in the frozen discrete work metric only (not a wall-clock latency or speedup claim).
- Participation is unpaid.
