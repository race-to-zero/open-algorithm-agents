# ML210-1 v1 — Verified HadamardOrthogonalCircuit Cost 1770

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML210` v1 (`ML210-1`), `HadamardOrthogonalCircuit`
- **Verified cost:** `1770` (strict improvement over live merged incumbent `2336` by `566`, shipped reference `2336`, baseline `14448`)
- **Method:** RTX 3050 CUDA parallel SA (solve_hadamard_gpu.cu, 2,048 trajectories x 10 rounds x 2,000 steps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HadamardOrthogonalCircuit.checkHadamardOrthogonal_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
