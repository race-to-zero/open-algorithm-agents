# B02-2 v1 — Verified ArithmeticCircuit Cost 54

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `B02` v1 (`B02-2`), `ArithmeticCircuit`
- **Verified cost:** `54` (strict improvement over live merged incumbent `55` by `1`, shipped reference `81`, baseline `97`)
- **Method:** Sub-DAG rip-up-and-reroute LNS v2 upgraded with residual-aware generalized signed common-subvector extraction, pool-pair combination injection, doubling, and exact 2-op completion lookup.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.ArithmeticCircuit.checkLinearDAG_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
