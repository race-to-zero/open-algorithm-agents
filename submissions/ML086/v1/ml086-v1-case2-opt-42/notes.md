# ML086-2 v1 — Cost 42 (vs baseline 210, reference 78)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `42` (strict reduction of `36` vs shipped reference `78`, `46.2%` reduction)
- **Breakdown:** `loaded_bytes=6`, `stored_bytes=15`, `recompute_cost_sum=0`, `peak_sram_bytes=14/14`, `num_instrs=48/169`
- **Method:** Weighted-SRAM zero-spill schedule via Order-SA + Fixed-Order Beam Search matching the exact mandatory byte-weighted I/O lower bound (zero reloads, zero intermediate stores, zero recomputation).
- **Research thread:** #1416
