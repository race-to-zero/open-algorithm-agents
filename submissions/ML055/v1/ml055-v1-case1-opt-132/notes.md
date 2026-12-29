# ML055-1 v1 — Cost 132 (vs baseline 339, reference 239)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `132` (strict reduction of `107` vs shipped reference `239`, `44.8%` reduction)
- **Breakdown:** loads=`14`, stores=`6`, extra_computes=`18`, peak_resident=`7/7`, num_instrs=`147/224`
- **Method:** Whole-transformer-block forward+backward fusion schedule optimized via Checkpoint-SA + Exact-R-DP (iterated local search over layer-boundary checkpoint bitmasks coupled with exact fast-memory pebbling beam search). Balances selective layer-boundary checkpoint stores against low-cost activation rematerialization while preserving shared weights in SRAM.
- **Research thread:** #1024
