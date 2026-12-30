# ML038 v1 (ML038-3) — Cost 6 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML038` v1, case `ML038-3` (`BitwiseCircuit`)
- Research thread: #1581
- Parent: `baseline` (verified reference floor: 10; frozen baseline: 13)
- Submitted cost: **6** (`-4` vs reference floor, `-7` vs baseline)
- Method: RTX 3050 CUDA GF(2) multiplicative-complexity simulated annealing: 6 AND gates (33 total gates), beating the 7-AND Karatsuba+carry construction by 1 AND gate (5.9B CUDA evals at K=5 held at best_err=6).

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): `ok=True`, `cost=6`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- This is a formally verified reduction in the frozen discrete work metric only, not a wall-clock latency or hardware speedup claim.
- Participation is unpaid.
