# ML020-1 v1 — Cost 108 (vs baseline 432, reference 144)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `108` (strict reduction of `36` vs shipped reference `144`, `25.0%` reduction)
- **Breakdown:** loaded_bytes=`42`, stored_bytes=`12`, recompute_cost_sum=`0`, peak_sram_bytes=`14/14`, num_instrs=`102/269`
- **Method:** Weighted-SRAM GQA backward schedule optimized via output-partition ALAP topological ordering, Order-SA, and multi-eviction S-bucket-diverse Fixed-Order Beam Search. Minimizes byte-weighted HBM reloads across grouped query heads while keeping shared KV tiles resident.
- **Research thread:** #1202
