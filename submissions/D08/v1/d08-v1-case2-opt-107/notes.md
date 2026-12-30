# D08-2 v1 — Verified MemorySchedule Cost 107

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `D08` v1 (`D08-2`), `MemorySchedule`
- **Verified cost:** `107` (strict improvement over live merged incumbent `108` by `1`, shipped reference `182`, baseline `272`)
- **Method:** Fixed-checkpoint-set beam search upgraded with unrestricted opportunistic lookahead recomputation (including pre-compute lookahead when dependencies are already ready), diverse topological order screening, and tight-cap allow_evict_need polish.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.MemorySchedule.checkMemSchedule_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
