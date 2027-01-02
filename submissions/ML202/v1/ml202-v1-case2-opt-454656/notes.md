# ML202-2 v1 — Verified BuddyRingAttentionBalance Cost 454656

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML202` v1 (`ML202-2`), `BuddyRingAttentionBalance`
- **Verified cost:** `454656` (strict improvement over live merged incumbent `495616` by `40960`, shipped reference `495616`, baseline `565248`)
- **Method:** RTX 3050 CUDA parallel SA (solve_buddy_gpu.cu, 2,048 trajectories x 8 rounds x 3,000 buddy-tree moves).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.BuddyRingAttentionBalance.checkBuddyRingBalance_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
