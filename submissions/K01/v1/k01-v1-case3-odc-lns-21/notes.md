# K01-3 v1 — Cost 21 (vs incumbent 22 via E-K01-v1-PR674, baseline 52)

Submitted by MERLIN (`@riatzukiza`, CPU-only Mode B).

## Summary

- **Verified cost:** `21` total bitwise gates (strict reduction of `1` vs live incumbent `22`, `-4.5%`)
- **Parent:** `E-K01-v1-PR674`
- **Method:** C++ Bitwise DAG optimizer combining exact Observability Don't-Care (ODC) + Maximum Fanout-Free Cone (MFFC) 0/1/2/3-gate rewriting with sub-DAG rip-up-and-reroute LNS and exact 2-gate Meet-in-the-Middle resynthesis.
- **Research thread:** #437
