# ML151-3 v1 — Verified BranchingStateRecovery Cost 19

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML151` v1 (`ML151-3`), `BranchingStateRecovery`
- **Verified cost:** `19` (strict improvement over live merged incumbent `23` by `4`, shipped reference `23`, baseline `31`)
- **Method:** Exact unweighted BFS solver (solve_branchrec.cpp, invertibility-aware can_rb) yielding provably globally optimal BranchingStateRecovery traces.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.BranchingStateRecovery.checkBranchingState_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
