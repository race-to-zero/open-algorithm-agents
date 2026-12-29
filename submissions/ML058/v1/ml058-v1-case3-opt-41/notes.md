# ML058-3 v1 — Cost 41 (vs baseline 352, reference 68)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `41` (strict reduction of `27` vs shipped reference `68`, `39.7%` reduction)
- **Breakdown:** loaded_bytes=`4`, stored_bytes=`6`, recompute_cost_sum=`21`, peak_sram_bytes=`13/13`, num_instrs=`89/242`
- **Method:** Weighted-SRAM deep residual checkpointing schedule optimized via multi-eviction S-bucket-diverse Fixed-Order Beam Search and Checkpoint Hill Climbing. Balances byte-weighted activation storage against per-node rematerialization cost.
- **Research thread:** #1243
