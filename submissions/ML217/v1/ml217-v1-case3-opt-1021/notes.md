# ML217-3 v1 — Verified HybridRadixCacheEviction Cost 1021

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML217` v1 (`ML217-3`), `HybridRadixCacheEviction`
- **Verified cost:** `1021` (strict improvement over live merged incumbent `1058` by `37`, shipped reference `1058`, baseline `1325`)
- **Method:** Wave 2 CPU solvers: HybridRadixCacheEviction beam search (beam_w=600, Belady 2-tier HBM/DRAM), PrefixTreeBatchSchedule multi-start SA + Belady retain, SubmodularCoreset 40-restart SA.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HybridRadixCacheEviction.checkHybridRadixCache_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
