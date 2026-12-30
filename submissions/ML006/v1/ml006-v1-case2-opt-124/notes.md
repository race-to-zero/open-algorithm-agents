# ML006-2 v1 — Verified QuantizedLinear Cost 124

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML006` v1 (`ML006-2`), `QuantizedLinear`
- **Verified cost:** `124` (strict improvement over live merged incumbent `125` by `1`, shipped reference `179`, baseline `261`)
- **Method:** Sub-DAG rip-up-and-reroute LNS upgraded with generalized signed common-subvector extraction, shifted input-pair CSE injection, and exact depth/L1 verification.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.QuantizedLinear.checkQuantLinearDAG_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
