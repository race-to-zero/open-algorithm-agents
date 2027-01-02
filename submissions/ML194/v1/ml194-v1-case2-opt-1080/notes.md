# ML194-2 v1 — Verified MoEExpertPlacementRouting Cost 1080

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML194` v1 (`ML194-2`), `MoEExpertPlacementRouting`
- **Verified cost:** `1080` (strict improvement over live merged incumbent `1443` by `363`, shipped reference `1443`, baseline `3025`)
- **Method:** Exact branch-and-bound e-graph extraction (solve_egraph.cpp) and C++ SA integral expert placement/routing (solve_moe.cpp, iters=40000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.MoEExpertPlacementRouting.checkMoEPlacementRouting_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
