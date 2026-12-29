# ML047-3 v1 — Cost 159 (vs baseline 324, reference 229)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `159` (strict reduction of `70` vs shipped reference `229`, `30.6%` reduction)
- **Breakdown:** loads=`16`, stores=`11`, extra_computes=`8`, peak_resident=`9/9`, num_instrs=`144/224`
- **Method:** Cut Cross-Entropy forward+backward vocabulary-chunked schedule optimized via selective logit rematerialization (recompute_cost=1 vs store+load=11) and exact fixed-order beam pebbling across the forward/backward turnaround, keeping the maximum number of most-recently-used vocabulary weight chunks resident in SRAM with zero intermediate stores.
- **Research thread:** #1023
