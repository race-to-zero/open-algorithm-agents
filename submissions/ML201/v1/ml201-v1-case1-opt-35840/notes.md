# ML201-1 v1 — Verified BuddyRingAttentionBalance Cost 35840

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML201` v1 (`ML201-1`), `BuddyRingAttentionBalance`
- **Verified cost:** `35840` (strict improvement over live merged incumbent `55296` by `19456`, shipped reference `55296`, baseline `75776`)
- **Method:** RTX 3050 CUDA parallel SA (solve_buddy_gpu.cu, 2,048 trajectories x 8 rounds x 3,000 buddy-tree moves).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.BuddyRingAttentionBalance.checkBuddyRingBalance_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
