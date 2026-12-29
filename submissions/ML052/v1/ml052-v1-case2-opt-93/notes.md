# ML052-2 v1 — Cost 93 (vs baseline 404, reference 260)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `93` (strict reduction of `167` vs shipped reference `260`, `64.2%` reduction)
- **Breakdown:** loaded_bytes=`34`, stored_bytes=`12`, recompute_cost_sum=`1`, peak_sram_bytes=`15/15`, num_instrs=`105/314`
- **Method:** Weighted-SRAM QKV+RoPE+attention fusion schedule optimized via Order-SA and multi-eviction Fixed-Order Beam Search. Maximizes reuse of shared projection weights and RoPE factors in SRAM and eliminates redundant intermediate HBM spills.
- **Research thread:** #1236
