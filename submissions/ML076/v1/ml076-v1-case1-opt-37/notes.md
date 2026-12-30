# ML076-1 v1 — Cost 37 (vs baseline 160, reference 65)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `37` (strict reduction of `28` vs shipped reference `65`, `43.1%` reduction)
- **Breakdown:** `loaded_bytes=10`, `stored_bytes=8`, `recompute_cost_sum=1`, `peak_sram_bytes=14/14`, `num_instrs=36/136`
- **Method:** Weighted-SRAM blocked-JIT / Order-SA topological ordering + multi-eviction S-bucket-diverse Fixed-Order Beam Search.
- **Research thread:** #1391
