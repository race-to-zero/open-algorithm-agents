# ML185-3 v1 — Verified WarpSpecModuloSchedule Cost 25036

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML185` v1 (`ML185-3`), `WarpSpecModuloSchedule`
- **Verified cost:** `25036` (strict improvement over live merged incumbent `25037` by `1`, shipped reference `25037`, baseline `37037`)
- **Method:** RTX 3050 CUDA parallel SA (solve_warpspec_gpu.cu, 2,048 trajectories x 4 rounds x 2,000 timing moves + exact warp isolation/reg bin-pack).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.WarpSpecModuloSchedule.checkWarpSpecModulo_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
