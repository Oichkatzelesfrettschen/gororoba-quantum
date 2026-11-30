# Predictions for the right-multiplication kernel map

Written before `scripts/right_kernel_map_routing.py` exists or runs. The right map replaces each left table of the fused
pathion kernel map (`pathion_kernel_map_fusion.py`) by its right table: SELECT signs s(x, unit) in place of
s(unit, x), and the orientation diagonal from K_R = R_i^T t R_j in place of L_i^T t L_j. The XOR permutation layer is
unchanged, because R_(e_u) and L_(e_u) both send e_x to a multiple of e_(x XOR u). R_a = -C L_a C
([S4](../cd-sign-pauli-structure/README.md#right-multiplication-s4-proved-for-every-n--3)) gives R and L the same
nullity.

- R1 (ideal law, exact up to Statevector rounding): for each of the six operands of `pathion_kernel_map.OPERANDS`, the
  right map's ideal half-sum of the output contrast equals `pathion_kernel_map.nullity` (0, 4, 4, 8, 12, 12), as the
  left map's does.
- R2 (routing, claim of an outside report): on the retained Kingston patch with the retained transpiler seed and
  optimization level 3 (`routing.json`), the right map routes in fewer CZ than the fused left map for every operand.
  The report gives 53 to 100 CZ against 89 to 104. The right columns have degree at most 3 at n = 5, against 4 for the
  left rows, which supports the direction; the size of the drop is not predicted here.

Falsifiers: an operand whose right-map half-sum differs from its nullity (R1); an operand whose right map routes in as
many CZ as the fused left map or more (R2).
