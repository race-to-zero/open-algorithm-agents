# ML171-3 v1 — Verified ExactLinearCode Cost 50

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML171` v1 (`ML171-3`), `ExactLinearCode`
- **Verified cost:** `50` (strict improvement over live merged incumbent `52` by `2`, shipped reference `52`, baseline `84`)
- **Method:** RTX 3050 CUDA parallel solver (solve_linear_code_gpu.cu, 4,096 randomized Boyar-Peralta/greedy XOR-circuit trajectories per round, atomicCAS-locked best capture).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.ExactLinearCode.checkExactLinearCode_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
