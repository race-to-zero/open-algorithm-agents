# ML175-3 v1 — Verified PipelineMicrobatchSchedule Cost 79

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML175` v1 (`ML175-3`), `PipelineMicrobatchSchedule`
- **Verified cost:** `79` (strict improvement over live merged incumbent `80` by `1`, shipped reference `80`, baseline `156`)
- **Method:** C++ randomized list scheduler (solve_pipeline.cpp, activation released at W end, trials=12000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.PipelineMicrobatchSchedule.checkPipelineSchedule_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
