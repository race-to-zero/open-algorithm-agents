# ML054-2 v1 — Cost 112 (vs baseline 348, reference 116)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `112` (strict reduction of `4` vs shipped reference `116`, `3.4%` reduction)
- **Breakdown:** loaded_bytes=`42`, stored_bytes=`12`, recompute_cost_sum=`4`, peak_sram_bytes=`13/13`, num_instrs=`108/243`
- **Method:** Weighted-SRAM Order-SA + multi-eviction S-bucket-diverse Fixed-Order Beam Search + Checkpoint Hill Climbing.
- **Research thread:** #1239
