# ML007-2 v1 — Cost 112 (vs incumbent 114 via E-ML007-v1-PR1089, reference 177)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `112` shift-add operations (strict reduction of `2` vs live incumbent `114` and `65` vs reference `177`)
- **Circuit metrics:** `op_count=112/288`, `circuit_depth=6/20`, `peak_l1_norm=9/34`
- **Method:** C++ QuantizedLinear Sub-DAG Rip-Up-and-Reroute (Large Neighborhood Search with output-subset and intermediate-node-cluster ripping, greedy basis decomposition with CSD/shift matching, signed CSE re-synthesis, and exact single-fanout peephole elimination).
- **Research thread:** #1010
