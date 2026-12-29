# ML007-1 v1 — Cost 72 (vs incumbent 74 via E-ML007-v1-PR1069, reference 128)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `72` shift-add operations (strict reduction of `2` vs live incumbent `74` and `56` vs reference `128`)
- **Circuit metrics:** `op_count=72/272`, `circuit_depth=12/27`, `peak_l1_norm=16/48`
- **Method:** C++ QuantizedLinear Sub-DAG Rip-Up-and-Reroute (Large Neighborhood Search with output-subset and intermediate-node-cluster ripping, greedy basis decomposition with CSD/shift matching, signed CSE re-synthesis, and exact single-fanout peephole elimination).
- **Research thread:** #1009
