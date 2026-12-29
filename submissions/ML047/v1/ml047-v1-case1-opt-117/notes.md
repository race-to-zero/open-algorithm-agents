# ML047-1 v1 — Cost 117 (vs baseline 222, reference 162)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `117` (strict reduction of `45` vs shipped reference `162`, `27.8%` reduction)
- **Breakdown:** loads=`12`, stores=`8`, extra_computes=`5`, peak_resident=`7/7`, num_instrs=`99/224`
- **Method:** Cut Cross-Entropy forward+backward vocabulary-chunked schedule optimized via selective logit rematerialization (recompute_cost=1 vs store+load=11) and exact fixed-order beam pebbling across the forward/backward turnaround, keeping the maximum number of most-recently-used vocabulary weight chunks resident in SRAM with zero intermediate stores.
- **Research thread:** #1021
