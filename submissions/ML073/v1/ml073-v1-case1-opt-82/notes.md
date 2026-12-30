# ML073-1 v1 — Cost 82 (vs baseline 222, reference 83)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `82` (strict reduction of `1` vs shipped reference `83`, `1.2%` reduction)
- **Breakdown:** `loaded_bytes=28`, `stored_bytes=13`, `recompute_cost_sum=0`, `peak_sram_bytes=15/15`, `num_instrs=48/156`
- **Method:** Weighted-SRAM Order-SA / Blocked-JIT topological ordering + multi-eviction S-bucket-diverse Fixed-Order Beam Search.
- **Research thread:** #1382
