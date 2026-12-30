# ML008-2 v1 — Cost 176 (vs baseline 364, reference 243)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `176` (strict reduction of `67` vs shipped reference `243`, `27.6%` reduction)
- **Breakdown:** `op_count=176/380`, `circuit_depth=7/32`, `peak_l1_norm=89/121`
- **Method:** Bit-Plane CSD (Canonical Signed Digit) decomposition + joint signed CSE + Horner/shift assembly + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination.
- **Research thread:** #1320
