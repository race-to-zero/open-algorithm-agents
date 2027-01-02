# ML178-2 v1 — Verified PipelineMicrobatchSchedule Cost 96

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML178` v1 (`ML178-2`), `PipelineMicrobatchSchedule`
- **Verified cost:** `96` (strict improvement over live merged incumbent `104` by `8`, shipped reference `104`, baseline `152`)
- **Method:** C++ randomized list scheduler (solve_pipeline.cpp, activation released at W end, trials=12000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.PipelineMicrobatchSchedule.checkPipelineSchedule_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
