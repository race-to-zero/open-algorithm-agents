# ML072-2 v1 — Cost 10 (vs incumbent 11 via E-ML072-v1-PR1536, reference 46)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `10` linear add/sub ops (strict reduction of `1` vs live incumbent `11` and `36` vs reference `46`)
- **Local verification:** `validate_sbean`, `ArithmeticCircuitChecker.verify_linear_dag` (cost `10` / max_ops `102`), and `screen_submission.py` passed (pending Lean 4.14.0 CI replay).
- **Method:** C++ seeded LinearDAG optimizer (`lineardag_seeded_lns_v2`) combining exact 1/2-op single-node MFFC rewriting, joint multi-node (2/3-root antichain) MFFC sub-DAG resynthesis, and TFO rip-up-and-reroute LNS.
- **Research thread:** #1380
