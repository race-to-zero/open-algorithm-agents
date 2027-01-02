# ML187-2 v1 — Verified NMChannelPermMask Cost 1578

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML187` v1 (`ML187-2`), `NMChannelPermMask`
- **Verified cost:** `1578` (strict improvement over live merged incumbent `1586` by `8`, shipped reference `1586`, baseline `5933`)
- **Method:** RTX 3050 CUDA parallel SA (solve_nmperm_gpu.cu, 2,048 trajectories x 8 rounds x 2,500 cross-block swaps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.NMChannelPermMask.checkNMChannelPermMask_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
