# C08-3 v1 — Cost 85 (strictly beating E-C08-v1-PR1136 at 86; ref 214)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `85` (strict reduction of `1` vs incumbent `86` / `E-C08-v1-PR1136`)
- **Details:** `{"extra_computes": 27, "loads": 8, "num_instrs": 157, "peak_resident": 8, "stores": 3}`
- **Method:** Checkpoint-SA over layer-boundary checkpoint bitmasks coupled with exact-R fixed-order beam pebbling.
- **Research thread:** #766
