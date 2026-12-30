# OPT-01 Gen 1 — `opt01-pop8-coord-decay-v1`

- Parent: `opt_metropolis_v1` (bootstrap G0)
- Change summary: distinct algorithm using pure coordinate mutations (`coordinate=4.0`, `gaussian=scramble=swap=0.0`), adaptive step control (`adaptive_step=true`, `scale=0.16`), linear step decay (`step_mod = max(0.005, min(1.0, scale * (1.0 - 0.90 * progress)))`), greedy elitist selection over an 8-member warmup pool (`warmup_fraction=0.16`, `search_fraction=0.54`, `refine_fraction=0.30`), and `explore_fraction=0.0` (no recombination).
- Official evaluation: determined solely on the isolated freshly salted confirmation suite under `rtz-rsi-acceptance-v1` (`proof_verified: false`, `autonomous_production_promotion_allowed: false`).
