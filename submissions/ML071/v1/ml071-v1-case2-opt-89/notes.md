# ML071-2 v1 — Cost 89 (vs baseline 254, reference 107)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `89` (strict reduction of `18` vs shipped reference `107`, `16.8%` reduction)
- **Breakdown:** `loaded_bytes=25`, `stored_bytes=15`, `recompute_cost_sum=9`, `peak_sram_bytes=13/13`, `num_instrs=88/205`
- **Method:** Weighted-SRAM Order-SA / Blocked-JIT topological ordering + multi-eviction S-bucket-diverse Fixed-Order Beam Search.
- **Research thread:** #1377
