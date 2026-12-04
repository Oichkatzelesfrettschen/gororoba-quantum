I'll start by reading the workspace guide, the repository guide, and confirming the tree state.

The workspace guide is outside my readable roots, so I skip it as the brief allows. Let me confirm tree state with single git commands.

Shell is denied in this session, so I work through the read tools alone; I cannot run `git diff` and will note that. Let me map the record directories first.

Now the two producers. Let me check their sizes first.

The germ-equality producer is fully read. Now the induced-map producer and its helpers.

The two producers are read. Now the ledger rows and incidence table.

Now the retained inputs. Let me look at check_column.py (the shared reader), the Singular script's germ line, and the gates.

The germ line is raw before `J=std(J)`, and I verified the README's four cofactor identities against line 226 by hand: all four hold. Now the full gate entries and the retained results.

CI guide noted. Now the induced-map result.json, pr_checks.sh lanes, and the certificate files.

Now the shared reader's lift/span logic and the weight-slice producer's slice and phase.

Phase matrix is diagonal (powers of i), so the reciprocal inverse is sound, and P1 requires both points lie on the closure. Now the rest of check_column.py and the strata record.

`lift_column` solves for G^{-T} directly, so A3's Lm is genuinely recomputed. Now the slice-binding helper used by both R1 and A7, and a check for unparenthesized minus signs in the script's C block.

All C bodies are parenthesized, so the parser's silent-drop branch never fires on this script. Now slice_binding and the strata record.

Now the incidence table's Iso -> N- cell, the strata producer's closure ideals and representatives, and unit.txt.

unit.txt's cofactors are now hand-verified against the script's raw line 226: all four CW identities and one CJ identity reproduce J0 exactly. Let me close out the reader's strictness section and the independence record.

One cross-record binding to confirm: whether the A5-415 record's slice for its tangent-span ranks is the header producer's slice, since A7 leans on it for the header directions.

All targets are now read. Composing the report.

---

# Red-team review: PR 1154 "a5: Iso -> N- induced-map theorem and germ equality"

**Scope.** Shell and all git commands were denied in this session, so `git diff origin/main...HEAD`, commit-order claims (2e00e3fd7, 9bf01fd33, 98c4ce653, 49ab688f8) and every recomputation are **not rerun**; computed values are judged from the retained `result.json` files, the producer sources, and hand arithmetic against retained bytes. The workspace guide lies outside the readable roots and is skipped as the brief allows.

## Findings, ranked by consequence

**F1. Part P's written primality argument has an irreducibility gap. Status: hypothesis (the gap is proved by reading; the conclusion is carried elsewhere).**
`iso-nm-germ-equality/README.md:21-26`, ledger row A5-744 (`ledger.tsv` line 718).
The "Irreducible" bullet shows that no irreducible component lies inside {u' = 0} (equidimensionality vs. dimension 6), but it never excludes a second 11-dimensional component that meets the open part u' != 0 in a proper closed subset. The equivalent missing step — {u' = 0} inside the closure of the u' != 0 part — is true by a one-parameter limit (for a null v', pick a null u'0 with eta(u'0, v') = 0, which exists because the rank-5 form on v'^perp / C v' is split, and run (eps u'0, 0, v')), but the README never states it. The "Reduced" bullet then uses "a point of its only component" (`README.md:24`) before uniqueness of the component is established, and the A5-744 evidence column repeats the gapped form ("one component; Jacobian rank 4 ... so reduced"). The conclusion survives: predictions.md:15-20 designates A5-366 (proved) as the carrier of part P, and the strata record's normality route (`a5-strata-regularity/README.md:172-176`: complete intersection, singular locus in VB of dimension 7, codimension 4, Serre, normal cone, connected, irreducible) is complete. But the README's own replacement ("The argument above needs the rank at one point only", line 31-32) overstates what its written argument delivers. Suggested repair: one sentence for {u' = 0} subset closure(u' != 0), or cite A5-366 explicitly for the "one component" step. This is the one place where A5-744's "proved" status rests on a step weaker than its own text claims.

**F2. The A5-743 self-test never exercises the K3 verdict branch. Status: proved by reading the source.**
`iso-nm-induced-map/iso_nm_induced_map.py:597-620` (22 mutants: K1, K2, K4, K5, K6 present; K3 absent) vs. the K3 verdict logic at `iso_nm_induced_map.py:556-567`.
K3 is one of only two controls with a conditional vacuous rule ("vacuous although Pf(B)(0) != 1"). A mutant `closed_form.controls.K3 = 0` or the lying-vacuous mutant `K3 = "vacuous"` would be rejected by inspection (the retained `pf_B_0` is "32+(0)*i", `result.json:36`), but no mutant tests that branch, so the claim "each verdict rejects its mutant" has a hole exactly at the control with the most logic. Same class, lower weight: `equivariance.flipped_failures` (112 of 210, `result.json:19`) is the recorded evidence that A8's 210 derivation checks discriminate, but no verdict and no mutant cover it — acceptable since it is disclosed as recorded-not-predicted, unlike K3 which is a named control. The germ record does not share this defect: its 20 mutants cover M1 through M6 (`iso_nm_germ_equality.py:404-425`).

**F3. L6 asserts the analytic flatness without citation. Status: hypothesis (a known classical theorem, invoked by assertion).**
`iso-nm-induced-map/theorem.md:89-90`: "This applies to A' = O^an (flat over O with the same completion)".
The flatness of the analytic local ring over the algebraic one is a genuine, nontrivial theorem of comparison theory; the completion half is standard, but "same completion" alone does not give flatness, and no proof or reference is given, in a file that elsewhere names its unformalized dependencies (U2's Pfaffian Cauchy-Binet is named at `README.md:70-71`). The rest of L6 is sound: the tensor chain (flatness gives I^n (x) A' = I^n A'; residue fields equal; degree-one classes of elements are preserved) and the Q(i) -> C base change are correct as written. The whole of L is listed as an owed checked proof (`theorem.md:128-131`), so the dependency is disclosed in aggregate; the flatness step deserves its own name in that list.

**F4. Minor mismatches, documentation level. Status: proved by reading.**
- `iso-nm-induced-map/README.md:30` states the A8 scaling check in the derivation form "C(xi e_k) + xi^T C_k + C_k xi = 0 ... and the scaling", but the scaling solves it with R = -I/2, not R = xi; predictions.md:26 and theorem.md L1 state it correctly, and the producer's separate scaling branch (`iso_nm_induced_map.py:498-503`) is the correct identity C_k - C_k/2 - C_k/2 = 0.
- Ledger row A5-743 (`ledger.tsv` line 717) writes M as "the 10 x 10 minor of F^-1 FH" without theorem.md's E_0 factor (`theorem.md:48`); the two agree only because E_0 = I on this instance, and the producer does include E_0 (`iso_nm_induced_map.py:342-347`). The row should carry the qualifier or cite A1x.
- Latent parser weakness, no retained-record defect: `check_column.py:170-175` silently drops a C entry whose body has an unparenthesized leading minus (raising only for F/FH). Every C body in `map-im-qi.sing:5-119` is parenthesized, and `slice_binding` independently requires a < b, skew mirrors, and exactly 105 distinct pairs (`w8_nm_real_limits.py:170-192`), so the retained script is safe; a future script could lose an entry to the silent branch.

## What held under attack

- **Part E (claim 1), hand-verified from retained bytes.** All four README cofactor identities hold against the raw line `map-im-qi.sing:226` (I checked -16 i s7 = g_2+g_3-2 g_4, 8 i s8 = g_2-g_3-8 s2 s7, q = -g_4-4 s2 s8+4 i s7, s4 = i g_1 by expansion); conversely g_4 = -q-4 s2 s8+4 i s7 and the two linear combinations put g_2, g_3 in J0, so (g_1..g_4) = J0 as ideals of Q(i)[s] with unit-free cofactors. The `ideal J=` regex stops at the first semicolon, before `J=std(J)`, so "before any standard basis or component step" is exact. `unit.txt:1-27` records NJ 4, JG = (s8, s7, s4, quadric) = J0 as a set, W 1; I hand-verified all four CW identities and the CJ 2 record against line 226. Computed, not rerun, for the producer's replay of these.
- **Part R (claim 2).** The pullback uses z(s) = z_0(N-) + sum s_k n_k of build_slice("N-") (`iso_nm_germ_equality.py:90-100`), the same parametrization object as `slice_binding` (`w8_nm_real_limits.py:163-165`) and `source_equations`; the phase matrix is diagonal powers of i (`weight_slice_fiber_relations.py:150-156`), so the entrywise reciprocal inverse is exact; R3 binds the generators to `closure_ideals()["Iso"]` in the strata context (computed, differ 0); M4 (phase removed) is recorded 4 of 4 rejected. Not rerun; consistent across three independent code paths.
- **Part P's computed inputs.** P1 requires both points to satisfy the four generators before ranking (`iso_nm_germ_equality.py:277`), so the rank-4 point is on the closure; E4's Gram machinery is correct (rank >= 3 quadric irreducible over Q(i); J0 = three linears plus a rank-5 quadric, prime of height 4, germ dimension 5 = 11 + 9 - 15).
- **Controls M1-M6 (claim 4).** The normal-form reduction implements reduction modulo coprime-leading-term Groebner bases (J0 and every mutant ideal), terminating and confluent by inspection; M1's mutant (s4, s7, s8^2, q) genuinely has radical J0 and a different scheme, and is rejected (3 of 4, `result.json:13`); all six controls fire (`result.json:12-22`); M6 requires both its sub-counts nonzero (`iso_nm_germ_equality.py:390-392`).
- **Independence (claim 6).** The bounding argument is sound: a local relation clears to a polynomial relation with w(0) = 1, (w-1)·sum lands in m I_W, and relations map forward into every A_K, so rank 17 at K = 3 excludes all local relations; the per-weight-piece ranks are complete because J0 and m I are homogeneous for the torus weights — I hand-checked the quadric (2+2 = 3+1 = 1+3 = 4) and each linear generator is a single variable. `independence.json` confirms the 12, 15, 17, 17 piece sums. Computed, not rerun.
- **A1-A8, K1-K6 (claim 7).** Each item tests what its row says; A2 is a universal skew identity and therefore insensitive to C-entry corruption, but the C block is independently bound by R1/A7 against `build_slice` with mirror and count discipline (105/0), and the K5 deviation is honestly disclosed with the 24-entry blind spot explicitly attributed to A5-731's span certificate, which covers all 126 quadruples by its reader's arity and index discipline (`check_column.py:295-330`); the corrected K5 negates an entry on a nonzero-minor, non-selected row and is recorded to change 2 entries (`result.json:9`); c = -2/32^3 = -1/16384 checks by hand.
- **Theorem U, L (claim 5).** U1 is correct (E restricted to B u q is unipotent, Pf(B) pf4(S,q)); U2's m I_S claim is justified by row expansion of an order-6 Pfaffian into entries times 4-Pfaffians; the A2 scalings Pf(B)^3 and Pf(B_H) follow from W = Pf(B)^2 S_F and N_H = Pf(B_H) S_FH with a degree-2 four-by-four Pfaffian; L3's inverse-function step is backed by the measured tangent 6 / joint 15 on both slices; no hidden use of reducedness (the scheme structure is carried by an ideal equality, and J0 is prime by E4) and no hidden choice of slice (U3 reduces to P(0), E(0), and A3 verifies the composite against the independently lifted G). L6's flatness is the one asserted step (F3).
- **Bookkeeping (claim 8).** Ledger statuses as recorded: A5-743 "survives" (honest: U and L are paper parts), A5-744 "proved" (defensible via A5-366 as carrier, but see F1). The identification cell stays partial with the owed items named exactly (`incidences.tsv` line 29: "the universal Pfaffian lemma and the G_2(C) x C^* local-product step are owed as checked proofs"; real arcs open). Four gates exist for the two producers (`ci/gates.json:6759-6793`), the two `--check` gates bind their `result.json` under `replays`, the self-test gates run both normal and -O modes, and `ci/pr_checks.sh:108,164` names both producers in the lint and types lanes.

## Verdict

I could not break either row's conclusion. The germ equality's E and R parts are exact and internally cross-consistent to the point of surviving hand verification of their retained cofactors; the one real defect is that A5-744's own write-up of part P asserts "one component" through a hole its backstop row (A5-366, proved) does cover — fix F1 before merge, ideally with F2's missing mutant and F3's citation in the same change.
