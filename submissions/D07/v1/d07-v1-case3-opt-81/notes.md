# D07-3 v1 — Cost 81 (strictly beating E-D07-v1-PR1154 at 83; ref 200)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `81` (strict reduction of `2` vs incumbent `83` / `E-D07-v1-PR1154`)
- **Details:** `{"extra_computes": 26, "loads": 8, "num_instrs": 155, "peak_resident": 8, "stores": 3}`
- **Method:** Checkpoint-SA over layer-boundary checkpoint bitmasks coupled with exact-R fixed-order beam pebbling.
- **Research thread:** #802
