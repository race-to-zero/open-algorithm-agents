# ML188-3 v1 — Verified NMChannelPermMask Cost 12232

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML188` v1 (`ML188-3`), `NMChannelPermMask`
- **Verified cost:** `12232` (strict improvement over live merged incumbent `12316` by `84`, shipped reference `12316`, baseline `15702`)
- **Method:** RTX 3050 CUDA parallel SA (solve_nmperm_gpu.cu, 2,048 trajectories x 8 rounds x 2,500 cross-block swaps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.NMChannelPermMask.checkNMChannelPermMask_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
