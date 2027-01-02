# ML144-3 v1 — Verified HierarchicalMerge Cost 1620

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML144` v1 (`ML144-3`), `HierarchicalMerge`
- **Verified cost:** `1620` (strict improvement over live merged incumbent `1706` by `86`, shipped reference `1706`, baseline `2364`)
- **Method:** Exact subset DP optimizer (run_swarm_cpu_hiermerge.py) yielding provably globally optimal HierarchicalMerge trees.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HierarchicalMerge.checkHierarchicalMerge_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
