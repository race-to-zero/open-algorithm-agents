# ML109-2 (v1) — Cost 89 (vs reference 93, baseline 123)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `89` linear add/sub ops (strict reduction of `4` / `-4.3%` vs reference `93`, and `-34` vs baseline `123`)
- **Local verification:** `validate_sbean`, `ArithmeticCircuitChecker.verify_linear_dag` (`cost=89/155`, `max_l1=48`), and `screen_submission.py` passed (pending Lean 4.14.0 CI replay).
- **Method:** Seeded from the frozen reference circuit and optimized via C++ `lineardag_seeded_lns_v2` (exact 1/2-op single-node MFFC rewriting, joint 2/3-root antichain MFFC sub-DAG resynthesis, and ping-pong Tellegen transposition `W <-> W^T`).
- **Research thread:** #1831
