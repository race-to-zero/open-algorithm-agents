# C02-1 v1 — Verified MemorySchedule Cost 36

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `C02` v1 (`C02-1`), `MemorySchedule`
- **Verified cost:** `36` (strict improvement over live merged incumbent `37` by `1`, shipped reference `90`, baseline `225`)
- **Method:** Fixed-checkpoint-set beam search upgraded with unrestricted opportunistic lookahead recomputation (including pre-compute lookahead when dependencies are already ready), diverse topological order screening, and tight-cap allow_evict_need polish.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
