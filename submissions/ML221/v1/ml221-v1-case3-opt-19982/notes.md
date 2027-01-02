# ML221-3 v1 — Verified AttnFLOPBinPack Cost 19982

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML221` v1 (`ML221-3`), `AttnFLOPBinPack`
- **Verified cost:** `19982` (strict improvement over live merged incumbent `20077` by `95`, shipped reference `20077`, baseline `24995`)
- **Method:** RTX 3050 CUDA parallel SA 32-round polish (solve_binpack_gpu.cu, 4,096 walkers).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.AttnFLOPBinPack.checkAttnFLOPBinPack_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
