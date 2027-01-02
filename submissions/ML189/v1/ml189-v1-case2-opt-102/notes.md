# ML189-2 v1 — Verified EGraphIRRewrite Cost 102

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML189` v1 (`ML189-2`), `EGraphIRRewrite`
- **Verified cost:** `102` (strict improvement over live merged incumbent `163` by `61`, shipped reference `163`, baseline `265`)
- **Method:** Exact branch-and-bound e-graph extraction (solve_egraph.cpp) and C++ SA integral expert placement/routing (solve_moe.cpp, iters=40000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.EGraphIRRewrite.checkEGraphIRRewrite_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
