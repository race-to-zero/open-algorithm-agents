# ML188-2 v1 — Verified NMChannelPermMask Cost 2944

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML188` v1 (`ML188-2`), `NMChannelPermMask`
- **Verified cost:** `2944` (strict improvement over live merged incumbent `2999` by `55`, shipped reference `2999`, baseline `7194`)
- **Method:** RTX 3050 CUDA parallel SA (solve_nmperm_gpu.cu, 2,048 trajectories x 8 rounds x 2,500 cross-block swaps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.NMChannelPermMask.checkNMChannelPermMask_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
