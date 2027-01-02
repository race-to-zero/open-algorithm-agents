# ML210-3 v1 — Verified HadamardOrthogonalCircuit Cost 3458

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML210` v1 (`ML210-3`), `HadamardOrthogonalCircuit`
- **Verified cost:** `3458` (strict improvement over live merged incumbent `4500` by `1042`, shipped reference `4500`, baseline `27960`)
- **Method:** RTX 3050 CUDA parallel SA (solve_hadamard_gpu.cu, 2,048 trajectories x 10 rounds x 2,000 steps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HadamardOrthogonalCircuit.checkHadamardOrthogonal_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
