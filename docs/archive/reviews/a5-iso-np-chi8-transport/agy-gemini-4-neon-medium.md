# Red-team review: PR 1164 (`a5-iso-np-chi8-transport`, `42df5e0db`)

## Verification runs

- `--check`, `--self-test`, and `-O --self-test` on `docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py`: PASS (**computed**).
- `sh ci/pr_checks.sh lint`: PASS (**computed**). `sh ci/pr_checks.sh types`: **not rerun** (file entry verified at `ci/pr_checks.sh:164`).
- Gates `core-a5-iso-np-chi8-transport` and `core-a5-iso-np-chi8-transport-self-test` present in `ci/gates.json:6876-6892` (**proved**).

## Findings (ranked by consequence)

1. **High — Part B (`header_binding`) at `N+` is unchecked and does not follow from `(D, P)` transport** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/README.md:51-54`, `docs/evidence/a5-exceptional-fibers/ledger.tsv` row `A5-749`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/theorem.md:133-139`).
   - `README.md:51` asserts that "Each part of the N- theorem (U, L, I, B, G) transports by the linear isomorphism (D, P)", and `A5-749` (status `proved`) claims the biconditional that `A5-743` holds at `N+` with `Lm(N+)` exactly when it holds at `N-`.
   - Part B (`theorem.md:133-139`) is a software/record binding between `map-ip-qi.sing` (`FH`, `headers`) and the external header producer (`nullity16_basepoints.py`, `induced_slice_map.header_frame`, `nullity16-rees-fibers-result.json` row `Iso->N+`). A linear isomorphism `(D, P)` between `map-im-qi.sing` and `map-ip-qi.sing` cannot prove what the independent `N+` producer emitted. (`predictions.md:42` omitted B; `README.md:51` added it.)
   - Status: logical gap **proved** by inspection. Independent read-only probe of Part B at `Iso->N+` **computed** `frame_diff = 0`, `chosen_eq = True`, `hash_eq = True`, `coords_diff = 0` — the underlying binding holds, so adding the check closes the gap.

2. **Medium — `verdicts()` omits `det_degree == 0` in N4, accepting non-polynomial inverse cofactors** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:432-438`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/predictions.md:32-33`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/README.md:28`, `A5-749`).
   - `predictions.md`, `README.md`, and `A5-749` claim `det M` is a nonzero constant so both inclusions between `J0(N+)` and line 226 of `map-ip-qi.sing` hold with polynomial cofactors over `Q(i)`.
   - `verdicts()` checks only `germ_record["direct"]["det_nonzero_at_origin"] is True` (local-ring equality at 0) and ignores `germ_record["direct"]["det_degree"]`; `self_test()` has no mutant for `det_degree`.
   - Status: verdict gap **computed** (`verdicts()` returns `[]` with `germ.direct.det_degree = 2`). On the retained data, `det M = -64*i` (`det_degree = 0`), so the polynomial-cofactor claim itself holds (**computed**).

3. **Medium — `G_2`-commutation and boost-negation premise is misattributed to `A5-742` and unchecked** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/README.md:51-53`, `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/README.md:33`).
   - `README.md:52` cites `(A5-742)` for `(D, P)` commuting with the `G_2` derivations and scaling and negating the boost. Neither `w8-np-chi8-transport/README.md` nor `w8_np_chi8_transport.py` states or checks `G_2` commutation or boost negation (`A5-742` checks T10 tangent/joint ranks at `z_0(N+)` only; `theorem.md` uses `G_2(C) x C^*`, not the boost).
   - Status: citation gap **proved** by inspection. Direct probe on the 14 `G_2` derivations of `weight_slice_fiber_relations.py` **computed** `D * xi == xi * D` for all 14 (`comm_fail = 0`).

4. **Low — `header_slice()` (H1) checks basepoint transport only on the 6 fixed coordinates** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:291-299`).
   - `header_slice(d)` checks `d[k] * point_minus[k] == point_plus[k]` on `fixed` (indices `9..14`) only, proving `D` maps the affine subspace `S_H(N-)` onto `S_H(N+)`; carrying the germ origin `z_0(N-)` to `z_0(N+)` on the 9 slice coordinates (where index 8 flips from `-1` to `+1`) relies implicitly on `A5-742` T2.
   - Status: scope limit **proved** by inspection; full 15-coordinate match and identical unsorted `slice_columns = (0..8)` **computed**.

5. **Low — `frame_signs()` evaluates `F` and `FH` at `s = 0` without checking constancy** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:137-150`).
   - Unlike `iso_nm_induced_map.py:211-212`, `frame_signs()` calls `base.at0(...)` without asserting `base.constant(...)` on `F_ip` and `FH_ip`.
   - Status: contract gap **proved** by inspection; `map-ip-qi.sing:110-179` assigns constants only (**proved**), and `pfaffian_signs()` checks full polynomials (**computed**).

6. **Low — Control K5 is an arithmetic tautology given `differ == 0`** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:377-378`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:406-407`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:465`).
   - Given `w_selected[k] * Lm_im[k,j] * u[j] == Lm_ip[k,j]` in char 0, negating `w_selected[0]` necessarily flips exactly the nonzero entries of row 0 (`4 == 4`). K5 tests `lift()` row-0 coverage rather than an independent mathematical premise (**proved**).

7. **Low — `self_test()` leaves 5 checked `verdicts()` clauses unmutated** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:482-529`).
   - All 34 present mutants fail as claimed (**computed**), but `header_frame.diagonal_units`, `header_frame.identity_signs[0]`, `selections.selected_header_equal`, `header_slice.fixed_coordinates`, and `weight_frame.k4.off_diagonal_nonzero` have no mutants (**proved**).

## Claims cleared (no defect found)

- **N1, N2, N3, N5** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:66-176`, `docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py:303-409`): `read_cell` and `lift_of` rebind and restore `cc.SCRIPT`/`cc.RECORD` in `finally`, reading distinct files (`script_minus_sha256 != script_plus_sha256`, `induced_minus_sha256 != induced_plus_sha256`); `cc.schur_forms` uses no module globals and matches `map-ip-qi.sing:143-190`; `products()` offset `5 + index` correctly maps 1-based kernel `1..9` to 0-based frame `6..14`; `P = P^-1` and `w_q, u_j in {+-1}` put signs on the right side for both `Lm` and `G = Lm^-T` (**proved** / **computed**).
- **Deductions (1) and (2)** (`docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/README.md:39-48`): `P^*` is a ring isomorphism fixing `m`, mapping `J0(N+)` onto `J0(N-)` and the 10-Pfaffian ideal of `C_ip` onto `C_im`; `det(Q_B) = det(Q_HB) = +1` and `P^*(s2) = -s2` preserve both the localization unit `u0` (`P^*(u0(N+)) = u0(N-)`) and `(s2^K)` for `A5-731` and `A5-733` (**proved** / **computed**).
- **Controls K1–K4, K6 and `incidences.tsv`**: K1–K4 and K6 each fail for their stated mathematical reason (**computed**); `Iso -> N+` identification cell stays `partial` (`docs/evidence/a5-exceptional-fibers/incidences.tsv:30`) (**proved**).
