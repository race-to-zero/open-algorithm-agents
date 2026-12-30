# ML008-3 v1 — Cost 232 (vs baseline 468, reference 298)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `232` (strict reduction of `66` vs shipped reference `298`, `22.1%` reduction)
- **Breakdown:** `op_count=232/484`, `circuit_depth=7/32`, `peak_l1_norm=105/137`
- **Method:** Bit-Plane CSD (Canonical Signed Digit) decomposition + joint signed CSE + Horner/shift assembly + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination.
- **Research thread:** #1321
