# ML058-2 v1 — Cost 34 (vs baseline 262, reference 45)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `34` (strict reduction of `11` vs shipped reference `45`, `24.4%` reduction)
- **Breakdown:** loaded_bytes=`4`, stored_bytes=`6`, recompute_cost_sum=`14`, peak_sram_bytes=`12/12`, num_instrs=`66/197`
- **Method:** Weighted-SRAM deep residual checkpointing schedule optimized via multi-eviction S-bucket-diverse Fixed-Order Beam Search and Checkpoint Hill Climbing. Balances byte-weighted activation storage against per-node rematerialization cost.
- **Research thread:** #1242
