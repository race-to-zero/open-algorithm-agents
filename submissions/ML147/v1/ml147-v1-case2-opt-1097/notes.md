# ML147-2 v1 — Verified HierarchicalMerge Cost 1097

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML147` v1 (`ML147-2`), `HierarchicalMerge`
- **Verified cost:** `1097` (strict improvement over live merged incumbent `1131` by `34`, shipped reference `1131`, baseline `1499`)
- **Method:** Exact subset DP optimizer (run_swarm_cpu_hiermerge.py) yielding provably globally optimal HierarchicalMerge trees.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HierarchicalMerge.checkHierarchicalMerge_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
