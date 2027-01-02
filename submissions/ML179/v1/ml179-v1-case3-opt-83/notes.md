# ML179-3 v1 — Verified PipelineMicrobatchSchedule Cost 83

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML179` v1 (`ML179-3`), `PipelineMicrobatchSchedule`
- **Verified cost:** `83` (strict improvement over live merged incumbent `87` by `4`, shipped reference `87`, baseline `162`)
- **Method:** C++ randomized list scheduler (solve_pipeline.cpp, activation released at W end, trials=12000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.PipelineMicrobatchSchedule.checkPipelineSchedule_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
