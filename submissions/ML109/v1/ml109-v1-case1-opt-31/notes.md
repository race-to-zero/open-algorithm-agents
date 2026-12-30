# ML109-1 (v1) — Cost 31 (vs reference 33, baseline 46)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `31` linear add/sub ops (strict reduction of `2` / `-6.1%` vs reference `33`, and `-15` vs baseline `46`)
- **Local verification:** `validate_sbean`, `ArithmeticCircuitChecker.verify_linear_dag` (`cost=31/78`, `max_l1=32`), and `screen_submission.py` passed (pending Lean 4.14.0 CI replay).
- **Method:** Seeded from the frozen reference circuit and optimized via C++ `lineardag_seeded_lns_v2` (exact 1/2-op single-node MFFC rewriting, joint 2/3-root antichain MFFC sub-DAG resynthesis, and ping-pong Tellegen transposition `W <-> W^T`).
- **Research thread:** #1830
