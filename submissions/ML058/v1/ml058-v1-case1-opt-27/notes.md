# ML058-1 v1 — Cost 27 (vs baseline 172, reference 32)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `27` (strict reduction of `5` vs shipped reference `32`, `15.6%` reduction)
- **Breakdown:** loaded_bytes=`4`, stored_bytes=`6`, recompute_cost_sum=`7`, peak_sram_bytes=`11/11`, num_instrs=`43/152`
- **Method:** Weighted-SRAM deep residual checkpointing schedule optimized via multi-eviction S-bucket-diverse Fixed-Order Beam Search and Checkpoint Hill Climbing. Balances byte-weighted activation storage against per-node rematerialization cost.
- **Research thread:** #1241
