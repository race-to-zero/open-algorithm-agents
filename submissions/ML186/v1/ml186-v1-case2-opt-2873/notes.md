# ML186-2 v1 — Verified NMChannelPermMask Cost 2873

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML186` v1 (`ML186-2`), `NMChannelPermMask`
- **Verified cost:** `2873` (strict improvement over live merged incumbent `2877` by `4`, shipped reference `2877`, baseline `8172`)
- **Method:** RTX 3050 CUDA parallel SA (solve_nmperm_gpu.cu, 2,048 trajectories x 8 rounds x 2,500 cross-block swaps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.NMChannelPermMask.checkNMChannelPermMask_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
