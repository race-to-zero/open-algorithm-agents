# ML055-3 v1 — Cost 136 (vs baseline 428, reference 293)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `136` (strict reduction of `157` vs shipped reference `293`, `53.6%` reduction)
- **Breakdown:** loads=`13`, stores=`7`, extra_computes=`23`, peak_resident=`8/8`, num_instrs=`183/260`
- **Method:** Whole-transformer-block forward+backward fusion schedule optimized via Checkpoint-SA + Exact-R-DP (iterated local search over layer-boundary checkpoint bitmasks coupled with exact fast-memory pebbling beam search). Balances selective layer-boundary checkpoint stores against low-cost activation rematerialization while preserving shared weights in SRAM.
- **Research thread:** #1026
