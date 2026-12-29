# ML020-2 v1 — Cost 140 (vs baseline 576, reference 192)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `140` (strict reduction of `52` vs shipped reference `192`, `27.1%` reduction)
- **Breakdown:** loaded_bytes=`52`, stored_bytes=`18`, recompute_cost_sum=`0`, peak_sram_bytes=`14/14`, num_instrs=`135/339`
- **Method:** Weighted-SRAM GQA backward schedule optimized via output-partition ALAP topological ordering, Order-SA, and multi-eviction S-bucket-diverse Fixed-Order Beam Search. Minimizes byte-weighted HBM reloads across grouped query heads while keeping shared KV tiles resident.
- **Research thread:** #1203
