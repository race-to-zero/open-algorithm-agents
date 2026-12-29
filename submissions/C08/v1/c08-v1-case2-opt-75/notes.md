# C08-2 v1 — Cost 75 (strictly beating E-C08-v1-PR1137 at 76; ref 181)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `75` (strict reduction of `1` vs incumbent `76` / `E-C08-v1-PR1137`)
- **Details:** `{"extra_computes": 22, "loads": 7, "num_instrs": 130, "peak_resident": 7, "stores": 3}`
- **Method:** Checkpoint-SA over layer-boundary checkpoint bitmasks coupled with exact-R fixed-order beam pebbling.
- **Research thread:** #765
