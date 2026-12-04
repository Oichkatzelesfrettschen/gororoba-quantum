I'll load the two relevant review skills and read the required guides and record files in parallel.

The workspace guide is outside my readable directories; skipping it as the brief allows. Now the repo guide, the diff, and the record files.

Now the producer, predictions, and result record.

The producer and predictions are read. Now the retained record values and the ledger rows.

The shell call was denied; I'll use the dedicated grep tool for the ledger rows.

Now the full A5-741/A5-742 rows, the diff of the bookkeeping files, and the strata record.

The multi-path diff was denied; retrying with separate short git commands.

Shell is now denied entirely; I'll work from direct file reads. Next: the gate entries, the check script, the incidence rows, and the strata record.

Reading the full gate entries and the incidence table structure.

Now the incidence rows for W8 -> N±, the full table for counting, the predecessor gate entries, and the ledger's binding of the new record.

The incidence counts check out by direct row count (real_arcs 28 done / 0 partial / 5 open; boundary 23 / 9 / 1). Now the shared modules the producer imports, and the exact binding of result.json in the ledger.

Now the shared modules in detail: `build_slice` (where the retained basepoints come from) and the strata record's `closure_ideals`.

The strata ideals are in split coordinates; I need the basepoint record's convention and the phase matrix to check the producer's T3 point binding.

The conventions line up so far (split coordinates for the ideals and the boundary points; original coordinates for `z0`, `C_k` and `D`). Now the three upstream records: the strata README (closure order, rank/nullity dictionary), the A5-734 structure record (character convention), and the N- real-limits record (the argument being transported).

The N- record and strata record give me the nullity-rank dictionary (nullity = 28 - 2·rank C), the closure-order table, and the exact A5-741 premises. Now the retained chart scripts the producer splices, the arc source, and the selection/relations logs.

The chart script's ring, W-construction guard line, and germ line all match the producer's expectations, and the arc transcription from A5-741 is verbatim. Now the remaining retained inputs and the two doc updates.

All retained inputs line up with the producer's splicing (ring arity 10 with `v -> 0`, germ lines match the regex, selection has 24 entries, relations log feeds the 144). Now the two documentation updates and the row's full citation list.

One substantive question remains on T8: the arcs live in the W8 chart's `s`-coordinates, while the Iso germ `JI` is spliced from the *Iso* script. I need to confirm the two scripts share the same slice coordinates at the same basepoint.

The Iso scripts share the W8 scripts' ring, weights and chart entries, so T8's splice of `JI` into the W8 chart is coordinate-consistent. Last checks: the ledger row's tail content and the predictions-first commit.

All evidence is in hand. The verification is complete; here is the red-team report.

# Red-team review: PR 1153, "a5: W8 -> N+ real limits by the chi_8 transport of A5-741" (A5-742)

Method: read-only. No Python, Singular or other computation ran on this machine; every recorded numeric or algebraic value is judged from `result.json` and the producer source, and is marked `computed (not rerun)` below. Identities over small explicit domains (15 signs, 9 coordinates, 4 germ generator sets) were checked by inspection and are marked `proved`. Git read commands were denied by the harness after the first `git diff --stat`, so the predictions-first commit claim is marked `not rerun`.

## Findings, ranked by consequence

**F1. T4's written inference skips the step that excludes D(W8) straddling into Iso. SLOPPY; conclusion proved, wording defective.**
`README.md:37-38`, `predictions.md:28-30`, ledger row A5-742 ("so with A5-366 ... D preserves the W8 orbit"). As stated — D preserves the W8 closure ideal, the Iso closure ideal and the rank, and the nullity-8 orbits inside the W8 closure are W8 and Iso — the conclusion does not follow: D(W8) is at that point only known to be an irreducible 12-dimensional subset of W8 u Iso, and the named premises do not visibly exclude points of D(W8) inside Iso (dim Iso = 11, per A5-366's dimension list, does not by itself exclude straddling). The repair sits inside the same cited row: closure(Iso)'s orbits are Iso, B9, VB, N+, N- (strata README closure-order table, `docs/evidence/a5-strata-regularity/README.md:77`), and with nullity = 28 - 2 rank C (A5-356, N- record `w8-nm-real-limits/README.md:35`) the rank-10 part of closure(Iso) is Iso alone, so D(Iso) = Iso; then p in D(W8) n Iso gives D(p) in W8 n Iso = empty (orbits are disjoint, A5-366 Theorem 2). Shorter still: W8 = closure(W8) minus closure(Iso) as sets (both orbit decompositions are the same table rows), and T3 alone closes it. Proved. The record should carry one of these sentences; a cold reader of the current two-sentence form cannot reconstruct the step.

**F2. The self-test's mutant set does not cover eight verdict categories, including the N-/N+ ideal exchange the transport rests on. SLOPPY.**
`w8_np_chi8_transport.py:588-628` (docstring line 30: "each verdict rejects its mutant"; `README.md:70`: "rejects seventeen mutated records"). All seventeen listed mutants are genuinely rejected (verified against `verdicts()`, lines 523-585) — but no mutant covers: the T3 pairs `Nm_to_Np`, `Np_to_Nm`, `Xp_to_Xm`, `Xm_to_Xp` (mutants 3-4 touch only W8 and Iso); the boundary-point bindings `point_Nm`/`point_Np`; chi_9's basepoint; three of the four T7 germ keys; the arcs' `iso_nonzero` and `rank_at_0` verdicts; and the whole T9 group — primes degrees `[20, 30]`, orders and `relations == 144`, and the limit-entry set equality. A regression deleting any of those checks from `verdicts()` leaves `--self-test` green. Exposure is bounded: gate `core-a5-w8-np-chi8-transport` (`ci/gates.json:6759-6772`) replays the record byte-for-byte under Singular, so a false `Nm_to_Np: 0` fails the replay; but the self-test's stated guarantee is broader than what it demonstrates.

**F3. The P = -sigma sign claim and several README control values are pinned only by record bytes, not by any verdict. SLOPPY.**
`README.md:27` states "s -> P s with P = -sigma, sigma = (4 5)(7 8)". `verdicts()` pins only the permutation `[1,2,3,5,4,6,8,7,9]` and monomiality (`w8_np_chi8_transport.py:547-551`); the minus signs rest entirely on `result.json` `slice_map.matrix`, whose nine nonzero entries are all `(-1)+(0)*i` — computed (not rerun), and the correct claim for that matrix. A mutant flipping one -1 to +1 passes `--self-test`; it is caught only because `--check` recomputes the true matrix. Same pattern for README control values beyond `predictions.md`: chi_4's 7/7 and X-pair 1 (`README.md:62`), broken's 1/1/37 (`README.md:64`), b-identity's rank 14 (`README.md:65`) — all recorded and byte-pinned, none verdict-pinned. The falsifier "a control that fails for a different reason than stated" finds no instance: each control's stated failure is the recorded one.

**F4. The record pins its six chart inputs and the producer by sha256 but neither shared module it imports. COSMETIC.**
`result.json` "inputs" (`w8_np_chi8_transport.py:509-512`) hashes the four `.sing` scripts and two logs; `strata_regularity.py` and `weight_slice_fiber_relations.py` are unpinned. Their drift is still caught, because `--check` recomputes every value through them and byte-compares the record; the binding is effective but implicit, unlike the chart binding the README advertises (`README.md:79-80`).

**F5. The step the README's transport never names: slice transversality at N+. COSMETIC (covered by a proved row).**
A5-741 checked at N- that the G_2 x C* tangent plus the nine normals spans C^15 (`w8-nm-real-limits/README.md:24-26`); `README.md:47-51` (step 4) lists Schur form, Pluecker, density, blowup and degrees at N+ but not transversality. It is already proved at N+ by A5-415's exact check ("rank 15 together with the slice" at the 27 basepoints including N+). The step-3 arc-level argument needs no transversality at all, so the headline statement is unaffected; one sentence in step 4 would close the wording gap.

## What survived the attack (per claim of the brief)

1. **T1 — exact, as stated.** `equivariance_failures` (`w8_np_chi8_transport.py:122-128`) tests precisely D C_k D = chi_8(k) C_k on all 15 basis matrices, with the correct index pairing (`chi()` lines 96-98; `_c_basis()` enumerates index 0..14, `weight_slice_fiber_relations.py:185-200`). Recorded 0 of 15 fail — computed (not rerun). C(Dz) = D C(z) D follows by linearity; no weaker identity is tested.
2. **T2 — the right points.** `basepoint_image` compares `build_slice`'s z0 for N- and N+, which are the retained basepoints (`weight_slice_fiber_relations.py:251-256` reads `nullity16-basepoints-result.json` and requires one shared boundary point per orbit). Recorded "z0(N+)" — computed (not rerun); consistent with A5-734's independent check.
3. **T3 — right coordinates, both directions.** The ideals come from `strata.closure_ideals()`, split coordinates z'_1..z'_15 (`strata_regularity.py:127-128`); the same chi_8 signs act in split coordinates because the split phases are per-coordinate scalars commuting with every diagonal sign map — proved. The boundary-point binding uses the split-coordinate `boundary_point` — coordinate-consistent — proved (`_phase` docstring, `weight_slice_fiber_relations.py:150-156`). Both directions per pair are recorded; since the sign map is an involution the two inclusions are equivalent, so the doubling is honest redundancy, not independent evidence. All zeros — computed (not rerun).
4. **T4 — see F1.** Conclusion proved; written form incomplete.
5. **T5-T7 — exact and fail-closed.** T5's span check is exact with a per-vector membership test (`w8_np_chi8_transport.py:201-224`); recorded outside_span 0. T6 checks all 105 entries with simultaneous substitution and binds `map-wp-qi.sing` to `build_slice("N+")` (`chart_binding`, lines 281-301) — the binding the falsifier asks for. T7 checks ideal equality, both inclusions, modulo standard bases over Q(i) (lines 316-335) — not radical-level; the raw control (3 nonzero) is recorded. The Iso scripts share ring, weights and chart entries with the W8 scripts (`map-ip-qi.sing` lines 1-6 equal `map-wp-qi.sing` lines 1-6), so splicing JI into the W8 chart is coordinate-valid — proved. I verified by hand from the retained line-226 texts that P carries the N+ W8 germ onto the N- one (the s4<->s5, s7<->s8 exchange with signs cancelling in the quadratic terms) — proved, consistent with the recorded zeros — computed (not rerun).
6. **T8, T9 — the arcs are the real ones.** ARCS is transcribed verbatim from `w8_nm_real_limits.py:78-84` — proved; the transported coordinates in `result.json` equal P(N- arcs) coordinate by coordinate — proved by hand for a, b, c. The chart splice guards its inputs fail-closed (line-149 W-construction, line-226 germ regex, 24-entry selection, 144 relations — all verified against the retained files); the arc map's ten components match ring r's ten variables (v maps to 0) — proved (`map-wp-qi.sing:2`). Ranks 6/10, J_W8 = 0, Iso nonzero on all three arcs — computed (not rerun). The limit points are tested on the 144 relations of the N+ log and on std of each minAssGTZ prime computed in the same run from the N+ relations — the component labels are intrinsic to the N+ chart, with no unstated identification of K(N-) with K(N+). Orders 2, 4, 4; holding sets {20}, {20,30}, {30} — computed (not rerun). The N+ prime data (degrees 20/30, 9/4 linear forms, generator-nonzero counts 0/27, 0/0, 26/0, moved 1/56, nonzero coordinates 19/7/21) equal A5-741's N- table exactly (`w8-nm-real-limits/README.md:149-155`), which is what the D-induced chart isomorphism predicts — strong internal consistency.
7. **The transport — sound.** D is a real orthogonal involution: entries are real signs, and popcount((16+k)&8) = popcount(k&8) for k = 1..15 since 16+k never carries into bit 3 — proved; automorphy is A5-734 (proved, all 1024 basis products). Exclusion and realization both transport by the arc-level argument (`README.md:41-46`): a real arc at N+ maps to a real arc at N- by an involution preserving W8 (T4) and the kernel graph (T1), and A5-741 applies at N- — airtight, and it needs no slice premise. No premise of A5-741 uses real structure that D breaks; the minor-sweep replacement by T1 is justified by rank transport. See F5 for the one premise carried by a cited row rather than named.
8. **Controls — none vacuous.** chi_4 fixes z0(N-) and fails the N+ closure (7/7, X 1); chi_16 (the anti-linear A5-013 conjugation) sends z0(N-) to "other"; broken fails 15/15 at T1 and every closure pair; b without P leaves the germ (2 nonzero, rank 14); the moved limit leaves V(K) (19 relations) — all recorded, computed (not rerun), each failing its stated step. chi_9 is honestly recorded as a projective transport with all-zero closures, not as a failed control.
9. **Bookkeeping — verified by direct read.** Ledger row A5-742 at status proved, citing the record's files including `result.json` (the replay-declaration binding). `incidences.tsv` line 32: real_arcs done citing A5-742, which carries both directions; boundary done citing A5-415 (proved, explicitly covering W8 -> N+ among its 27 basepoints) plus A5-742; identification left partial with the missing A5-731-kind certificate named. Counts from my own row count of the table: real_arcs 28 done / 0 partial / 5 open; boundary 23 / 9 / 1 — both match the claim; `ledger.py` itself not run.
10. **Gates — as described.** `ci/gates.json:6759-6772` declares `requires: ["singular"]`, lists `result.json` under `replays`, and follows the exact cmd pattern of its predecessor `core-a5-w8-nm-real-limits` (lines 6738-6749); the self-test gate (6773-6779) runs both modes and needs no Singular (`self_test` is pure json/dict logic — proved from source). seconds 90.0 versus the recorded 34 s matches the predecessor's generosity for an 83 s record — house-consistent, not far from the record. `ci/pr_checks.sh:108` adds the producer to `checked_files`.

## Sign-convention hunt (brief item 1)

No counter-convention found. The producer's chi_8 (+1 on z_1..z_7, -1 on z_8..z_15, `w8_np_chi8_transport.py:96-98`) matches A5-734's row verbatim; the split-coordinate action (u', -mu', -v') is the same sign list because split phases commute with all diagonal signs — proved; and the one live convention dispute (chi_16 as the popcount form of A5-013, anti-linear) is precisely what the chi_16 control excludes, settled already by A5-734.

## Steelman and verdict

The strongest form of this change: a prediction-first producer that checks D on every object the A5-741 argument touches, with fail-closed guards on every retained input it splices, byte-pinned charts and germs, controls that each fail for the stated reason, and a two-direction arc-level transport that needs no unproved premise beyond T1-T4 plus the proved rows A5-734, A5-366, A5-415 and A5-741 itself. On the evidence in the tree the transfer is sound: I found no mathematical defect, no vacuous control, no README-versus-code mismatch of substance, and no unsupported "done" cell. The findings are wording and coverage debt: F1's missing sentence is the one a reviewer should require before merge, F2's mutant gap is the one to backfill next, and both are one-edit fixes. Runtime (34 s, 87 MB) and the predictions-first commit c57f17af9 are not rerun; the latter could not be checked because git reads were denied mid-session — verify it in the hosted review.

Verdict: SOUND, with F1 and F2 to address before or at merge.
