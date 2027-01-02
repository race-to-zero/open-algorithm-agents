# ML144-2 v1 — Verified HierarchicalMerge Cost 1182

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML144` v1 (`ML144-2`), `HierarchicalMerge`
- **Verified cost:** `1182` (strict improvement over live merged incumbent `1184` by `2`, shipped reference `1184`, baseline `1646`)
- **Method:** Exact subset DP optimizer (run_swarm_cpu_hiermerge.py) yielding provably globally optimal HierarchicalMerge trees.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HierarchicalMerge.checkHierarchicalMerge_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
