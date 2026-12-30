# K01-2 v1 — Cost 18 (vs incumbent 19 via E-K01-v1-PR673, baseline 44)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `18` total bitwise gates (strict reduction of `1` vs live incumbent `19`, `-5.3%`)
- **Parent:** `E-K01-v1-PR673`
- **Method:** C++ Bitwise DAG optimizer combining exact Observability Don't-Care (ODC) + Maximum Fanout-Free Cone (MFFC) 0/1/2/3-gate rewriting with sub-DAG rip-up-and-reroute LNS and exact 2-gate Meet-in-the-Middle resynthesis.
- **Research thread:** #436
