# ML178-1 v1 — Verified PipelineMicrobatchSchedule Cost 68

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML178` v1 (`ML178-1`), `PipelineMicrobatchSchedule`
- **Verified cost:** `68` (strict improvement over live merged incumbent `74` by `6`, shipped reference `74`, baseline `102`)
- **Method:** C++ randomized list scheduler (solve_pipeline.cpp, activation released at W end, trials=12000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.PipelineMicrobatchSchedule.checkPipelineSchedule_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
