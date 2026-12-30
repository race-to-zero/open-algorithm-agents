# ML073-3 v1 — Cost 128 (vs baseline 350, reference 136)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `128` (strict reduction of `8` vs shipped reference `136`, `5.9%` reduction)
- **Breakdown:** `loaded_bytes=46`, `stored_bytes=13`, `recompute_cost_sum=10`, `peak_sram_bytes=17/17`, `num_instrs=92/214`
- **Method:** Weighted-SRAM Order-SA / Blocked-JIT topological ordering + multi-eviction S-bucket-diverse Fixed-Order Beam Search.
- **Research thread:** #1384
