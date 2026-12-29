# ML052-3 v1 — Cost 86 (vs baseline 584, reference 278)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `86` (strict reduction of `192` vs shipped reference `278`, `69.1%` reduction)
- **Breakdown:** loaded_bytes=`29`, stored_bytes=`14`, recompute_cost_sum=`0`, peak_sram_bytes=`24/24`, num_instrs=`129/373`
- **Method:** Weighted-SRAM QKV+RoPE+attention fusion schedule optimized via Order-SA and multi-eviction Fixed-Order Beam Search. Maximizes reuse of shared projection weights and RoPE factors in SRAM and eliminates redundant intermediate HBM spills.
- **Research thread:** #1237
