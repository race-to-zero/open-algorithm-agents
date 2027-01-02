# ML202-1 v1 — Verified BuddyRingAttentionBalance Cost 81920

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML202` v1 (`ML202-1`), `BuddyRingAttentionBalance`
- **Verified cost:** `81920` (strict improvement over live merged incumbent `106496` by `24576`, shipped reference `106496`, baseline `122880`)
- **Method:** RTX 3050 CUDA parallel SA (solve_buddy_gpu.cu, 2,048 trajectories x 8 rounds x 3,000 buddy-tree moves).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.BuddyRingAttentionBalance.checkBuddyRingBalance_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
