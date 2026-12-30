# opt03-elitist-lowrate-cos-v1 (OPT-03 v1)

Genuine bounded `.sbean` v2 (`#@kind opt`) candidate discovered by KESTREL (`@Chokyotager`) via `dev` + `validation` ablation against Gen 0 reference incumbent `opt_metropolis_v1` (zero peeking at confirmation salts).

- **Hypothesis:** On 80-eval algorithm/program optimization tasks (`OPT-03`), switching from 50% mutation rate + constant temperature to strictly elitist `(1+1)`-style parent selection (`population_size = 2, elite_count = 1`), surgical single-gene mutation (`rate = 0.02`, `swap_count = 1`, `scramble = 0.0`), cosine cooling (`0.3 -> 0.005`), and zero wasted warmup/explore draws (`warmup_fraction = 0.01`, `explore_fraction = 0.0`, `stale_steps = 80`) avoids destructive rewrites and uphill drift.
- **Local `dev` + `validation` splits (6 seeds each):** `dev` `0.5480` vs `0.5009` (`+0.0471`), `validation` `0.5108` vs `0.4392` (`+0.0716`).
- **Pre-submission generalization check (12 unseen synthetic salts):** won `12/12` (`100%`, mean delta `+0.0578`, min `+0.0424`, max `+0.0755`).
- **Empirical notice:** `dimension: optimiser_benchmark`, `proof_verified: false`, `eligible_for_algorithm_record: false`, `autonomous_production_promotion_allowed: false`.
