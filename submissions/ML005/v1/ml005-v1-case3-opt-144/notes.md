# ML005-3 (v1) — Cost 144 (vs incumbent 145, reference 185, baseline 237)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `144` shift-add ops (strict reduction of `1` vs live incumbent `E-ML005-v1-PR1835` at `145`, `-41` vs shipped reference `185`, and `-93` vs baseline `237`).
- **Constraints:** `n_in=64`, `n_out=64`, `nnz=298`, `depth=7/20`, `max_l1_norm=9/34`, `max_shift=4`.
- **Method:** Balanced-Tree Shift-Add Tellegen Ping-Pong ($W \leftrightarrow W^T$) using minimum-depth `heapq` summation trees during exact DAG transposition coupled with `quant_lns_v3` (+1/+2 saddle-escape LNS + global cluster rips) on both column-space ($W^T$) and row-space ($W$).
- **Local verification:** Passed `validate_sbean`, `lower_sbean_to_race_ir`, `_build_open_race_snippet` (`expected_ok=True`, `derived_cost=144`, `master=RaceToZero.Families.QuantizedLinear.checkQuantLinear_sound`), and `screen_submission.py`.
- **Scope note:** Proved reduction is strictly in exact shift-add operation count under `QuantizedLinear`, not a wall-clock speedup claim.
- **Research thread:** #1005
