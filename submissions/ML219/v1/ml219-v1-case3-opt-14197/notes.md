# ML219-3 v1 — Verified AttnFLOPBinPack Cost 14197

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML219` v1 (`ML219-3`), `AttnFLOPBinPack`
- **Verified cost:** `14197` (strict improvement over live merged incumbent `14476` by `279`, shipped reference `14476`, baseline `19636`)
- **Method:** RTX 3050 CUDA parallel SA (solve_binpack_gpu.cu, 2,048 trajectories x 8 rounds x 4,000 O(1) moves).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.AttnFLOPBinPack.checkAttnFLOPBinPack_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
