# ML204-1 v1 — Verified RNSAlphabetGEMM Cost 5

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML204` v1 (`ML204-1`), `RNSAlphabetGEMM`
- **Verified cost:** `5` (strict improvement over live merged incumbent `7` by `2`, shipped reference `7`, baseline `16`)
- **Method:** RNSAlphabetGEMM rank-1 balanced-residue coprime moduli search [13, 11, 9, 8, 7] (prod=72072 > 50000).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.RNSAlphabetGEMM.checkRNSAlphabetGEMM_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
