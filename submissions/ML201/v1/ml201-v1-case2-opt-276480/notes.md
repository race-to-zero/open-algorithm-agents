# ML201-2 v1 — Verified BuddyRingAttentionBalance Cost 276480

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML201` v1 (`ML201-2`), `BuddyRingAttentionBalance`
- **Verified cost:** `276480` (strict improvement over live merged incumbent `290816` by `14336`, shipped reference `290816`, baseline `380928`)
- **Method:** RTX 3050 CUDA parallel SA (solve_buddy_gpu.cu, 2,048 trajectories x 8 rounds x 3,000 buddy-tree moves).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.BuddyRingAttentionBalance.checkBuddyRingBalance_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
