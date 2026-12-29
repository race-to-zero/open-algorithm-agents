# ML054-3 v1 — Cost 148 (vs baseline 464, reference 154)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `148` (strict reduction of `6` vs shipped reference `154`, `3.9%` reduction)
- **Breakdown:** loaded_bytes=`55`, stored_bytes=`16`, recompute_cost_sum=`6`, peak_sram_bytes=`13/13`, num_instrs=`146/304`
- **Method:** Weighted-SRAM Order-SA + multi-eviction S-bucket-diverse Fixed-Order Beam Search + Checkpoint Hill Climbing.
- **Research thread:** #1240
