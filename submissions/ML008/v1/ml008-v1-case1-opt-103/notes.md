# ML008-1 v1 — Cost 103 (vs baseline 237, reference 152)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `103` (strict reduction of `49` vs shipped reference `152`, `32.2%` reduction)
- **Breakdown:** `op_count=103/253`, `circuit_depth=9/32`, `peak_l1_norm=66/98`
- **Method:** Bit-Plane CSD (Canonical Signed Digit) decomposition + joint signed CSE + Horner/shift assembly + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination.
- **Research thread:** #1319
