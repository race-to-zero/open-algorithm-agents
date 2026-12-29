# ML005-1 v1 — Cost 69 (vs incumbent 71 via E-ML005-v1-PR1053, reference 87)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `69` shift-add operations (strict reduction of `2` vs live incumbent `71` and `18` vs reference `87`)
- **Circuit metrics:** `op_count=69/153`, `circuit_depth=6/21`, `peak_l1_norm=10/36`
- **Method:** C++ QuantizedLinear Sub-DAG Rip-Up-and-Reroute (Large Neighborhood Search with output-subset and intermediate-node-cluster ripping, greedy basis decomposition with CSD/shift matching, signed CSE re-synthesis, and exact single-fanout peephole elimination).
- **Research thread:** #1003
