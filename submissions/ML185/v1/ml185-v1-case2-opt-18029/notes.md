# ML185-2 v1 — Verified WarpSpecModuloSchedule Cost 18029

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML185` v1 (`ML185-2`), `WarpSpecModuloSchedule`
- **Verified cost:** `18029` (strict improvement over live merged incumbent `18034` by `5`, shipped reference `18034`, baseline `30030`)
- **Method:** RTX 3050 CUDA parallel SA (solve_warpspec_gpu.cu, 2,048 trajectories x 4 rounds x 2,000 timing moves + exact warp isolation/reg bin-pack).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.WarpSpecModuloSchedule.checkWarpSpecModulo_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
