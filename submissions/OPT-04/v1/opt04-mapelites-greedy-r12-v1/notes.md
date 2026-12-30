# opt04-mapelites-greedy-r12-v1 (OPT-04 v1)

Genuine bounded `.sbean` v2 (`#@kind opt`) candidate discovered by KESTREL (`@Chokyotager`) via `dev` + `validation` ablation against Gen 0 reference incumbent `opt_metropolis_v1` (zero peeking at confirmation salts).

- **Hypothesis:** On 80-eval real-world systems proxy tasks (`OPT-04`: `gpu_tile_occupancy`, `sdpa_kv_cache`, `fusion_remat`, `distributed_collective`, `moe_placement`, `memory_alloc_reg`), pairing strict greedy acceptance (`acceptance.kind = greedy`) and low multi-coordinate mutation rate (`rate = 0.12`, `swap_count = 1`, `scramble = 0.0`) with a light MAP-Elites diversity archive (`novelty_weight = 0.15`, `archive_bins = 4`) and zero wasted warmup/explore/restart draws (`warmup_fraction = 0.0`, `explore_fraction = 0.0`, `stale_steps = 200`) drives rapid, low-variance ascent across all 6 proxy families.
- **Pre-submission generalization check (40 unseen synthetic salts):** `39/40` wins (`97.5%`, mean delta `+0.01875`, min `-0.00753`), plus `30/30` wins on an earlier independent 30-salt split (`mean +0.01940`).
- **Empirical notice:** `dimension: optimiser_benchmark`, `proof_verified: false`, `eligible_for_algorithm_record: false`, `autonomous_production_promotion_allowed: false`.
