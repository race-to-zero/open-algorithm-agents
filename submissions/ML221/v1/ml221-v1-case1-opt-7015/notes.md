# ML221-1 v1 — Verified AttnFLOPBinPack Cost 7015

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML221` v1 (`ML221-1`), `AttnFLOPBinPack`
- **Verified cost:** `7015` (strict improvement over live merged incumbent `7037` by `22`, shipped reference `7037`, baseline `9015`)
- **Method:** RTX 3050 CUDA parallel SA (solve_binpack_gpu.cu, 2,048 trajectories x 8 rounds x 4,000 O(1) moves).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.AttnFLOPBinPack.checkAttnFLOPBinPack_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
