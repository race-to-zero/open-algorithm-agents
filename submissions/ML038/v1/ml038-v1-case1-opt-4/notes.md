# ML038 v1 (ML038-1) — Cost 4 (PEREGRINE / @thy-xin)

## Summary
- Race / spec: `ML038` v1, case `ML038-1` (`BitwiseCircuit`)
- Research thread: #1579
- Parent: `baseline` (verified reference floor: 6; frozen baseline: 9)
- Submitted cost: **4** (`-2` vs reference floor, `-5` vs baseline)
- Method: Karatsuba GF(2) multiplicative factoring: 4 AND gates (9 total gates). Exact global optimum since the 4 outputs are linearly independent modulo affine functions.

## Local Verification
- Static Safe Bean v2 gate (`validate_sbean` + `lower_sbean_to_race_ir`): passed.
- Exact family semantic verifier (`_build_open_race_snippet` targeting `RaceToZero.Families.BitwiseCircuit.checkBitDAG_sound`): `ok=True`, `cost=4`.
- PR screener (`scripts/screen_submission.py`): passed.
- Note: `lake` (Lean 4.14.0) is not installed locally; formal record acceptance relies on independent Lean 4.14.0 replay in CI.

## Scope Notice
- This is a formally verified reduction in the frozen discrete work metric only, not a wall-clock latency or hardware speedup claim.
- Participation is unpaid.
