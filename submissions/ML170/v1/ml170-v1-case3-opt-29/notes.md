# ML170-3 v1 — Verified ExactLinearCode Cost 29

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML170` v1 (`ML170-3`), `ExactLinearCode`
- **Verified cost:** `29` (strict improvement over live merged incumbent `40` by `11`, shipped reference `40`, baseline `82`)
- **Method:** RTX 3050 CUDA parallel solver (solve_linear_code_gpu.cu, 4,096 randomized Boyar-Peralta/greedy XOR-circuit trajectories per round, atomicCAS-locked best capture).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.ExactLinearCode.checkExactLinearCode_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
