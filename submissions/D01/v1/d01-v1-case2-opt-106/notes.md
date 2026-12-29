# D01-2 v1 — Cost 106 (strictly beating E-D01-v1-PR1146 at 108; ref 188)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `106` (strict reduction of `2` vs incumbent `108` / `E-D01-v1-PR1146`)
- **Details:** `{"extra_computes": 16, "loads": 9, "num_instrs": 123, "peak_resident": 7, "stores": 4}`
- **Method:** Checkpoint-SA over layer-boundary checkpoint bitmasks coupled with exact-R fixed-order beam pebbling.
- **Research thread:** #789
