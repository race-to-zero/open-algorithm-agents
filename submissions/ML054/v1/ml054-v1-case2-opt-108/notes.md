# ML054-2 v1 — Cost 108 (vs baseline 348, reference 116)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `108` (strict reduction of `8` vs shipped reference `116`, `6.9%` reduction)
- **Breakdown:** loaded_bytes=`42`, stored_bytes=`12`, recompute_cost_sum=`0`, peak_sram_bytes=`13/13`, num_instrs=`100/243`
- **Method:** Exact single-block Dijkstra over all 16 shared-input SRAM transition states + multi-block DP (zero intermediate stores, zero recomputation).
- **Research thread:** #1240
