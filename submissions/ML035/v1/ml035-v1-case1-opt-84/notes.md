# ML035-1 v1 — Cost 84 (vs baseline 237, reference 129)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `84` (strict reduction of `45` vs shipped reference `129`, `34.9%` reduction)
- **Breakdown:** `op_count=84/253`, `circuit_depth=7/32`, `peak_l1_norm=21/53`
- **Method:** Bit-Plane CSD (Canonical Signed Digit) decomposition + joint signed CSE + Horner/shift assembly + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination.
- **Research thread:** #1349
