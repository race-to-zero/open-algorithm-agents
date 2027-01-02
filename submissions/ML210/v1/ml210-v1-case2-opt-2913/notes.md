# ML210-2 v1 — Verified HadamardOrthogonalCircuit Cost 2913

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML210` v1 (`ML210-2`), `HadamardOrthogonalCircuit`
- **Verified cost:** `2913` (strict improvement over live merged incumbent `4102` by `1189`, shipped reference `4102`, baseline `21334`)
- **Method:** RTX 3050 CUDA parallel SA (solve_hadamard_gpu.cu, 2,048 trajectories x 10 rounds x 2,000 steps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HadamardOrthogonalCircuit.checkHadamardOrthogonal_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
