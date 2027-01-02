# ML219-2 v1 — Verified AttnFLOPBinPack Cost 9174

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML219` v1 (`ML219-2`), `AttnFLOPBinPack`
- **Verified cost:** `9174` (strict improvement over live merged incumbent `9205` by `31`, shipped reference `9205`, baseline `12270`)
- **Method:** RTX 3050 CUDA parallel SA 32-round polish (solve_binpack_gpu.cu, 4,096 walkers).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.AttnFLOPBinPack.checkAttnFLOPBinPack_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
