# ML192-1 v1 — Verified MoEExpertPlacementRouting Cost 227

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML192` v1 (`ML192-1`), `MoEExpertPlacementRouting`
- **Verified cost:** `227` (strict improvement over live merged incumbent `259` by `32`, shipped reference `259`, baseline `518`)
- **Method:** C++ SA MoEExpertPlacementRouting v2 with fractional demand-splitting (solve_moe_v2.cpp, iters=35000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.MoEExpertPlacementRouting.checkMoEPlacementRouting_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
