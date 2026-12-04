# Read-only review of gororoba-quantum 1153 at fe681e308 (sonnet scratch-verifier, session a9)

STATUS: done -- 22 claims, 6 findings

**Basis.** I read only. I ran no Singular, producer, test or git state change. Head is fe681e308. The reply is my only output. I recounted the incidence columns with awk. The `--check` and self-test results are the PR body's own claims and I did not reproduce them.

## Findings, most severe first

1. **Premise gap: transversality at N+ is not checked.**
   - A5-741 rests on transversality: the tangent space of the G_2(C) x C^* orbit (rank 6) plus the nine normals spans C^15 (w8-nm-real-limits/README.md "Setting" and "Exclusion").
   - The transport record has no such check. A grep of the producer for transvers, tangent and g_2 finds nothing. T1 to T9 never state it.
   - predictions.md:32-33 says D "commutes with the g_2 derivations", but that is never tested. The producer shows only that D maps the N- normals into the N+ span (T5).
   - The README, ledger row and PR body say each premise is checked exactly. That is too strong. The A5-415 rank-15 claim at N+ may supply it, but the record does not cite A5-415 for this premise.
   - What would refute this finding: a citation or computation of rank 15 at N+ for the N+ weight slice, or a proof that D normalizes g_2 plus scaling.

2. **The prose "every premise ... checked exactly" overreaches (README.md:3-6; PR body).**
   - T4 (W8 orbit invariance) is a deduction, not computed (predictions.md:28-30).
   - README "Transport" steps 1 to 5 are deductions: the homeomorphism of the graph, the Plucker chart isomorphism, and "preserves degree".
   - T8 and T9 follow from T6 and T7 plus A5-741. They are not independent checks.
   - The README admits "illustrate" for the arcs. The PR body does not.
   - Also, "rank 10 for small r != 0" and "no rank above 10" at N+ are not recomputed. The 12 x 12 minor sweep was dropped, and ranks are sampled only at r = 0 and r = 3/7 (result.json:rank_at_0/rank_at_3_7). The claim holds only through T1, T6 and A5-741's sweep at N-. That is valid but indirect.
   - What would refute this finding: a statement in the body that these items are deductions.

3. **The self-test checks record logic only, not the property the claim rests on.**
   - self_test() (producer:588-628) edits values in a copy of result.json and checks that verdicts() rejects them. It reruns no computation.
   - It does not exercise equivariance_failures, closure_script or slice_map. A D that is wrong in those functions would pass `--self-test`. Only `--check` with Singular would catch it.
   - Seventeen mutants cover a subset of branches. Uncovered branches include chi9, chi4 closures, the point_Nm/point_Np check, np_frame_differ, three of the four germ keys, iso_nonzero == 0, rank_at_0, and the order and prime-degree branches.
   - The `broken` control does mutate the right thing (the character property), and it fails 15 of 15 for the right reason.
   - What would refute this finding: a self-test mutation of D inside the computation.

4. **Some controls are weak or vacuous.**
   - The point_Nm/point_Np membership check (producer:185-188) does not use phi. It reads 0 for every map, including `broken` and chi4 (result.json). It cannot detect a wrong D, so the README and PR body should not present it as a D check.
   - The "identity chart" control (b without P) fails because the N+ germ is a different ideal. That shows P is needed. It does not test the two-sided limit claim.
   - The moved-limit control covers arc a only.
   - chi_16 is plain conjugation with all-ones signs (producer:505). It fails T2 for the stated reason.
   - What would refute this finding: showing that the point check or the identity-chart control tests D itself.

5. **Stale text and a dangling pointer.**
   - The A5-741 ledger row still reads "N+ waits on a check that chi_8 (A5-734) preserves the W8 closure and its arcs" (ledger.tsv:716). The same sentence is in the A5-741 README "Scope". The PR changes the A5-418 row and adds A5-742, but leaves the A5-741 sentence.
   - The A5-415 row still says "27 of 33" (its own basepoint count, so probably fine).
   - What would refute this finding: a decision that the A5-741 text is deliberately frozen history.

6. **Hygiene.**
   - The added diff line for the A5-418 row contains "a work-pool row". It is present unchanged on origin/main in the same row (count 1), so it is not newly introduced. The PR re-adds the line because it edits that row. It still counts as a pool id in a tracked file.
   - The new files contain no pool id, no absolute path and no AI attribution. I grepped added lines for MATH, PROOF, /home, codex, agy, Neon, Advisor and Claude. The commit messages contain no attribution.
   - "compute workstation" appears at README.md:20 and in the ledger row. It is generic, not a host name.

## Claim-by-claim verdicts

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 1 | T1: D C_k D = chi_8(k) C_k, 0 of 15 fail, so C(Dz) = D C(z) D for every z | holds | producer:122-128; result.json chi8 equivariance_failures 0. C is linear in z, so "every z" follows. |
| 2 | T2: D z_0(N-) = z_0(N+) | holds | producer:131-140; result.json chi8 basepoint "z0(N+)" |
| 3 | T3: D carries the W8 and Iso closure ideals onto themselves, exchanges N- with N+ and X+ with X-, by reduction modulo a standard basis | holds | producer:173-190; all six pairs are 0. Each run checks one inclusion. Equality follows because D is an involution. The PR says "both directions" and runs only the forward one for W8 and Iso. |
| 4 | With A5-366, the W8 orbit is D-invariant | partly | A5-366 lists nullity-8 orbits W8, Iso, E8-bar, X+, X-. The argument needs W8 = rank-10 locus in cl(W8), minus cl(Iso). That is a deduction and is not computed (predictions T4). |
| 5 | T5/T6/T7: charts agree under s -> -sigma(s), sigma = (4 5)(7 8), on all 105 assignments; both germ inclusions hold for W8 and Iso | holds | result.json: slice_map image_of [1,2,3,5,4,6,8,7,9]; chart differ 0 and 0; germs all 0; raw N+ germ not in N- germ gives 3 |
| 6 | T8/T9: arcs a, b, c reach C_20, C_20 n C_30, C_30, orders 2, 4, 4 | holds (instances) | result.json limits; "holding" primes are those with 0 nonzero generators. The README says "illustrate". |
| 7 | Controls: chi_4 fixes z_0(N-) | holds | result.json chi4 basepoint "z0(N-)", Nm_to_Np 7 |
| 8 | Controls: chi_16 misses +-z_0(N+) | holds | basepoint "other" |
| 9 | Controls: non-character diagonal fails 15 of 15 and every closure pair | holds | result.json broken: 15; W8, Iso, Nm and Np pairs 1; X pairs 37 |
| 10 | Controls: arc b without the slice map leaves the W8 germ | holds | b-identity jw_nonzero 2, rank 14 |
| 11 | Controls: a moved limit leaves V(K) | holds | 19 relations, arc a only |
| 12 | Controls: chi_9 is projective (-z_0(N+)), recorded and not used as a control | holds | basepoint "-z0(N+)", closures 0 |
| 13 | Transport argument carries every A5-741 premise | partly | Reality holds. D is a real sign diagonal, so real arcs go to real arcs (README:12-14). Finding 1 covers the transversality gap. |
| 14 | Equality of ideals shown in both directions | partly | See claim 3. For N+- the two directions are run separately. |
| 15 | Predictions committed before the producer | holds | c57f17af9 at 14:31:53, producer f34cbffc0 at 14:35:48. "No exploratory run" cannot be checked. |
| 16 | Ledger A5-742 row status "proved" | partly | It matches the README, but see findings 1 and 2. |
| 17 | incidences.tsv W8 -> N+ moves to real_arcs done (A5-742) and boundary done (A5-415 A5-742), identification partial | holds | incidences.tsv:32 |
| 18 | Counts: real_arcs 28/0/5 and boundary 23/9/1 | holds | awk recount: col7 done 28, open 5; col9 done 23, partial 9, open 1; 33 rows |
| 19 | A5-418 gets a dated pointer | holds | the diff shows the 2026-12-03 sentence |
| 20 | The status note and the evidence index are updated | holds | status note diff; evidence README line added |
| 21 | The producer joins the lint lane and the gates | holds | pr_checks.sh and gates.json entries mirror the A5-741 gate (exit 77 skip, replays, requires singular) |
| 22 | Check results (--check reproduced, self-test PASS, ledger.py, lint, 21 tests) | cannot check | the host forbids running them. Static reading is consistent. |

## sha256 of the files I cited

- README.md: `fcc3bfd87842559737aa434f9fcad76efb10f37e7df4f9e2bffd58954998fa39`
- predictions.md: `ae1b630593fa0f8ef749a266c7675cd538a07a8cf6d1eb3d6e6681903717dd04`
- w8_np_chi8_transport.py: `87cc28609c5dab9207e774871df69b921459699dad2befbe14608f4810f4da26`
- result.json: `5e2dc1dd9527498b2a73b1cc36054d01558b42100ee50e527b83f06357f80cc9`
- The four files above are in `docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/`.
- w8-nm-real-limits/README.md (same working/runs/ parent): `676830066dec7a2de7d6c5da0f547310330d50686f8d41d5a70d29b1c55c659e`
- ledger.tsv (in docs/evidence/a5-exceptional-fibers/): `10cb760813d7cb1c92d6829f7677e227f52c2577440ecae692b75a91b1c0f88c`
- incidences.tsv (same directory): `ae13b2849da65a040973168a6aaf3885bc0076d12b9a24384a5d514e52b64328`
- docs/notes/topics/a5-exceptional-fiber-status.md: `208d77ebac6fc30146f2a2b485732c1b3a37cdccbaca15ddf93c19614bc97841`
- ci/gates.json: `76f27ccbc1e7e3eaf97353f9bd825aa7afd9dcf4fa24dcaaf1ace60e23d4d603`

`[gap: step 1]` — the transversality premise of A5-741 is not checked at N+. Everything else I could verify holds.
