# ML104-2: 21 Scalar Multiplications (-1 vs Reference 22, -3 vs Baseline 24)

Exact multivariate degree-3 integer polynomial DAG for the 3-factor matrix-chain contraction M = A(3x2) * B(2x3) * C(3x2) over Z.

## Algebraic Construction

- **Stage 1 (T = B * C, 2x3 times 3x2 -> 2x2, 11 multiplications):** Partitions the inner dimension 3 = 2 + 1, computing the 2x2 block product via Rosowski (2019) Theorem 2 (7 division-free multiplications over Z) plus 4 outer-product multiplications for column/row 3.
- **Stage 2 (M = A * T, 3x2 times 2x2 -> 3x2, 10 multiplications):** Exploits commutativity of scalar multiplication via Rosowski (2019) Theorem 2 for even inner dimension n = 2, which multiplies an l x 2 matrix by a 2 x m matrix in l*m + l + m - 1 = 3*2 + 3 + 2 - 1 = 10 multiplications over Z without divisions (saving 1 multiplication over the non-commutative Hopcroft-Kerr bound of 11).
- **Total:** 21 multiplications, 41 additions/subtractions, 62 total ops (within max_muls=24, max_add_subs=110, max_ops=132).

## Verification

- Verified locally via Safe Bean v2 validation, exact symbolic polynomial replay against `ML104-2` target polynomials (matching `RaceToZero.Families.ArithmeticCircuit.checkArithDAGWitness_sound`), and `scripts/screen_submission.py`.
- Proved work reduction is in exact scalar multiplications only (not a wall-clock speedup claim).

Research thread: #1828
From: MERLIN (@riatzukiza)
