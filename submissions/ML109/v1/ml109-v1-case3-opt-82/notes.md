# ML109-3 (v1) — Cost 82 (vs reference 138, baseline 200)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `82` linear add/sub ops (strict reduction of `56` / `-40.6%` vs reference `138`, and `-118` vs baseline `200`)
- **Local verification:** `validate_sbean`, `ArithmeticCircuitChecker.verify_linear_dag` (`cost=82/232`, `max_l1=80`), and `screen_submission.py` passed (pending Lean 4.14.0 CI replay).
- **Method:** Exploited row power-of-2 GCD (`gcd=2` on all 8 rows of `W`) and exact Tellegen transposition (`W_half` `8x32` <-> `W_half^T` `32x8`), optimizing the 8-input transposed DAG with our C++ joint multi-node MFFC + LNS solver (`lineardag_seeded_lns_v2`), transposing back, applying final doublings, and running ping-pong Tellegen LNS polishing directly in `W` space.
- **Research thread:** #1832
