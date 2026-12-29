# ML052-3 v1 — Cost 75 (vs baseline 584, reference 278)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `75` (strict reduction of `203` vs shipped reference `278`, `73.0%` reduction)
- **Breakdown:** loaded_bytes=`25`, stored_bytes=`8`, recompute_cost_sum=`9`, peak_sram_bytes=`24/24`, num_instrs=`152/373`
- **Method:** 2x2 Q-blocked KV-carry schedule keeping Wq resident through Block 1, carrying (K3,V3) into Block 2, with zero intermediate HBM stores and minimal recomputation.
- **Research thread:** #1237
