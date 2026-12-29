# ML020-1 v1 — Cost 100 (vs baseline 432, reference 144)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `100` (strict reduction of `44` vs shipped reference `144`, `30.6%` reduction)
- **Breakdown:** loaded_bytes=`38`, stored_bytes=`12`, recompute_cost_sum=`0`, peak_sram_bytes=`14/14`, num_instrs=`104/269`
- **Method:** Exact single-block Dijkstra over all 16 shared-{Q0,Q1,dO0,dO1} SRAM transition states + multi-block DP (zero intermediate stores, zero recomputation).
- **Research thread:** #1204
