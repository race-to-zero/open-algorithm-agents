# ML059-1 v1 — Cost 56 (strictly beating baseline at 60; ref 60)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `56` (strict reduction of `4` vs incumbent `60` / `baseline`)
- **Details:** `{"loaded_bytes": 16, "num_instrs": 41, "peak_sram_bytes": 10, "recompute_cost_sum": 0, "stored_bytes": 12}`
- **Method:** Exact zero-spill weighted-SRAM schedule hitting the trivial byte-weighted input+output lower bound (16*2 + 12*2 = 56) via FOB-in-the-loop Order-ILS.
- **Research thread:** #1244
