# ML054-3 v1 — Cost 142 (vs baseline 464, reference 154)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `142` (strict reduction of `12` vs shipped reference `154`, `7.8%` reduction)
- **Breakdown:** loaded_bytes=`55`, stored_bytes=`16`, recompute_cost_sum=`0`, peak_sram_bytes=`13/13`, num_instrs=`134/304`
- **Method:** Exact single-block Dijkstra over all 16 shared-input SRAM transition states + multi-block DP (zero intermediate stores, zero recomputation).
- **Research thread:** #1240
