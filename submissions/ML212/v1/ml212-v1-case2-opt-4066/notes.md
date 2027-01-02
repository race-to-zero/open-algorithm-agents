# ML212-2 v1 — Verified HadamardOrthogonalCircuit Cost 4066

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML212` v1 (`ML212-2`), `HadamardOrthogonalCircuit`
- **Verified cost:** `4066` (strict improvement over live merged incumbent `5272` by `1206`, shipped reference `5272`, baseline `23935`)
- **Method:** RTX 3050 CUDA parallel SA (solve_hadamard_gpu.cu, 2,048 trajectories x 10 rounds x 2,000 steps).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.HadamardOrthogonalCircuit.checkHadamardOrthogonal_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
