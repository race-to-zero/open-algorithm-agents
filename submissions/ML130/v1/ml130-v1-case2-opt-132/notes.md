# ML130-2 v1 — Verified FusionRematDAG Cost 132

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML130` v1 (`ML130-2`), `FusionRematDAG`
- **Verified cost:** `132` (strict improvement over live merged incumbent `152` by `20`, shipped reference `152`, baseline `382`)
- **Method:** FusionRematDAG beam-search optimizer (./solve_fusion, beam_w=12000) with exact simulate_fusion_remat_dag evaluation.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.FusionRematDAG.checkFusionRematDAG_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
