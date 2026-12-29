# ML052-2 v1 — Cost 88 (vs baseline 404, reference 260)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `88` (strict reduction of `172` vs shipped reference `260`, `66.2%` reduction)
- **Breakdown:** loaded_bytes=`30`, stored_bytes=`14`, recompute_cost_sum=`0`, peak_sram_bytes=`15/15`, num_instrs=`105/314`
- **Method:** Fused QKV+RoPE phase-split schedule ({j=0,1} then {j=2}) computing all Q tiles upfront with zero Wq reloads and zero recomputation.
- **Research thread:** #1237
