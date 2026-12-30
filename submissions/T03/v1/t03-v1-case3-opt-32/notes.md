# T03-3 v1 — Verified TropicalCircuit Cost 32

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `T03` v1 (`T03-3`), `TropicalCircuit`
- **Verified cost:** `32` (strict improvement over live merged incumbent `33` by `1`, shipped reference `62`, baseline `74`)
- **Method:** Sub-DAG rip-up-and-reroute LNS upgraded with dominated pairwise intersection injection (min/max slack subvectors) and exact bitmask shifted dominated-reuse set-cover DP.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.TropicalCircuit.checkMaxPlusDAG_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
