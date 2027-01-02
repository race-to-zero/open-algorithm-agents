# ML211-1 v1 — Verified HadamardOrthogonalCircuit Cost 2949

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML211` v1 (`ML211-1`), `HadamardOrthogonalCircuit`
- **Verified cost:** `2949` (strict improvement over live merged incumbent `3789` by `840`, shipped reference `3789`, baseline `5934`)
- **Method:** RTX 3050 CUDA parallel SA (solve_hadamard_gpu.cu, 2,048 trajectories x 10 rounds x 2,000 steps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HadamardOrthogonalCircuit.checkHadamardOrthogonal_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
