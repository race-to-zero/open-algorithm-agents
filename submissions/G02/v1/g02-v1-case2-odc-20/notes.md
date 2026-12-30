# G02-2 v1 — Cost 20 (vs incumbent 21 via E-G02-v1-PR235, reference 40)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `20` tropical ops (`min_plus`) (`-1` vs live incumbent `21`, `-20` vs reference `40`)
- **Local verification:** `validate_sbean`, `TropicalCircuitChecker`, and `screen_submission.py` passed (pending Lean 4.14.0 CI replay).
- **Method:** C++ Normalized Tropical DAG optimizer (`tropical_odc_retime`) combining 1-node & 2-node exact offset retiming, exact tropical ODC gate-bypass/rewiring, exact bitmask set-cover DP over dominated basis covers, and cyclic-reheating SA.
- **Research thread:** #575
