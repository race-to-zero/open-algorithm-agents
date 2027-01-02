# ML174-1 v1 — Verified ExactLinearCode Cost 17

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML174` v1 (`ML174-1`), `ExactLinearCode`
- **Verified cost:** `17` (strict improvement over live merged incumbent `20` by `3`, shipped reference `20`, baseline `32`)
- **Method:** RTX 3050 CUDA parallel solver (solve_linear_code_gpu.cu, 4,096 randomized Boyar-Peralta/greedy XOR-circuit trajectories per round, atomicCAS-locked best capture).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.ExactLinearCode.checkExactLinearCode_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
