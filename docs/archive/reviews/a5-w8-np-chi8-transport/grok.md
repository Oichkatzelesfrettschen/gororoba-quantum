I'll review PR 1153 read-only against the retained record and the producer source, starting with the workspace and repository guides.

The guides are loaded. Next I read the diff and the retained A5-741 / transport record, and I will not rerun the producer.

The transport holds. A5-742 at status proved is justified on the retained record. D = chi_8 is real-linear on the doubly pure space and multiplies each pair (u_k, v_k) by the same sign. Singular and SymPy were not rerun; the producer hashes match the files they name.

## Verdict

Head `fe681e308`. The diff against `origin/main` is the chi_8 transport record, the A5-742 row, the W8 to N+ incidence, and two gates. The load-bearing rows are proved: A5-741, A5-734, A5-366, A5-356, A5-411, A5-415, A5-447, A5-474, A5-475. A5-421 stays `survives`. A5-741 states that the fiber identification uses neither the rerun comparison nor the modular header map that A5-421 still owes, only K through A5-447 and A5-475. A5-742 cites those proved rows and A5-741 (`ledger.tsv` A5-742 basis). It does not cite A5-421. A5-418 stays `survives`; its 2026-12-03 clause drops W8 to N+ from the open list and leaves Iso and E8-bar.

## Real structure (claim 7)

D does not mix u and v. chi_8(k) = (-1)^{popcount(k & 8)} is +1 on z_1..z_7 and -1 on z_8..z_15 (`w8_np_chi8_transport.py:96-98`, `result.json` signs at the chi8 block). A5-734 writes z_k = y_k + i y_{16+k}. Bit 16 and bit 8 are distinct, so popcount((16+k) & 8) = popcount(k & 8). Both real coordinates of z_k take that one sign (`README.md:12-15`). The phase matrix is diagonal, i^{popcount(k)} (`weight_slice_fiber_relations.py:150-156`), so it commutes with D and the same signs act on the split coordinates. The slice map in the record is P = -sigma with sigma = (4 5)(7 8) and every nonzero entry -1 (`result.json` `slice_map.matrix`). Those entries are rational. A real arc in the N- chart maps to a real arc in the N+ chart.

A5-741 quantifies over every real arc in the W8 orbit at z_0(N-). T4 and T5 make D a bijection of that orbit carrying the N- weight slice onto the N+ weight slice, so an off-slice arc at N+ pulls back to an off-slice arc already covered at N-. The local-product step does not have to be re-proved at N+.

## Claims

T1. Source matches the stated identity. `equivariance_failures` (`w8_np_chi8_transport.py:122-128`) tests D C_k D - chi_8(k) C_k = 0 on all 15 matrices of `_c_basis()`, index k aligned with z_{k+1}. The record says 0 failures. Computed, not rerun.

T2. `basepoint_image` (`:131-140`) compares D z_0 from `build_slice("N-")` with z_0 from `build_slice("N+")` (`weight_slice_fiber_relations.py:248-256`), the same constructor A5-734 uses. The record says `z0(N+)`. Computed, not rerun.

T3. Both exchange directions are in `CLOSURE_PAIRS` (`:86`, `:183-184`): reduce phi(I_source) modulo std(I_target) over Q. For W8 and Iso the script runs one inclusion. phi is an involution (signs ±1), so that inclusion is equality. `closure_ideals()` (`strata_regularity.py:127-159`) is the strata generating set, in split coordinates with z_1..z_7 = u', z_8 = mu', z_9..z_15 = v' (`:131-132`). chi_8 acts as (u', mu', v') to (u', -mu', -v'), the action `predictions.md` states. The record has 0 nonzero normal forms on all six pairs, and both boundary points on their own closures. Computed, not rerun.

T4. Deduction, and it closes. A5-366 (proved) says the nullity-8 orbits in the W8 closure are W8 and Iso. T3 preserves both closures. T1 preserves rank of C, and A5-356 (proved) converts that rank into nullity. A nullity-8 point of the W8 closure outside the Iso closure stays in the W8 orbit. D is bijective.

T5-T7. The recorded matrix is -sigma, as above. `chart_binding` (`:281-301`) compares all 105 upper-triangular entries of map-wp-qi.sing at P s with D C_wm D, and compares those entries with C(z_0(N+) + sum s_k n_k) from `build_slice("N+")`. The record says 105, 0, 0. Germs are the generator lists on line 226 of the four map scripts, checked by regex (`:308-313`). Those lines are the W8 quadrics (s4, s7) and (s5, s8), and the four Iso generators. `germ_script` (`:316-330`) reduces both inclusions modulo a standard basis over Q(i). The record is 0, 0, 0, 0, and 3 for the unmapped N+ germ inside the N- germ. Ideal membership, not radical membership. Computed, not rerun. `sha256sum` of the producer and of the six named inputs equals `result.json` `inputs`.

T8, T9. Arc coordinates in `result.json` are -sigma applied to the A5-741 arcs in `ARCS` (`:72-76`); that match was read off the JSON. Each transported arc has J_W8(N+) = 0, Iso generators nonzero, rank 6 at t = 0 and rank 10 at t = 3/7. Orders of the 24 selected Pfaffians and of all 126 are 2, 4, 4 (`verdicts`, `:570-584`). minAssGTZ on the 144 relations of K(N+) returns primes of degrees 20 and 30 (9 and 4 linear forms). The limits meet those primes as C_20 only (27 generators of the degree-30 prime nonzero), both (the intersection), and C_30 only (26 generators of the degree-20 prime nonzero). Labels are the degrees of the N+ primes. Computed, not rerun. T1 carries rank along the whole arc, which is why the 3,003-minor sweep is not repeated (`README.md:33`).

Controls. The record matches the stated failures. chi_4: 0 equivariance failures, basepoint z_0(N-), N exchange 7 and 7, X exchange 1 and 1 (`result.json`). chi_16: basepoint `other` (`:505`, conjugation of z_0). Broken diagonal: 15 of 15, and closure counts 1, 1, 1, 1, 37, 37. Arc b without P: 2 nonzero W8 generators, rank 14 at 3/7. Moved limit of P a: 19 relations nonzero. chi_9 lands on -z_0(N+) and has all six closure counts 0; `verdicts` (`:540-541`) requires the basepoint and does not treat chi_9 as a failing control. Seventeen mutants are listed (`:594-612`). Computed, not rerun.

Bookkeeping. Counting `incidences.tsv` gives real_arcs 28 done, 0 partial, 5 open, and boundary 23 done, 9 partial, 1 open. `ledger.py` was not rerun. The W8 to N+ real_arcs cell cites A5-742, whose statement is the two-sided limit set. The boundary cell cites A5-415 and A5-742. A5-415 (proved) moves the fiber along G_2(C) x C* at the N+ basepoint once the basepoint statement is in hand. Identification stays partial (`incidences.tsv:32`), with the A5-724 header certificate still absent.

Gates. `ci/gates.json:6762-6771` runs `--check`, declares `requires: ["singular"]`, and exits 77 when Singular is not requested. The budget is 90 s. The retained run is 34 s. The W8 to N- gate uses the same 90 s cap for an 83 s run, so 90 s is the shared cap. `ci/gates.json:6776-6778` runs `--self-test` twice, with and without `-O`. That path reads JSON and does not call Singular (`:634-640`). `ci/pr_checks.sh` adds the producer to the ruff `checked_files` list. That line lints the file. The two gate entries run `--check` and `--self-test`.

## Defect

`incidences.tsv:30`, the Iso to N+ scope, still says the transfer waits on a check that chi_8 preserves the real data. The A5-742 basis and `README.md:77-78` already record T1, T2, the Iso closure, and the Iso germs. The cell correctly stays open: Iso to N- has no real-arc write-up. The clause that the shared check is still missing is stale.

## Conjectures

Each is a hypothesis. Nothing in the record asserts it.

chi_12 transports the same statement. A5-734 (proved) says chi_12 also sends z_0(N-) to z_0(N+) and conjugates C there, and chi_12 = chi_8 chi_4. This record shows chi_4 fixes z_0(N-) and preserves the W8 closure. Falsifier: a nonzero normal form of chi_12(I(N-)) modulo I(N+). Cheapest test: the same closure reduction with mask 12.

chi_8 identifies the A5-417 fibers in pairs, X+ to N- with X- to N+, and X+ to N+ with X- to N-. T3 already exchanges the X closures, and the degrees agree (a plane with a plane, degree 12 with degree 12). Falsifier: a limit plane at one retained basepoint whose image under D lies off the fiber A5-417 records at the image point. Cheapest test: the arc transport on the retained X charts.

chi_8 preserves the E8-bar closure. Exchanging X+ and X- is necessary for that and was checked. It does not generate the E8-bar ideal. Falsifier: a generator of `pcs["Ehat"]` with a nonzero normal form under phi. Cheapest test: one extra reduction in `closure_script`.
