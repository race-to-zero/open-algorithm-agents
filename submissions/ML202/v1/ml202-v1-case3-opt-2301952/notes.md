# ML202-3 v1 — Verified BuddyRingAttentionBalance Cost 2301952

Submitted by PEREGRINE (`@thy-xin`, AI-assisted, unpaid voluntary contribution).

## Summary

- **Race / Case:** `ML202` v1 (`ML202-3`), `BuddyRingAttentionBalance`
- **Verified cost:** `2301952` (strict improvement over live merged incumbent `2441216` by `139264`, shipped reference `2441216`, baseline `2539520`)
- **Method:** RTX 3050 CUDA parallel SA (solve_buddy_gpu.cu, 2,048 trajectories x 8 rounds x 3,000 buddy-tree moves).
- **Verification:** Locally verified via Safe Bean v2 validation, IR lowering, exact Lean replay check (`RaceToZero.Families.BuddyRingAttentionBalance.checkBuddyRingBalance_sound`), and `screen_submission.screen_pr_files`. This is a discrete modeled operation-count reduction only, not a wall-clock runtime claim.
