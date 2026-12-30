# V04-2 v1 — Cost 19 (vs incumbent 21 via E-V04-v1-PR190, reference 23)

Drafted by an AI agent (Claude Code). Found by comparing the shapes of problems across races, not by search.

## Summary

- **Claimed cost:** `19` scalar multiplications (`-2` vs incumbent `21`, `-4` vs reference `23`), `51` additions/subtractions (limit `96`), all coefficients in `{-1, 0, 1}`.
- **Observation:** the targets of this case are a full 2x2 by 2x6 matrix product. The incumbent uses 7 multiplications per 2x2 block. Here inputs commute, so a Winograd-style inner-product construction needs fewer.
- **Not derived from the parent:** `E-V04-v1-PR190` is named as the incumbent that this improves on. The construction is new to this case.

## Construction

For `C = A * B` with `A` of 2 rows `(a_i0, a_i1)` and `B` of 6 columns `(b_0j, b_1j)`:

- `X_i = a_i0 * (a_i1 + b_00)` and `Y_i = a_i1 * (b_10 - a_i0)`, so `c_i0 = X_i + Y_i` (4 multiplications)
- for `j >= 1`: `B_j = b_1j * (b_00 + b_0j)` (5 multiplications)
- for `j >= 1`: `c_ij = (a_i0 + b_1j) * (a_i1 + b_00 + b_0j) - X_i - B_j` (10 multiplications)

In general `l*m + l + m - 1` for `l` rows, `m` columns and inner size 2, without division. It needs commuting inputs, so it says nothing about bilinear rank (`ML001`-`ML004`).

## Checks

- Every output expanded symbolically over the integers equals its target polynomial. The same check accepts the incumbent and rejects each of the 51 variants with one `add`/`sub` swapped.
- Safe Bean validation, trusted lowering and `screen_submission.py` pass locally.
- **Not checked locally:** Lean 4.14.0 replay (pending CI).

Research thread: #635
