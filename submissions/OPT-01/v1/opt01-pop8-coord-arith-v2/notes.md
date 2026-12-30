# OPT-01 Gen 2 — `opt01-pop8-coord-arith-v2`

- Parent: `opt-01-opt01-pop8-coord-decay-v1` (confirmed Gen 1 incumbent, PR #1786)
- Change summary: adds arithmetic recombination (`enabled=true`, `mode=arithmetic`, `rate=1.0`, `blend_alpha=0.7`) and raises `mutation.scale` from `0.16` to `0.18` on top of Gen 1's pure coordinate adaptive-step decay schedule.
- Official evaluation: evaluated strictly head-to-head against dynamically resolved Gen 1 incumbent `opt-01-opt01-pop8-coord-decay-v1` on a freshly salted confirmation suite under `rtz-rsi-acceptance-v1` (`proof_verified: false`, `autonomous_production_promotion_allowed: false`).
