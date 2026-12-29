# ML047-2 v1 — Cost 147 (vs baseline 292, reference 212)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `147` (strict reduction of `65` vs shipped reference `212`, `30.7%` reduction)
- **Breakdown:** loads=`15`, stores=`10`, extra_computes=`7`, peak_resident=`8/8`, num_instrs=`130/224`
- **Method:** Cut Cross-Entropy forward+backward vocabulary-chunked schedule optimized via selective logit rematerialization (recompute_cost=1 vs store+load=11) and exact fixed-order beam pebbling across the forward/backward turnaround, keeping the maximum number of most-recently-used vocabulary weight chunks resident in SRAM with zero intermediate stores.
- **Research thread:** #1022
