# ML005-3 v1 — Cost 145 (vs incumbent 146 via E-ML005-v1-PR1654, reference 185)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `145` shift-add ops (strict reduction of `1` vs live incumbent `146` and `40` vs reference `185`)
- **Local verification:** `validate_sbean`, `QuantizedLinearChecker` (`depth=8/20`, `peak_l1=9/34`), and `screen_submission.py` passed (pending Lean 4.14.0 CI replay).
- **Method:** C++ QuantizedLinear Sub-DAG Rip-Up-and-Reroute (`quant_lns_v2`) seeded from the latest merged incumbent, combining output-subset and intermediate-node-cluster ripping, CSD/shift basis decomposition, signed CSE re-synthesis, and exact single-fanout peephole elimination.
- **Research thread:** #1005
