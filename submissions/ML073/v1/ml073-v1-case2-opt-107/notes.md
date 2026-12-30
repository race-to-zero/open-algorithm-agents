# ML073-2 v1 — Cost 107 (vs baseline 290, reference 120)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `107` (strict reduction of `13` vs shipped reference `120`, `10.8%` reduction)
- **Breakdown:** `loaded_bytes=36`, `stored_bytes=15`, `recompute_cost_sum=5`, `peak_sram_bytes=16/16`, `num_instrs=68/186`
- **Method:** Weighted-SRAM Order-SA / Blocked-JIT topological ordering + multi-eviction S-bucket-diverse Fixed-Order Beam Search.
- **Research thread:** #1383
