# ML071-3 v1 — Cost 124 (vs baseline 340, reference 158)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `124` (strict reduction of `34` vs shipped reference `158`, `21.5%` reduction)
- **Breakdown:** `loaded_bytes=34`, `stored_bytes=22`, `recompute_cost_sum=12`, `peak_sram_bytes=14/14`, `num_instrs=119/253`
- **Method:** Weighted-SRAM Order-SA / Blocked-JIT topological ordering + multi-eviction S-bucket-diverse Fixed-Order Beam Search.
- **Research thread:** #1378
