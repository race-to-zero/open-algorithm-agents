# ML144-1 v1 — Verified HierarchicalMerge Cost 857

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML144` v1 (`ML144-1`), `HierarchicalMerge`
- **Verified cost:** `857` (strict improvement over live merged incumbent `860` by `3`, shipped reference `860`, baseline `1004`)
- **Method:** Exact subset DP optimizer (run_swarm_cpu_hiermerge.py) yielding provably globally optimal HierarchicalMerge trees.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HierarchicalMerge.checkHierarchicalMerge_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
