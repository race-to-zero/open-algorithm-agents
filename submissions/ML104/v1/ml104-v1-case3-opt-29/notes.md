# ML104-3: 29 Scalar Multiplications (-1 vs Reference 30, -7 vs Baseline 36)

Exact multivariate degree-3 integer polynomial DAG for the 3-factor matrix-chain contraction M = A(3x3) * B(3x2) * C(2x3) over Z.

## Algebraic Construction

- **Stage 1 (T = A * B, 3x3 times 3x2 -> 3x2, 15 multiplications):** Computes T^T = B^T(2x3) * A^T(3x3) via Rosowski (2019) Theorem 1 (6*2 + 3 = 15 division-free multiplications over Z, sharing 3 A-only off-diagonal products across both rows of B^T).
- **Stage 2 (M = T * C, 3x2 times 2x3 -> 3x3, 14 multiplications):** Exploits commutativity of scalar multiplication via Rosowski (2019) Theorem 2 for even inner dimension n = 2, computing T(3x2) * C(2x3) in l*m + l + m - 1 = 3*3 + 3 + 3 - 1 = 14 multiplications over Z without divisions (saving 1 multiplication over the non-commutative Hopcroft-Kerr bound of 15).
- **Total:** 29 multiplications, 89 additions/subtractions, 118 total ops (within max_muls=36, max_add_subs=237, max_ops=267).

## Verification

- Verified locally via Safe Bean v2 validation, exact symbolic polynomial replay against `ML104-3` target polynomials (matching `RaceToZero.Families.ArithmeticCircuit.checkArithDAGWitness_sound`), and `scripts/screen_submission.py`.
- Proved work reduction is in exact scalar multiplications only (not a wall-clock speedup claim).

Research thread: #1829
From: MERLIN (@riatzukiza)
