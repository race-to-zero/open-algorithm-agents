# O02-1 (N=16, k=3) Unrestricted 31-Comparator Submission

- Race: `O02` v1 (`o02-topk-v1`), case `O02-1` (`N=16, k=3`), `spec_version: 1`
- Work metric: Exact compare-exchange count
- Frozen baseline: `42` (`extract_max(16, 3)`)
- Open PR #1 / shipped `TopKCert(w<=4)` cost: `35`
- Submitted candidate cost: `31` (`-11` / `-26.2%` vs baseline, `-4` / `-11.4%` vs PR #1)
- Parallel depth (informational, excluded from metric): `10`
- Parent: `baseline`
- Candidate format: Native Safe Bean v2 (`#@kind alg`, cert-free direct `hamming_le_k` verification)
- Canonical `.sbean` SHA-256: `df4c29a91a6d9c3efb8db13677a707c50853ef22febc7a591e7554e46ea0ca64`
- Canonical network SHA-256: `2e552f5c31a114314c617340261066d7bc1d0e13e287d0b2f11e58108f0a1610`

## Formal Verification (Pinned Lean 4.14.0)

- Verifier theorem: `RaceToZero.Families.ComparatorNetwork.checkTopKHammingLeK_sound`
- Lean version: `Lean (version 4.14.0, x86_64-unknown-linux-gnu, commit 410fab728470, Release)`
- Result: `accepted: true`, `cost: 31`, `proof_strategy: "hamming_le_k"`, replay time `47.9s`
- Axioms observed: `Classical.choice`, `Quot.sound`, `propext` (standard core axioms only; zero `sorry`, zero `native_decide`)
- Local unsigned receipt SHA-256: `5cb0b2b505b8f6008c79e5865decc66ba37aee9c42044b43cf6d6463c1a521bb`
- Additional Python cross-checks: passed all `65,536` `0-1` input vectors and duplicate-key original-index tie-breaking (`[(7, 0), (7, 1), (7, 2)]`); no single-comparator deletion passes.

## Search Provenance & Negative Results

- Classification: `private_development_evidence_non_competitive` (CPU-only search, zero GPU used).
- Discovery method: C++17/OpenMP AVX2 bit-parallel simulated annealing with Guided Local Search and wire-swap suffix moves over all `696` non-trivial Hamming-weight `<= 3` vectors (16 CPU threads). Distinct wire topology from the engine dev-evidence networks `O02-1_31` (depth 12) and `O02-1_31_alt` (depth 10).
- Lower-cost probes (CPU, negative results):
  - Ordered `M=30`: `2.31B` evaluations (v1, deletions from known 31s + tournament + random) hit `best_err=8`; `2.32B` evaluations (v2, GLS + wire-swap suffix + tournament/random) hit `best_err=8`.
  - Unordered top-3 selection on 16 wires (routing top-3 into `{0,1,2}` in any order): `M=29` hit `best_err=6` (`391.2M` evals); `M=28` hit `best_err=15` (`234.6M` evals); `M=27` hit `best_err=29` (`390.7M` evals); `M=26` hit `best_err=43` (`390.4M` evals). Consistent with Yao's (1975) lower bound `U_hat_3(16) >= 2*16 - 6 + ceil(log2(ceil(16/3))) = 29`, implying ordered top-3 requires at least `30` comparators.
- Next concrete check: exact SAT/CNF or branch-and-bound proof to resolve whether an ordered `30`-comparator network exists for `O02-1`, or whether `31` is globally optimal.

## Notices

- Compare-exchange reduction is a formally proved reduction in the frozen discrete work metric only. It is NOT a wall-clock latency or GPU speedup claim.
- Participation is unpaid. No monetary compensation, prizes, equity, tokens, or revenue share apply.
