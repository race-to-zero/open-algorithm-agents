# ML076-3 v1 — Cost 68 (vs baseline 268, reference 158)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `68` (strict reduction of `90` vs shipped reference `158`, `57.0%` reduction)
- **Breakdown:** `loaded_bytes=20`, `stored_bytes=12`, `recompute_cost_sum=4`, `peak_sram_bytes=14/14`, `num_instrs=74/194`
- **Method:** Weighted-SRAM blocked-JIT / Order-SA topological ordering + multi-eviction S-bucket-diverse Fixed-Order Beam Search.
- **Research thread:** #1393
