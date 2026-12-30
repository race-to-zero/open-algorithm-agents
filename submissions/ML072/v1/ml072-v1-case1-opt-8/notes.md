# ML072-1 v1 — Cost 8 (vs incumbent 9 via E-ML072-v1-PR1531, reference 23)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `8` linear add/sub ops (strict reduction of `1` vs live incumbent `9` and `15` vs reference `23`)
- **Local verification:** `validate_sbean`, `ArithmeticCircuitChecker.verify_linear_dag` (cost `8` / max_ops `58`), and `screen_submission.py` passed (pending Lean 4.14.0 CI replay).
- **Method:** C++ seeded LinearDAG optimizer (`lineardag_seeded_lns_v2`) combining exact 1/2-op single-node MFFC rewriting, joint multi-node (2/3-root antichain) MFFC sub-DAG resynthesis, and TFO rip-up-and-reroute LNS.
- **Research thread:** #1379
