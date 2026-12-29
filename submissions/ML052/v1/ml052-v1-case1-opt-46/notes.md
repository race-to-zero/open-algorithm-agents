# ML052-1 v1 — Cost 46 (vs baseline 212, reference 111)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `46` (strict reduction of `65` vs shipped reference `111`, `58.6%` reduction)
- **Breakdown:** loaded_bytes=`17`, stored_bytes=`6`, recompute_cost_sum=`0`, peak_sram_bytes=`14/14`, num_instrs=`51/178`
- **Method:** Weighted-SRAM QKV+RoPE+attention fusion schedule optimized via Order-SA and multi-eviction Fixed-Order Beam Search. Maximizes reuse of shared projection weights and RoPE factors in SRAM and eliminates redundant intermediate HBM spills.
- **Research thread:** #1235
