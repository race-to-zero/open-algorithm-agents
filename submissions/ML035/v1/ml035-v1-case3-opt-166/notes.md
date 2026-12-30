# ML035-3 v1 — Cost 166 (vs baseline 493, reference 235)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `166` (strict reduction of `69` vs shipped reference `235`, `29.4%` reduction)
- **Breakdown:** `op_count=166/509`, `circuit_depth=8/32`, `peak_l1_norm=30/62`
- **Method:** Bit-Plane CSD (Canonical Signed Digit) decomposition + joint signed CSE + Horner/shift assembly + Sub-DAG Rip-Up-and-Reroute LNS + single-fanout peephole elimination.
- **Research thread:** #1351


## In-place Polish Update

- Deep `quant_lns_v2` polish reduced verified cost in place from `166` to `165` (`-1`, `-70` vs reference `235`).
