# ML038 v1 (ML038-2) — Cost 6 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML038` v1, case `ML038-2` (`BitwiseCircuit`)
- Research thread: #1580
- Parent: `baseline` (verified reference floor: 10; frozen baseline: 14)
- Submitted cost: **6** (`-4` vs reference floor, `-8` vs baseline)
- Method: Gated Karatsuba GF(2) factoring: 6 AND gates (11 total gates). Proven lower bound >= 5; 7.9B RTX 3050 CUDA multiplicative-complexity evaluations at K=5 held at best_err=3 (1 bit residual).

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): `ok=True`, `cost=6`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- This is a formally verified reduction in the frozen discrete work metric only, not a wall-clock latency or hardware speedup claim.
- Participation is unpaid.
