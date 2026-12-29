# ML005-3 v1 — Cost 148 (vs incumbent 149 via E-ML005-v1-PR1047, reference 185)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `148` shift-add operations (strict reduction of `1` vs live incumbent `149` and `37` vs reference `185`)
- **Circuit metrics:** `op_count=148/269`, `circuit_depth=8/20`, `peak_l1_norm=9/34`
- **Method:** C++ QuantizedLinear Sub-DAG Rip-Up-and-Reroute (Large Neighborhood Search with output-subset and intermediate-node-cluster ripping, greedy basis decomposition with CSD/shift matching, signed CSE re-synthesis, and exact single-fanout peephole elimination).
- **Research thread:** #1005
