# E07-2 (v1) — Cost 239 (vs incumbent 244, reference 366, baseline 456)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `239` modelled alpha-beta collective cost (strict reduction of `5` vs live incumbent `E-E07-v1-PR980` at `244`, `-127` vs shipped reference `366`, and `-217` vs baseline `456`).
- **Breakdown:** `rounds=7` (reduced from `8` to `7`, saving `-5` latency cost), `bandwidth=204` (matches exact island-cut minimum bandwidth), `transfers=108`.
- **Method:** Joint spanning-tree cut selection and BSP round-scheduling 0-1 HiGHS MILP (`scipy.optimize.milp`) pipelining all 6 chunks across both 5-ring islands and both bridges (`0<->5`, `4<->9`), with asymmetric bridge `reduce`/`send` staggering so chunks whose return bridge crosses after full reduction emit `send` instead of `reduce`.
- **Local verification:** Passed `validate_sbean`, `lower_sbean_to_race_ir`, `_build_open_race_snippet` (`expected_ok=True`, `derived_cost=239`, `master=RaceToZero.Families.CommunicationSchedule.checkCommSchedule_sound`), and `screen_submission.py`.
- **Scope note:** Proved reduction is strictly in the discrete alpha-beta `CommunicationSchedule` model, not a wall-clock speedup claim.
- **Research thread:** #810
