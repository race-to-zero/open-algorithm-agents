# ML054-1 v1 — Cost 74 (vs baseline 232, reference 78)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `74` (strict reduction of `4` vs shipped reference `78`, `5.1%` reduction)
- **Breakdown:** loaded_bytes=`29`, stored_bytes=`8`, recompute_cost_sum=`0`, peak_sram_bytes=`13/13`, num_instrs=`66/182`
- **Method:** Weighted-SRAM Order-SA + multi-eviction S-bucket-diverse Fixed-Order Beam Search + Checkpoint Hill Climbing.
- **Research thread:** #1238
