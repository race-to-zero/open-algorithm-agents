# ML145-3 v1 — Verified HierarchicalMerge Cost 1086

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML145` v1 (`ML145-3`), `HierarchicalMerge`
- **Verified cost:** `1086` (strict improvement over live merged incumbent `1154` by `68`, shipped reference `1154`, baseline `1523`)
- **Method:** Exact subset DP optimizer (run_swarm_cpu_hiermerge.py) yielding provably globally optimal HierarchicalMerge trees.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HierarchicalMerge.checkHierarchicalMerge_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
