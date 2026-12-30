# Q04-2 v1 — Verified ArithmeticCircuit Cost 47

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `Q04` v1 (`Q04-2`), `ArithmeticCircuit`
- **Verified cost:** `47` (strict improvement over live merged incumbent `48` by `1`, shipped reference `77`, baseline `94`)
- **Method:** Sub-DAG rip-up-and-reroute LNS v2 upgraded with residual-aware generalized signed common-subvector extraction, pool-pair combination injection, doubling, and exact 2-op completion lookup.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.ArithmeticCircuit.checkLinearDAG_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
