# ML227-2 v1 — Verified SubmodularCoreset Cost 596

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML227` v1 (`ML227-2`), `SubmodularCoreset`
- **Verified cost:** `596` (strict improvement over live merged incumbent `605` by `9`, shipped reference `605`, baseline `2311`)
- **Method:** Wave 2 CPU solvers: HybridRadixCacheEviction beam search (beam_w=600, Belady 2-tier HBM/DRAM), PrefixTreeBatchSchedule multi-start SA + Belady retain, SubmodularCoreset 40-restart SA.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.SubmodularCoreset.checkSubmodularCoreset_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
