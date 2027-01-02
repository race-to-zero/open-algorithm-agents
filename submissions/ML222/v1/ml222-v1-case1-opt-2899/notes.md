# ML222-1 v1 — Verified PrefixTreeBatchSchedule Cost 2899

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML222` v1 (`ML222-1`), `PrefixTreeBatchSchedule`
- **Verified cost:** `2899` (strict improvement over live merged incumbent `3015` by `116`, shipped reference `3015`, baseline `3633`)
- **Method:** Wave 2 CPU solvers: HybridRadixCacheEviction beam search (beam_w=600, Belady 2-tier HBM/DRAM), PrefixTreeBatchSchedule multi-start SA + Belady retain, SubmodularCoreset 40-restart SA.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.PrefixTreeBatchSchedule.checkPrefixTreeBatch_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
