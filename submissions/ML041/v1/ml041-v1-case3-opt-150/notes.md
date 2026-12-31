# ML041-3 (v1) — Cost 150 (vs incumbent 151, reference 250, baseline 321)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `150` shift-add ops (strict reduction of `1` vs live incumbent `E-ML041-v1-PR1899` at `151`, `-100` vs shipped reference `250`, and `-171` vs baseline `321`).
- **Constraints:** `n_in=24`, `n_out=24`, `nnz=277`, `depth=9/32`, `max_l1_norm=31/47`, `max_shift=4`.
- **Method:** Deep 4-round Randomized CSE Balanced-Tree Tellegen Ping-Pong ($W \leftrightarrow W^T$ with instant CSE reuse and `12x` randomized min-depth `heapq` summation trees during exact DAG transposition) coupled with `quant_lns_v3` (+1/+2 saddle-escape LNS + global cluster rips).
- **Local verification:** Passed `validate_sbean`, `lower_sbean_to_race_ir`, `_build_open_race_snippet` (`expected_ok=True`, `derived_cost=150`, `master=RaceToZero.Families.QuantizedLinear.checkQuantLinearDAG_sound`), and `screen_submission.py`.
- **Scope note:** Proved reduction is strictly in exact shift-add operation count under `QuantizedLinear`, not a wall-clock speedup claim.
- **Research thread:** #1221
