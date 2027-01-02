# ML130-1 v1 — Verified FusionRematDAG Cost 103

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML130` v1 (`ML130-1`), `FusionRematDAG`
- **Verified cost:** `103` (strict improvement over live merged incumbent `126` by `23`, shipped reference `126`, baseline `296`)
- **Method:** FusionRematDAG beam-search optimizer (./solve_fusion, beam_w=12000) with exact simulate_fusion_remat_dag evaluation.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.FusionRematDAG.checkFusionRematDAG_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
