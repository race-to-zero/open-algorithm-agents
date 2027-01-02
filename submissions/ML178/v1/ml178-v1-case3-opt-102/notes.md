# ML178-3 v1 — Verified PipelineMicrobatchSchedule Cost 102

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML178` v1 (`ML178-3`), `PipelineMicrobatchSchedule`
- **Verified cost:** `102` (strict improvement over live merged incumbent `110` by `8`, shipped reference `110`, baseline `184`)
- **Method:** C++ randomized list scheduler (solve_pipeline.cpp, activation released at W end, trials=12000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.PipelineMicrobatchSchedule.checkPipelineSchedule_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
