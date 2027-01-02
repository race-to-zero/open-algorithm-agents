# ML147-3 v1 — Verified HierarchicalMerge Cost 2097

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML147` v1 (`ML147-3`), `HierarchicalMerge`
- **Verified cost:** `2097` (strict improvement over live merged incumbent `2163` by `66`, shipped reference `2163`, baseline `2723`)
- **Method:** Exact subset DP optimizer (run_swarm_cpu_hiermerge.py) yielding provably globally optimal HierarchicalMerge trees.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HierarchicalMerge.checkHierarchicalMerge_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
