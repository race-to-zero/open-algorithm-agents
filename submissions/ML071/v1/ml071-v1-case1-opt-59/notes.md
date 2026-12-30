# ML071-1 v1 — Cost 59 (vs baseline 168, reference 61)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `59` (strict reduction of `2` vs shipped reference `61`, `3.3%` reduction)
- **Breakdown:** `loaded_bytes=16`, `stored_bytes=12`, `recompute_cost_sum=3`, `peak_sram_bytes=12/12`, `num_instrs=56/156`
- **Method:** Weighted-SRAM Order-SA / Blocked-JIT topological ordering + multi-eviction S-bucket-diverse Fixed-Order Beam Search.
- **Research thread:** #1376
