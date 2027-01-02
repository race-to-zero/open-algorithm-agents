# ML212-1 v1 — Verified HadamardOrthogonalCircuit Cost 3321

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML212` v1 (`ML212-1`), `HadamardOrthogonalCircuit`
- **Verified cost:** `3321` (strict improvement over live merged incumbent `4194` by `873`, shipped reference `4194`, baseline `12094`)
- **Method:** RTX 3050 CUDA parallel SA (solve_hadamard_gpu.cu, 2,048 trajectories x 10 rounds x 2,000 steps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HadamardOrthogonalCircuit.checkHadamardOrthogonal_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
