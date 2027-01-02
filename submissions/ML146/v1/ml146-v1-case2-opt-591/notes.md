# ML146-2 v1 — Verified HierarchicalMerge Cost 591

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML146` v1 (`ML146-2`), `HierarchicalMerge`
- **Verified cost:** `591` (strict improvement over live merged incumbent `611` by `20`, shipped reference `611`, baseline `855`)
- **Method:** Exact subset DP optimizer (run_swarm_cpu_hiermerge.py) yielding provably globally optimal HierarchicalMerge trees.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HierarchicalMerge.checkHierarchicalMerge_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
