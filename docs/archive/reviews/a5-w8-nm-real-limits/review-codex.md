<!-- Retained verbatim except that local paths, local file links and the host alias are redacted to repository-relative links and neutral words. -->

**Verdict**
The mathematical core survives review, but PR 1133 is not merge-ready. Two repository defects block it, and the realization argument needs one explicit bordered-kernel transition before A5-741 should move from `survives` to `proved`.

**Ranked Findings**
1. **BLOCKER — unresolved conflict marker.** `docs/archive/reviews/README.md:15` contains `||||||| 00f72508f`.
   **Measured:** `git diff --check origin/main...HEAD` reports `docs/archive/reviews/README.md:15: leftover conflict marker`. Remove the marker before review or merge.

2. **SERIOUS — the Singular replay gate cannot skip correctly.** `ci/gates.json:6737` prints `skipped:` and exits 77 but omits `"requires": ["singular"]`. `ci/run_gates.py:208` treats status 77 as `SKIP` only when `requires` exists; otherwise it is `FAIL`. The repository contract at `tests/ci/test_run_gates.py:211` also rejects this shape. Add the requirement field.

3. **SERIOUS — realization skips the bordered-kernel transport.** `docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md:60` applies curve selection to the graph of the five-plane map `z -> ker C_z`, then `README.md:62` immediately says `ker L` tends to `P`. Literally, `P` changes dimension there. Add the proved A5-411 step: every graph-fiber five-plane contains `z_0`, and the continuous map `Q -> Q intersect z_0^perp` carries `ker C_z` to the bordered four-plane `ker L_z`. The missing premise is already proved at `docs/evidence/a5-exceptional-fibers/ledger.tsv:407`; this is a proof-record gap, not new mathematics.

4. **MODERATE — claim 6 needs two explicit standard identifications.**
   - `README.md:79` needs a fixed coordinate volume form for `Lambda^4 V* ~= Lambda^5 V`; the raw four-Pfaffians describe the rank-four support, and complementary signed coordinates describe its five-dimensional annihilator.
   - `README.md:87` needs relative-`Proj` base change to identify the fiber with `Proj(Rees(I) tensor k(z_0)) = Proj F(I)`. Eisenbud–Harris IV-22 and IV-23 establish graph closure and the Rees `Proj`, but do not state the fiber-cone step; the registered source route appears at `docs/notes/topics/a5-methods-and-sources.md:34`.
   - The remaining premises hold: the selected 24 Pfaffians generate the local Pfaffian ideal at `docs/evidence/a5-kernel-attachments/README.md:971`, and A5-416 proves the resulting linear embedding at `docs/evidence/a5-exceptional-fibers/ledger.tsv:412`.

5. **SLOPPY — gate duration is understated.** `ci/gates.json:6742` declares `45.0 s`; the authorized replay measured `64.36 s`. `ci/run_gates.py:3` defines this as measured duration, and `ci/run_gates.py:238` uses it for `--max-seconds` selection. Record at least the observed duration, preferably with modest host variance.

**Claims**
1. **COMPUTED — passes.** The remote replay reports 105 equal entries, tangent rank 6, and joint rank 15; retained values are at `result.json:286`. `slice_binding()` constructs the independent frame at `w8_nm_real_limits.py:139`.

2. **PROVED — passes.** The W8 ideal is generated in `map-wm-qi.sing:226`; the Iso germ is `J_W8 + (s8)` in A5-731/A5-733 at `ledger.tsv:707` and `ledger.tsv:708`. The record states both at `README.md:30`.

3. **PROVED — passes.** A5-366 exhausts the nullity-eight orbits at `ledger.tsv:362`. The retained representative table gives patterns `W8`, `W8+Iso`, `Ehat+Xp`, and `Ehat+Xm`; therefore only W8 and Iso occur inside the W8 closure.

4. **PROVED — correct as written for `ker C`.** A5-415 supplies equivariance, a six-dimensional local orbit chart, invariance of the source stratum, and `g(z) -> 1` at `ledger.tsv:411`. The measured rank-15 premise is at `README.md:21`. The final statement for bordered kernels should cite the same row’s transported-plane clause explicitly.

5. **PROVED, with the wording repair in finding 3.** Mumford I.10, Corollary 1 gives equality of complex-topological and Zariski closures for constructible sets; its application and hypotheses are recorded at `docs/notes/papers/mumford-1999-red-book-varieties-schemes.md:104`. Basu–Roy Theorem 1 gives a continuous semialgebraic path inside the graph at `docs/notes/1803.00505.md:31`. Real and imaginary coordinates give real doubly pure points by A5-411.

6. **PROVED, with the explicit identifications in finding 4.**
   - The Schur kernel isomorphism at `README.md:75` follows from the displayed skew block decomposition in `map-wm-qi.sing:143`.
   - The rank-four Pfaffian/Plücker statement at `README.md:79` is the standard exterior-square identity after fixing the coordinate volume.
   - Eisenbud–Harris Proposition IV-22 and Theorem IV-23 give the graph closure and Rees blowup; relative-`Proj` base change gives `Proj F(I)`.
   - A5-475 gives `F(I)=Q(i)[y]/K` at `ledger.tsv:471`; A5-447 gives the two reduced components at `ledger.tsv:443`.

7. **COMPUTED — passes.** The authorized producer replay reproduced the record byte-for-byte. Arc values occupy `result.json:3`, `result.json:39`, `result.json:77`, `result.json:116`, and `result.json:149`; prediction verdict logic is at `w8_nm_real_limits.py:318`.

8. **COMPUTED — passes.** The two W8 limits satisfy all 144 relations at `result.json:218` and `result.json:239`; the two mutants fail 8 and 19 relations at `result.json:260` and `result.json:281`. Prime memberships place `a` on degree 20 alone and `b` on both.

9. **STATUS — keep `survives` at this head.** Claim 6 is mathematically sound, but claim 5’s five-plane-to-four-plane transition remains implicit. After adding that sentence and the two claim-6 citations, no scientific condition remains and A5-741 should become `proved`. The conflict marker and gate defects block merging but do not lower the mathematical status.

**Scope**
- **HONEST.** `README.md:149` limits the result to the retained N- basepoint and states that N+ waits on preservation of the W8 closure and admissible arcs under `chi_8`; A5-734 proves only the basepoint transport at `ledger.tsv:709`.
- **HONEST.** `README.md:152` says two arcs exhibit two points, while the deduction covers the fiber.
- **HONEST.** `predictions.md:3` discloses that exploratory runs selected the values before the retained replay; “committed first” means before the recorded run, not before first observation.

**New Questions**
- **Tangent-span conjecture — false literally, PROVED counterexample.** Reparameterize arc `a` by `r -> r^2`. Its derivative is zero, hence lies in `span(s1,s2,s6)`, but its limit remains on `C_20` alone. A corrected hypothesis must require a primitive arc with nonzero first derivative. The cheapest test then parameterizes `s=r v+r^2w+r^3q` with nonzero `v` in that span, solves `J_W8`, and evaluates both retained prime ideals on the leading Pfaffians.
- **Component intersection — COMPUTED/CERTIFIED.** `C_20 intersect C_30` has affine-cone dimension 5, hence projective dimension **4**, degree 10, and 31 minimal generators at `docs/evidence/a5-w8-special-fiber-subloci/README.md:91`.
- **Pfaffian order stratification — false, PROVED by reparameterization.** Replacing `r` by `r^m` preserves the limit point while multiplying the first nonzero ten-Pfaffian order by `m`. The order cannot stratify `Gamma_0` as a point set. A normalized valuation, divided by the minimum positive valuation of the slice coordinates, is a possible hypothesis; two primitive arcs with the same limit and different normalized orders would falsify it.

**Validation**
- **Measured:** remote head `66342a975`, clean; Python 3.14.9, SymPy 1.14.0, python-flint 0.9.0, Singular 4.4.1.
- **Measured:** `w8_nm_real_limits.py --check` → `record reproduced ; predictions held`, `64.36 s`, 80,124 KiB.
- **Measured:** normal and optimized `--self-test` → `PASS`; targeted pytest → `2 passed in 0.22s`.
- A later independent intersection query was not run because SSH began rejecting a system ssh configuration file ownership. The dimension above comes from the retained certified A5-722 record.
- The worktree remains clean at `66342a975`; the review changed no file.
