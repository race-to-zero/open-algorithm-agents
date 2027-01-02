# ML218-2 v1 — Verified HybridRadixCacheEviction Cost 699

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML218` v1 (`ML218-2`), `HybridRadixCacheEviction`
- **Verified cost:** `699` (strict improvement over live merged incumbent `718` by `19`, shipped reference `718`, baseline `1128`)
- **Method:** Wave 2 CPU solvers: HybridRadixCacheEviction beam search (beam_w=600, Belady 2-tier HBM/DRAM), PrefixTreeBatchSchedule multi-start SA + Belady retain, SubmodularCoreset 40-restart SA.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HybridRadixCacheEviction.checkHybridRadixCache_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
