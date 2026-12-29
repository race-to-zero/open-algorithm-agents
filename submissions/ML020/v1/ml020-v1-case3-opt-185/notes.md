# ML020-3 v1 — Cost 185 (vs baseline 720, reference 240)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `185` (strict reduction of `55` vs shipped reference `240`, `22.9%` reduction)
- **Breakdown:** loaded_bytes=`68`, stored_bytes=`24`, recompute_cost_sum=`1`, peak_sram_bytes=`14/14`, num_instrs=`176/409`
- **Method:** Weighted-SRAM GQA backward schedule optimized via output-partition ALAP topological ordering, Order-SA, and multi-eviction S-bucket-diverse Fixed-Order Beam Search. Minimizes byte-weighted HBM reloads across grouped query heads while keeping shared KV tiles resident.
- **Research thread:** #1204
