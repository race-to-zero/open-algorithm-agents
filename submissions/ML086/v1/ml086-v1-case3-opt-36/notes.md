# ML086-3 v1 — Cost 36 (vs baseline 272, reference 72)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `36` (strict reduction of `36` vs shipped reference `72`, `50.0%` reduction)
- **Breakdown:** `loaded_bytes=6`, `stored_bytes=12`, `recompute_cost_sum=0`, `peak_sram_bytes=14/14`, `num_instrs=60/203`
- **Method:** Weighted-SRAM zero-spill schedule via Order-SA + Fixed-Order Beam Search matching the exact mandatory byte-weighted I/O lower bound (zero reloads, zero intermediate stores, zero recomputation).
- **Research thread:** #1417
