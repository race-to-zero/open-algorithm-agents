# ML076-2 v1 — Cost 53 (vs baseline 212, reference 107)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `53` (strict reduction of `54` vs shipped reference `107`, `50.5%` reduction)
- **Breakdown:** `loaded_bytes=16`, `stored_bytes=10`, `recompute_cost_sum=1`, `peak_sram_bytes=14/14`, `num_instrs=57/160`
- **Method:** Weighted-SRAM blocked-JIT / Order-SA topological ordering + multi-eviction S-bucket-diverse Fixed-Order Beam Search.
- **Research thread:** #1392
