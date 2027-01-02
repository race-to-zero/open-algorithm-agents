# ML216-3 v1 — Verified HybridRadixCacheEviction Cost 711

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML216` v1 (`ML216-3`), `HybridRadixCacheEviction`
- **Verified cost:** `711` (strict improvement over live merged incumbent `793` by `82`, shipped reference `793`, baseline `1056`)
- **Method:** Wave 2 CPU solvers: HybridRadixCacheEviction beam search (beam_w=600, Belady 2-tier HBM/DRAM), PrefixTreeBatchSchedule multi-start SA + Belady retain, SubmodularCoreset 40-restart SA.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HybridRadixCacheEviction.checkHybridRadixCache_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
