# ML147-1 v1 — Verified HierarchicalMerge Cost 760

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML147` v1 (`ML147-1`), `HierarchicalMerge`
- **Verified cost:** `760` (strict improvement over live merged incumbent `766` by `6`, shipped reference `766`, baseline `909`)
- **Method:** Exact subset DP optimizer (run_swarm_cpu_hiermerge.py) yielding provably globally optimal HierarchicalMerge trees.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HierarchicalMerge.checkHierarchicalMerge_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
