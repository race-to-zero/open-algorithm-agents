# ML086-1 v1 — Cost 36 (vs baseline 132, reference 54)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `36` (strict reduction of `18` vs shipped reference `54`, `33.3%` reduction)
- **Breakdown:** `loaded_bytes=6`, `stored_bytes=12`, `recompute_cost_sum=0`, `peak_sram_bytes=13/14`, `num_instrs=36/131`
- **Method:** Weighted-SRAM zero-spill schedule via Order-SA + Fixed-Order Beam Search matching the exact mandatory byte-weighted I/O lower bound (zero reloads, zero intermediate stores, zero recomputation).
- **Research thread:** #1415
