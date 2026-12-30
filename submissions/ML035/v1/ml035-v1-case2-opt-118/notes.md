# ML035-2 v1 — Cost 118 (vs baseline 371, reference 172)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `118` (strict reduction of `54` vs shipped reference `172`, `31.4%` reduction)
- **Breakdown:** `op_count=118/387`, `circuit_depth=6/32`, `peak_l1_norm=29/61`
- **Method:** Bit-Plane CSD (Canonical Signed Digit) decomposition + joint signed CSE + Horner/shift assembly + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination.
- **Research thread:** #1350
