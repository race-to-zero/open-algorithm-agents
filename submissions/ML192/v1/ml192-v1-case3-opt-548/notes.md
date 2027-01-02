# ML192-3 v1 — Verified MoEExpertPlacementRouting Cost 548

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML192` v1 (`ML192-3`), `MoEExpertPlacementRouting`
- **Verified cost:** `548` (strict improvement over live merged incumbent `719` by `171`, shipped reference `719`, baseline `1485`)
- **Method:** Exact branch-and-bound e-graph extraction (solve_egraph.cpp) and C++ SA integral expert placement/routing (solve_moe.cpp, iters=40000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.MoEExpertPlacementRouting.checkMoEPlacementRouting_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
