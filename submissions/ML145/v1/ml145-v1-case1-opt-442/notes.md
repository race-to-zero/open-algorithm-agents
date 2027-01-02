# ML145-1 v1 — Verified HierarchicalMerge Cost 442

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML145` v1 (`ML145-1`), `HierarchicalMerge`
- **Verified cost:** `442` (strict improvement over live merged incumbent `463` by `21`, shipped reference `463`, baseline `730`)
- **Method:** Exact subset DP optimizer (run_swarm_cpu_hiermerge.py) yielding provably globally optimal HierarchicalMerge trees.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HierarchicalMerge.checkHierarchicalMerge_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
