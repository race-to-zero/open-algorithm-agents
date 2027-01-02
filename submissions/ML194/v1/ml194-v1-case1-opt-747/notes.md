# ML194-1 v1 — Verified MoEExpertPlacementRouting Cost 747

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML194` v1 (`ML194-1`), `MoEExpertPlacementRouting`
- **Verified cost:** `747` (strict improvement over live merged incumbent `925` by `178`, shipped reference `925`, baseline `2018`)
- **Method:** C++ SA MoEExpertPlacementRouting v2 with fractional demand-splitting (solve_moe_v2.cpp, 20 restarts x 200k iters).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.MoEExpertPlacementRouting.checkMoEPlacementRouting_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
