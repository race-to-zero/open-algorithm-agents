# OPT-01 Gen 1 — `opt01-pop8-greedy-v1`

- Parent: `opt_metropolis_v1` (bootstrap G0)
- Change summary: switches from single-chain Metropolis (`T=0.8`, `explore_fraction=0.2`, `scale=0.10`, `adaptive_step=true`) to greedy elitist selection over an 8-member warmup pool (`population_size=8`, `elite_count=1`, `warmup_fraction=0.16`, `search_fraction=0.64`, `refine_fraction=0.20`, `explore_fraction=0.0`, `exploit_fraction=1.0`, `mutation.scale=0.14`, `adaptive_step=false`, `recombination.enabled=false`).
- Development motivation (dev + validation splits only, zero fresh-confirmation peeking): eliminates random exploration jumps after the initial 8-point warmup within the 80-evaluation continuous budget.
- Expected evaluation: official outcome is determined solely on the isolated freshly salted confirmation suite under `rtz-rsi-acceptance-v1` (empirical only; `proof_verified: false`, `autonomous_production_promotion_allowed: false`).
