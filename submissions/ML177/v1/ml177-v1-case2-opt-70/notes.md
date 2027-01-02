# ML177-2 v1 — Verified PipelineMicrobatchSchedule Cost 70

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML177` v1 (`ML177-2`), `PipelineMicrobatchSchedule`
- **Verified cost:** `70` (strict improvement over live merged incumbent `72` by `2`, shipped reference `72`, baseline `120`)
- **Method:** C++ randomized list scheduler (solve_pipeline.cpp, activation released at W end, trials=12000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.PipelineMicrobatchSchedule.checkPipelineSchedule_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
