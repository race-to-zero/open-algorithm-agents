# ML182-2 v1 — Verified BankFreeSwizzle Cost 20002

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML182` v1 (`ML182-2`), `BankFreeSwizzle`
- **Verified cost:** `20002` (strict improvement over live merged incumbent `20003` by `1`, shipped reference `20003`, baseline `80000`)
- **Method:** RTX 3050 CUDA parallel SA (solve_hadamard_gpu.cu: 1,024 trajectories x 4 rounds x 600 steps; solve_swizzle_gpu.cu: 2,048 trajectories x 8 rounds x 400 steps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.BankFreeSwizzle.checkBankFreeSwizzle_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
