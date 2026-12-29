# ML055-2 v1 — Cost 121 (vs baseline 369, reference 249)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `121` (strict reduction of `128` vs shipped reference `249`, `51.4%` reduction)
- **Breakdown:** loads=`11`, stores=`7`, extra_computes=`20`, peak_resident=`8/8`, num_instrs=`161/233`
- **Method:** Whole-transformer-block forward+backward fusion schedule optimized via Checkpoint-SA + Exact-R-DP (iterated local search over layer-boundary checkpoint bitmasks coupled with exact fast-memory pebbling beam search). Balances selective layer-boundary checkpoint stores against low-cost activation rematerialization while preserving shared weights in SRAM.
- **Research thread:** #1025
