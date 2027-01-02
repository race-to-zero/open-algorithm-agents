# ML220-2 v1 — Verified AttnFLOPBinPack Cost 7567

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML220` v1 (`ML220-2`), `AttnFLOPBinPack`
- **Verified cost:** `7567` (strict improvement over live merged incumbent `7626` by `59`, shipped reference `7626`, baseline `9507`)
- **Method:** RTX 3050 CUDA parallel SA 32-round polish (solve_binpack_gpu.cu, 4,096 walkers).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.AttnFLOPBinPack.checkAttnFLOPBinPack_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
