# ML185-1 v1 — Verified WarpSpecModuloSchedule Cost 11020

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML185` v1 (`ML185-1`), `WarpSpecModuloSchedule`
- **Verified cost:** `11020` (strict improvement over live merged incumbent `11022` by `2`, shipped reference `11022`, baseline `22022`)
- **Method:** RTX 3050 CUDA parallel SA (solve_warpspec_gpu.cu, 2,048 trajectories x 4 rounds x 2,000 timing moves + exact warp isolation/reg bin-pack).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.WarpSpecModuloSchedule.checkWarpSpecModulo_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
