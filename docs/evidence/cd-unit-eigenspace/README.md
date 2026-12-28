# The unit eigenspace of left multiplication, and a theorem that fails at dimension 32

For a doubly pure a of A_n put S_a = L_a^2 + |a|^2. Its kernel always holds the four-dimensional H_a = span(e_0, a, a u, u), with u = e_(2^(n-1)) the newest unit. Moreno (math/0512517, Theorem 3.5) states that for
n >= 3 it holds a nonzero vector orthogonal to H_a as well, that is, 1 is in Spec(a). **At every n >= 5 this is false for almost every a**, by a lemma of Pixton (2009); see [Prior result](#prior-result). This record adds an
explicit integer witness, the step where the proof fails and a Lean proof. At n = 5 the element

    a = e_1 + e_2 + e_12 + e_25,   |a|^2 = 4,

has ker S_a = H_a. [`unit_eigenspace.py`](unit_eigenspace.py) checks it in integers.

## Result

1. **The witness.** With b = a u = -e_9 + e_17 + e_18 + e_28, F = a a^T + b b^T + 4 e_0 e_0^T + 4 e_16 e_16^T is four times the orthogonal projection onto H_a. An integer matrix T, a polynomial in S_a with
   entries of absolute value at most 7, satisfies T S_a = 16 - 4 F. So S_a x = 0 gives 4 x = F x, and x lies in H_a.
2. **Corollary 3.6 fails with it.** It states dim ker S_a >= 8; the dimension here is 4. Two fixed elements at each of n = 5, 6 and 7 also give 4, and two at each of n = 3 and 4 give 8.
3. **The gap in the proof.** The proof assumes ker S_a = H_a, notes that S_a is symmetric on the orthogonal complement of H_a, and concludes <S_a x, x> != 0 for every nonzero x there. That holds for a definite S_a. But
   trace L_a^2 = -2^n |a|^2, since every row of L_a has squared length |a|^2 and L_a is skew, so trace S_a = 0, on the complement as well, and a nonzero S_a is indefinite there.
4. **What stays true.** 1 is the mean of the 2^n eigenvalues of -L_a^2 / |a|^2, for every n. For that reason some nonzero x orthogonal to H_a has |a x| = |a| |x| (Lemma 3.4). It is an eigenvector only when a further condition holds.
   So the theorem takes a mean for a member of the spectrum.
5. **One step of Corollary 4.5 fails.** Its proof uses that (a, -|a| u) is a zero divisor of A_(n+1) for every doubly pure a. For the witness, e_1 + e_2 + e_12 + e_25 +- 2 e_48 is invertible in A_6.

In the terms of [Components](../stiefel-pfaffian-higher/README.md#components-at-n--6-to-9), (a, |a| u) is a Stiefel element, and it is a zero divisor exactly when the eigenvalue -|a|^2 of L_a^2 has multiplicity above 4. If Theorem 3.5
held, f_6 would vanish at every such point.

## Formalization

gororoba-math proves in Lean, at commit `bef39df32`, in `lean/GororobaMath/CayleyDickson/UnitEigenspace.lean` (sha256 `63f06099c28884df5d707c6bb54e323558d18d00619089e86713d8f7da4a5826`):

| Statement | Theorem |
|---|---|
| ker S_a = H_a for the witness, and its dimension is 4 | `mul_mul_eq_iff_mem_unitPlane`, `finrank_unit_eigenspace` |
| Theorem 3.5 fails at n = 5 | `exists_doublyPure_without_perp_eigenvector` |
| (a, +-2 u) and every pair (r a + 2 s u, s a - 2 r u) with r^2 + s^2 = 1, the pair that the proof of Corollary 4.5 builds, are left regular in A_6 | `injective_mulLeft_level_six`, `injective_mulLeft_rotated_pair` |
| At every level: H_a lies in ker S_a, has dimension 4 for a != 0, and trace L_a^2 = -2^n abs(a)^2 | `mul_mul_eq_of_mem_unitPlane`, `finrank_unitPlane`, `trace_mulLeft_comp_mulLeft_of_re_eq_zero` |

Not formalized: the sampled elements at n = 6 and 7, the element of Question 9.2, and the partners under "Open".

## Prior result

A. Pixton, "Alternators in the Cayley-Dickson algebras", Forum Mathematicum 21 (2009), 853-869 ([reading notes](../../notes/papers/pixton-2009-alternators.md)), studies Alt(a) = {x : a (a x) = (a a) x}, which is ker S_a for a pure a. The
proof of his Lemma 4.3 shows that for every n >= 5 the least dimension of Alt(a) over nonzero doubly pure a is 4, taken on a Zariski-open dense set. H_a lies in Alt(a) and has dimension 4, so there ker S_a = H_a. Theorem 3.5
and Corollary 3.6 of math/0512517 therefore fail at every n >= 5 for almost every doubly pure a. Pixton cites another paper of Moreno and does not remark on the contradiction. The existence of such elements is his result;
the elements at n = 5, 6 and 7 here are explicit instances.

## Reconciliation with other statements

- **An element of this kind is in print.** Question 9.2 of Biss, Christensen, Dugger and Isaksen (0905.2987) reports from a computer calculation that ((0, t), (t + i t, 1 + i + j)) of A_5 has the eigenvalue 1 with multiplicity 4. In coordinates
  it is e_12 + e_20 + e_21 + e_24 + e_25 + e_26, and the script confirms the multiplicity; this element is no zero divisor, while the witness above is one. The multiplicity contradicts Theorem 3.5, which the paper does not
  remark. This record states the contradiction and adds the integer certificate and the step where the proof fails. No printed correction was found; the search covered arXiv, OpenAlex and the web, and it is no proof of absence. The same paper cites a version by G. Moreno and C. González-Flores under this title, which was not available and is unread, so it may state the theorem otherwise.
- Biss, Christensen, Dugger and Isaksen (0905.2987, Proposition 3.13) state that 1 is an eigenvalue of every nonzero a. That is true: H_a itself lies in the eigenspace. Moreno's Spec(a) leaves H_a out.
- The [associator record](../a5-associator-observables/README.md) proves rank S_a <= 28 at n = 5 and finds rank 28 at sampled points of six strata, which already excludes Theorem 3.5.
- Corollaries 2.4 and 2.5 of the same paper, which other records use, do not depend on Theorem 3.5. Theorem 4.4 assumes that lambda is in Spec(a) and stands.

## Open

- **Corollary 4.5 itself**: for every pure unit a in A_n some unit b orthogonal to a makes (a, b) a zero divisor. For doubly pure a it follows from Proposition 4.3; for the others it has no proof now.
  **Conjecture**: b = a v works for every alternative pure unit v orthogonal to a. The script tests v = e_k in integers: 49 pairs (a, a e_k) at n = 3 to 6, among them the pair a = 3 (e_1 + e_2 + e_12 + e_25) + 8 e_16 with every
  admissible e_k, all have nullity at least 4 in A_(n+1). A reader's random search over a in integers and v = e_k found no exception in 2,252 pairs at n = 4 and 5,514 at n = 5. This proves nothing for other a or v. The control is b = 5 a_0 e_16 with a_0 = e_1 + e_2 + e_12 + e_25: it is orthogonal to a and has the same norm, and (a, b) is invertible.
- **What the conjecture reduces to.** Let v be an alternative pure unit orthogonal to a, W the orthogonal complement of 1 and v, and T x = a x - (x v)(a v). For x in W, (a, a v)(x, -x v) = 0 holds exactly when T x = 0 and T(x v) = 0.
  Proof: the first half of the product is T x. The second is minus U x, with U x = (x v) a + (a v) x. Since (x v) v = -x, T(x v) = a (x v) + x (a v), and U x + T(x v) = -2 <a, x v> - 2 <x, a v> = 0, because R_v is skew.
  So the conjecture follows if x -> a x - i x (a v) has a kernel on the +i eigenspace of R_v in W, whose complex dimension is 2^(n-1) - 1. For v the newest unit T vanishes on the complement of H_a, which is Proposition 4.3. For
  v = e_1 and one random a at each of n = 4, 5 and 6 the rank is 2^(n-1) - 3 at n = 4 and 2^(n-1) - 2 at n = 5 and 6, in floating point. The parity of the dimension does not explain this: the fixed pairings that make the map
  skew reach rank 13 of 14 at n = 5.
- What does not prove it. For z = a + i a v the law (a v) v = -a gives z (v + i) = 0. This decides nothing, since z . z = 0 makes L_z singular at every Stiefel element, and z and v + i are the two kernel vectors that always exist; a zero divisor
  needs two more. Vectors b orthogonal to H_a gave no zero divisor at sampled points of the witness.

## Replay

`"$PYTHON" -B -W error docs/evidence/cd-unit-eigenspace/unit_eigenspace.py --check` and `--self-test` take about a second each.
