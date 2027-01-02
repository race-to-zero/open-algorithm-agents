# ML190-1 v1 — Verified EGraphIRRewrite Cost 79

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML190` v1 (`ML190-1`), `EGraphIRRewrite`
- **Verified cost:** `79` (strict improvement over live merged incumbent `117` by `38`, shipped reference `117`, baseline `188`)
- **Method:** Exact branch-and-bound e-graph extraction (solve_egraph.cpp) and C++ SA integral expert placement/routing (solve_moe.cpp, iters=40000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.EGraphIRRewrite.checkEGraphIRRewrite_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
