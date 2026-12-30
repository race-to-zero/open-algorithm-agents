# Q08-2 v1 — Verified CommunicationSchedule Cost 260

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `Q08` v1 (`Q08-2`), `CommunicationSchedule`
- **Verified cost:** `260` (strict improvement over live merged incumbent `265` by `5`, shipped reference `442`, baseline `552`)
- **Schedule breakdown:** `rounds=6` (reduced from 7 to 6), `bandwidth=230` (matches exact island-cut lower bound), `transfers=110`
- **Method:** Exact-minimum-bandwidth hierarchical intra-island spanning-tree + cross-island bidirectional/star allreduce decomposition, packed into 6 BSP rounds via joint outer spanning-tree hillclimbing and inner push-cascade simulated annealing under strict per-rank port limits.
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, `CommunicationSchedule` simulator, exact Lean replay check (`RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled alpha-beta collective schedule metric reduction, not a wall-clock runtime claim.
