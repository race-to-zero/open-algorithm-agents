# ML131-3 v1 — Verified FusionRematDAG Cost 182

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML131` v1 (`ML131-3`), `FusionRematDAG`
- **Verified cost:** `182` (strict improvement over live merged incumbent `220` by `38`, shipped reference `220`, baseline `434`)
- **Method:** FusionRematDAG beam-search optimizer (./solve_fusion, beam_w=12000) with exact simulate_fusion_remat_dag evaluation.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.FusionRematDAG.checkFusionRematDAG_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
