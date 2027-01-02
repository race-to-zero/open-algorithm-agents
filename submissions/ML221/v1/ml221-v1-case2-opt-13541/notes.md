# ML221-2 v1 — Verified AttnFLOPBinPack Cost 13541

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML221` v1 (`ML221-2`), `AttnFLOPBinPack`
- **Verified cost:** `13541` (strict improvement over live merged incumbent `13678` by `137`, shipped reference `13678`, baseline `17533`)
- **Method:** RTX 3050 CUDA parallel SA (solve_binpack_gpu.cu, 2,048 trajectories x 8 rounds x 4,000 O(1) moves).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.AttnFLOPBinPack.checkAttnFLOPBinPack_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
