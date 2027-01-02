# ML212-3 v1 — Verified HadamardOrthogonalCircuit Cost 4319

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML212` v1 (`ML212-3`), `HadamardOrthogonalCircuit`
- **Verified cost:** `4319` (strict improvement over live merged incumbent `6136` by `1817`, shipped reference `6136`, baseline `31303`)
- **Method:** RTX 3050 CUDA parallel SA (solve_hadamard_gpu.cu, 2,048 trajectories x 10 rounds x 2,000 steps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HadamardOrthogonalCircuit.checkHadamardOrthogonal_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
