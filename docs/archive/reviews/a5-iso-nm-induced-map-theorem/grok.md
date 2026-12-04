I will review the pull request from the retained records and the producer source, without rerunning the computations. First I read the workspace and repository guides, then the diff and the two evidence directories.

The guides are loaded. Next I take the diff scope and the two record directories, then the ledger rows the claims cite.

The theorem and both READMEs are in hand. I am reading the producers, the retained results, and the ledger rows they cite.

The ledger marks A5-744 proved and A5-743 survives. I am checking the producers against the statements they are said to certify, still without rerunning them.

"Proved" is not justified for A5-744. The ideal equality \((g_1,g_2,g_3,g_4)=J_0\) in \(\mathbb{Q}(i)[s_1,\ldots,s_9]\) holds by hand. The identification of that ideal with the Iso closure on the slice rests on part P, and the argument written for P does not reach a prime ideal.

The fiber-cone map is the recorded inverse transpose \(L_m=G^{-T}\), once L4's class sentence and L6 are granted. The first step a referee rejects is L4's ideal equality.

Hashes of the current producers, `map-im-qi.sing`, `unit.txt`, `span.txt`, `check_column.py`, `strata_regularity.py`, `verify_regularity_independent.py`, and `weight_slice_fiber_relations.py` match both `result.json` files. The algebraic replays were not rerun. `git diff --stat origin/main...HEAD` is 15 files, \(+1805/-4\), head `f41ff51`.

## A5-744, "proved"

Part E is proved by inspection, not by the unre-run producer. On `map-im-qi.sing:226` the four generators are
\(g_1=-i s_4\), and the three longer polynomials in \(s_1,\ldots,s_9\). The cofactors in `iso-nm-germ-equality/README.md:43-48` and the records `CW`/`CJ` in `unit.txt:8-27` give both inclusions in \(\mathbb{Q}(i)[s]\), with witness `W 1` (`unit.txt:7`). The fractions \(1/16\) and \(1/8\) in `CW` are coefficients in \(\mathbb{Q}(i)\). None is a function vanishing at the origin. The same arithmetic gives \(s_4=i g_1\), \(-16 i s_7=g_2+g_3-2 g_4\), \(8 i s_8=g_2-g_3-8 s_2 s_7\), and \(q=-g_4-4 s_2 s_8+4 i s_7\). The reducer in `iso_nm_germ_equality.py:149-167` is a second check of one inclusion. Its result, `nonzero_normal_forms: 0`, is not rerun.

The Gram matrix of \(q=s_5^2+4 s_3 s_6+4 s_1 s_9\) in \((s_1,s_3,s_5,s_6,s_9)\) is the invertible matrix with \(1\) in the \(s_5\) slot and \(2\) in the pairs \((s_3,s_6)\) and \((s_1,s_9)\). Rank \(5\) is proved by that matrix. A rank-\(5\) quadratic is irreducible, so \(J_0=(s_4,s_7,s_8,q)\) is prime of height \(4\). The germ in the \(9\)-space has dimension \(5\). `result.json` records `"gram_rank": 5`. That replay is not rerun.

Part R is the right composition, and the equality is not rerun. `pullback` (`iso_nm_germ_equality.py:126-131`) builds \(z(s)=z_0+\sum s_k n_k\) from `build_slice("N-")`, multiplies by the reciprocal diagonal of `_phase_matrix` (`weight_slice_fiber_relations.py:155-156`, diagonal of \(i^{\mathrm{popcount}}\)), and applies \(\mu',\eta(u',u'),\eta(v',v'),\eta(u',v')\) with `ETA` from the independent verifier. `script_germ` parses `ideal J=` and compares. That is not a file compared with itself. `strata_differ` (`:282-298`) compares those polynomials in \(z'\) with `closure_ideals()["Iso"]` (`strata_regularity.py:142-146`) before substitution. `result.json` has `"differ": 0` and `"strata_differ": 0`.

Part P is the gap. The weakest step is `iso-nm-germ-equality/README.md:21-23`: an irreducible base and irreducible fibers do not make the total space irreducible. The null-cone dimension count itself is the standard one for a rank-\(7\) diagonal form. `ETA` (`verify_regularity_independent.py:88`) has entries \(\pm 1\), so the form is nondegenerate, each nonzero null \(u'\) has radical \(\mathbb{C} u'\) on \(u'^\perp\), and the fiber is a rank-\(5\) quadric cone of dimension \(5\). Dimension \(11=6+5\) and the complete-intersection claim can stand. Irreducibility of the family does not.

The reducedness sentence (`README.md:24-26`) is the next gap. Jacobian rank \(4\) at `REPS["Iso"]` (`strata_regularity.py:110-114`, the documented open-orbit representative; the vanishing check is `iso_nm_germ_equality.py:277`) says that point is regular. "Reduced at one point" plus "a complete intersection has no embedded component" is not Serre's criterion. Cohen-Macaulay gives \(S_1\). \(R_0\) needs the singular locus to be closed and to omit the generic point. The ledger basis of A5-744 (`ledger.tsv`, status `proved`) copies this one-point argument.

`predictions.md:15-20` cites a stronger route: A5-366, Jacobian minors vanishing only on \(\overline{VB}\) of dimension \(7\), normality by Serre, hence a domain. That route is Theorem 2 of `a5-strata-regularity/README.md:172-176` (computation 6, not rerun here). The germ README calls it a different argument and says the one-point rank is enough (`README.md:31-32`). Status `proved` follows the weaker writeup. The falsifier for that status fires.

Controls M1–M6 can fail. By the same hand expansion, \(g_2\equiv s_8(-4 s_2+4 i)\) modulo \((s_4,s_7,s_8^2,q)\), so M1 rejects an ideal with the radical of \(J_0\). M2 leaves \(4 i s_8\). M3 sees \(-i s_5\) on `map-ip-qi.sing:226`, which is outside \(J_0\). M4 drops the phase, M5 negates the first nonzero `CW` line (`unit.txt:8`), and M6 shifts by \(n_8\) (`shift=7` at `iso_nm_germ_equality.py:338`). Counts in `result.json` (`M1: 3` through `M6: {3,3}`) are not rerun.

## The induced map

Theorem item 1 (`theorem.md:41-42`) says \(\psi:(S_W,0)\to(S_H,0)\) carries the header germ onto \(V(J_0)\). L3 (`theorem.md:77-79`) defines \(\psi\) by \(z(s)=g(s)\,z_H(\psi(s))\) and concludes that \(\psi\) carries the weight germ onto the header germ. Item 2 (`:43-44`) follows L3: \([h_j]\mapsto\sum_k L_m[k,j][PF_{\mathrm{sel}\,k}]\). The reversed sentence in item 1 does not flip that matrix.

U1 holds. \(E=\begin{pmatrix}I&B^{-1}X\\0&I\end{pmatrix}\) preserves each coordinate subspace \(B\cup q\), and the restriction is unipotent of determinant \(1\), so \(\mathrm{Pf}(T[B\cup q])=\mathrm{Pf}(B)\,\mathrm{pf}_4(S,q)\) exactly (`theorem.md:61-62`).

U2 holds as a congruence. Pfaffian Cauchy-Binet, applied to \(E\) and then to \(P\), plus the Laplace expansion of a \(6\)- or \(8\)-Pfaffian of \(S\) (entries of \(S\) lie in \(\mathfrak{m}\), so those terms lie in \(\mathfrak{m} I_S\)), gives `theorem.md:63-67`. Replacing \(E\), \(P\), and \(\mathrm{Pf}(B)\) by their images in \(R/\mathfrak{m}\) does not change the class.

L4 (`theorem.md:80-81`) is the first step that does not follow. "By U, \(\psi^* I_H=I_W\)" cites a statement modulo \(\mathfrak{m} I_S\) for an equality of ideals. The class sentence does follow on this instance: \(R(0)=I\), and A1x gives \(X(0)=0\) in both frames, so \(E(0)=I\), and U1–U2 give \([h_j\circ\psi]=[H_j]\) in \(I_W/\mathfrak{m} I_W\). A5-731 then gives \([H_j]=\sum_k L_m[k,j][PF_{\mathrm{sel}\,k}]\) with \(L_m=G^{-T}\). The Rees isomorphism wants the exact invertible congruence, which is true and is not what U2 states. The fiber-cone matrix is still \(L_m\).

L6 (`theorem.md:84-95`) is sound for one flat local extension with the same residue field: flatness gives \(I^n\otimes_A A'\cong I^n A'\), and a module killed by \(\mathfrak{m}\) base-changes along \(A'/ \mathfrak{m} A'\cong k\). The analytic local ring and the completion of a slice over \(\mathbb{C}\) are that situation. The certificates are over \(\mathbb{Q}(i)\). The displayed equalities do not cover that field extension. The next sentence (`:94-95`), base change of the fiber cone, does. No step of U or L uses reducedness. The frames and the two slices are named in the statement; they are not a hidden choice. The induced-map README stays inside what theorem.md proves (`README.md:58-78`). The germ README's "establishes (G0)" does not.

Part I's truncation bound holds. A constant relation in the local ring clears to a polynomial relation modulo \(J_0+\mathfrak{m} I\) by a factor \(w\) with \(w(0)=1\) (`theorem.md:100-104`; `independence.py:11-13`). Reduction modulo \(s_2^K\) sends that relation to a relation. It cannot hide one. Rank \(17\) at \(K=3\) is enough. The numbers \(12,15,17,17\) are read from `independence.json` (`iso_nm_induced_map.py:385-387`), not recomputed. Not rerun.

## Acceptance and bookkeeping

A1–A4 and A6 recompute what their rows name (`iso_nm_induced_map.py:205-383`, `:406-448`). A2 is the polynomial Schur identity on \(126+17\) Pfaffians. A3 builds \(M\) from \(E_0 F^{-1} FH\), with \(c=\mathrm{Pf}(B_H)(0)/\mathrm{Pf}(B)(0)^3\). A5 and the header half of A7 bind retained JSON to the predicted integers (`:385-387`, `:467-478`); the rows say that. The weight half of A7 recomputes the \(C\) block, tangent rank, and joint rank in `slice_binding` (`w8_nm_real_limits.py:152-193`), under \(G_2(\mathbb{C})\times\mathbb{C}^*\), matching L2. K1–K5 change \(G\), \(\overline{Q}\), the power of \(\mathrm{Pf}(B)(0)\), kernel columns \(7\) and \(8\), and `SC[47,5]` on a row where \(M\) is nonzero (`:362-368`; `result.json` `K5_entry`). Each difference count is positive in the retained record (not rerun). K6 is the identity map when \(X(0)=0\), and the verdict accepts `vacuous` only for K3 and K6 (`:559-565`). The \(15\) scaling checks in A8 (`:498-502`) are the identity \(C_k-\tfrac12 C_k-C_k\tfrac12=0\), true for every linear \(C\). The README says so (`README.md:77-78`). The \(210\) derivation checks are the real test; the sign-flipped count \(112\) of \(210\) is stored and is outside `verdicts`.

A5-743 is `survives`, not `proved` (`ledger.tsv`). The basis text still says the germ is open, then the `2026-12-03` clause closes it. A5-744 is the word `proved`, on the weak part P. The Iso \(\to\) N- cell stays `partial` (`incidences.tsv:29`). `ci/gates.json:6759-6792` has four gates whose commands are `--check` and `--self-test` (normal and `-O`) for the two producers. `ci/pr_checks.sh:108` and `:164` pass both files to ruff and to mypy. Those gates were not run in this review.

## Statements a formalization has to carry

U2. Let \(R\) be a commutative ring, \(\mathfrak{m}\) an ideal, and \(T\) a \(15\times 15\) skew matrix over \(R\) in blocks \(B\) (\(6\times 6\)), \(X\) (\(6\times 9\)), \(D\) (\(9\times 9\)), with \(\mathrm{Pf}(B)\) a unit and every entry of \(S=D+X^T B^{-1} X\) in \(\mathfrak{m}\). Set \(E=\begin{pmatrix}I_6&B^{-1}X\\0&I_9\end{pmatrix}\) and \(I_S=(\mathrm{pf}_4(S,q))_q\). For every \(15\times 15\) matrix \(P\) and every \(10\)-set \(K\),
\[
\mathrm{Pf}((P^T T P)[K])\equiv\sum_q \mathrm{Pf}(B)\,\det((EP)[B\cup q,\,K])\,\mathrm{pf}_4(S,q)\pmod{\mathfrak{m} I_S},
\]
and the right-hand side depends on \(E\), \(P\), and \(\mathrm{Pf}(B)\) only through their images in \(R/\mathfrak{m}\). The proof obligations are the Pfaffian Cauchy-Binet formula, U1, and the Laplace step that a \(6\)- or \(8\)-Pfaffian of \(S\) lies in \(\mathfrak{m} I_S\).

L6. Let \((A,\mathfrak{m})\to(A',\mathfrak{m}')\) be flat and local, with \(\mathfrak{m}'=\mathfrak{m} A'\) and \(A'/\mathfrak{m}'\cong A/\mathfrak{m}=k\). For an ideal \(I\) and every \(n\ge 1\), \(I^n\otimes_A A'\cong I^n A'\), and \(I^n/\mathfrak{m} I^n\to I^n A'/\mathfrak{m}' I^n A'\) is a \(k\)-linear isomorphism sending the class of \(f\) to the class of its image. A second statement, not the same equality: for a field extension \(k\to k'\), \(F(I)\otimes_k k'\cong F(I(A\otimes_k k'))\). The certificates use \(k=\mathbb{Q}(i)\); the analytic germs use \(\mathbb{C}\). The arrow between the two slices is \(\psi^*\), which this isomorphism does not provide.

## Conjectures

The four polynomials on `map-ip-qi.sing:226` generate \((s_5,s_7,s_8,s_4^2+4 s_3 s_6+4 s_1 s_9)\). Hand proof: \(s_5=i p_1\), \(16 i s_8=(p_2+p_3)+2 p_4\), then \(8 i s_7=8 s_2 s_8-(p_2-p_3)\), then \(q_+=p_4-4 s_2 s_7-4 i s_8\), and each \(p_j\) expands back into that ideal. No record states this. The geometric claim, that this is the Iso closure along `build_slice("N+")`, is open. Falsifier: one of the four pullbacks differs from `ideal J`. Cheapest test: the R2 path with orbit `"N+"` and `map-ip-qi.sing`.

The \(u'\neq 0\) piece of \(V(I)\) is a \(G_2\)-homogeneous bundle over the null cone minus \(0\). The strata note already uses transitivity on nonzero null vectors for \(X_+\) (`a5-strata-regularity/README.md:178-179`) and does not use it for Iso. Falsifier: two \(G_2\)-stable pieces of the \(u'\neq 0\) set, both of dimension \(11\). Cheapest test: write the set as \(G_2\times_{\mathrm{stab}}(\text{rank-}5\text{ cone})\) from that transitivity.

A constant shear of \(F\) with \(X(0)\neq 0\) makes K6 non-vacuous and keeps \(L_m=c\,SC^T M\) only when \(E_0\) is present. Falsifier: A3 fails after one unipotent shear, or it survives with \(E_0\) omitted. Cheapest test: one shear in `closed_form` (`iso_nm_induced_map.py:340-369`). Not run.

## Defects

- `iso-nm-germ-equality/README.md:21-26` and the A5-744 basis in `ledger.tsv`: part P's irreducibility and the jump from one regular point to a reduced complete intersection. Consequence: status `proved` is ahead of the written proof. Repair: cite A5-366's Jacobian locus, or add the homogeneous-bundle step and the closedness sentence for \(R_0\).
- `theorem.md:80`: "By U" for an equality of ideals. The fiber-cone class sentence on the next line is the part U2 gives.
- `theorem.md:41-42` against `:77-79`: the germ arrow in item 1 is the inverse of the \(\psi\) used in item 2.
- `theorem.md:86-89` against `:94-95`: the flat-extension display assumes one residue field; the \(\mathbb{Q}(i)\to\mathbb{C}\) step is only the following sentence.
- `iso-nm-germ-equality/predictions.md:15-20` describes a Jacobian-locus proof "by hand" in the README. The README substitutes the one-point rank.
- `iso_nm_induced_map.py:498-502`: the \(15\) scaling rows of A8 cannot fail. Disclosed at `iso-nm-induced-map/README.md:77-78`.
- A5-743's basis still lists the germ among the open parts, then withdraws it in the dated clause. The status `survives` matches the open state of U and L.

## Claim table

| Claim | Verdict |
|---|---|
| 1, part E, witness \(1\), cofactors in \(\mathbb{Q}(i)[s]\) | proved, from `map-im-qi.sing:226` and `unit.txt:1-27` |
| 2, part R, the stated pullback, line 226 | composition proved by the source; \(0\) differences not rerun |
| 3, part P, prime, zero set the Iso closure | hypothesis; irreducibility and \(R_0\) are unproved as written; Jacobian rank \(4\) not rerun; orbit dimension \(11\) is A5-366 |
| 4, M1–M6 can fail, including one radical twin | proved for M1–M3 by the polynomials; M4–M6 not rerun, and the mutations are real |
| 5, U, L, the instance matrix | U1, U2, L6's same-field case proved as sketches; L4's ideal sentence fails as cited; \(L_m=c\,SC^T M\) not rerun |
| 6, truncation bounds the local statement | proved as a deduction; ranks not rerun |
| 7, A1–A8 and K1–K6 | each row tests what it names; K6 and the scaling rows are vacuous and disclosed; numeric counts not rerun |
| 8, both rows `proved`; cell partial; four gates | A5-743 is `survives`; A5-744's word is `proved` on a weak step; the cell is partial (`incidences.tsv:29`); the four commands name the two producers (`gates.json:6759-6792`); lint and mypy list both files (`pr_checks.sh:108`, `:164`); gates not run here |
