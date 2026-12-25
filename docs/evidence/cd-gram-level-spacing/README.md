# The level-spacing ratio of A = L_x^T L_x: the spectrum folds into two halves joined by one row

`result.json` is the output of [`scripts/cd_gram_level_spacing.py`](../../../scripts/cd_gram_level_spacing.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs the controls of its detectors.
[predictions.md](predictions.md) states X1 to X3, C1 and S1 to S8 and entered git in commit 2c4b7f7b8, before the ANU draw of
the seed (stamp 2026-12-25T193050Z) and before the producer. All twelve hold.

## Why the record exists

[The moment-levels record](../cd-gram-moment-levels/README.md) measured the adjacent-gap ratio of A on supports of 2n units:
it rises to about 0.584 and stays there, between the orthogonal value 0.5307 and the unitary value 0.5996 and far below the
symplectic value 0.6744 (Atas, Bogomolny, Giraud and Roux, Phys. Rev. Lett. 110, 084101 (2013), Table I). This record
derives the symmetry class, which predicts the symplectic value, and finds what holds the ratio below it.

**Evidence class.** Proved for every n: the theorem below. Exact computation: X1 to X3 on every basis unit at n = 4 to 8,
and C1. Numerical, with standard errors: every ratio. The step from the theorem to the value 0.584 is a random model,
not a proof: it reads within 0.006 of the unit family, partly through a cancellation, and 0.008 to 0.011 above the
half-unit-free split family ("Where the model falls short").

## Objects

x is a real operand of level n. t = 2^(n-1), h = 2^(n-2), J = L_t. The product is (a, b)(c, d) = (ac - conj(d) b, da + b conj(c)). x' is x without its
coefficients at 0 and t, and x' = (a, b) with a, b of level n - 1. L and R are left and right multiplication of level n - 1,
extended linearly to complex coefficients. The half units are h and t + h.

## The symmetry class

J anticommutes with L_p for every p other than 0 and t (statement 4 of the moment-levels record; X1). With J as the
imaginary unit and the vectors (v, 0) as the real form, L_x' (v, 0) = (av, b conj(v)) = (av, 0) - J (vb, 0). So
L_x' v = M conj(v) with M = L_a - i R_b, a complex antisymmetric matrix of size t; X1 checks the anticommutation, this
antilinear form and the antisymmetry of M. The cross terms of x_0 and x_t with x'
cancel, so A = (x_0^2 + x_t^2) I + L_x'^T L_x'.

- **An antiunitary symmetry squaring to -1 exists.** L_x' is antilinear and L_x'^2 = -L_x'^T L_x'. On the eigenspace of a
  level mu > 0 of L_x'^T L_x' the map L_x' / sqrt(mu) commutes with A, is antiunitary and squares to -1. It depends on x.
- **The class is that of complex antisymmetric matrices**, class DIII of Altland and Zirnbauer (Phys. Rev. B 55, 1142
  (1997)), whose levels repel with exponent 4. A Gaussian M of size t - 1 reads 0.6655, 0.6713 and 0.6727 here (S1).
- The vectors e_0 and x lie in the eigenspace of the level |x|^2. The rest is B_n(x), the compression of M to the complement
  of e_0, of odd size t - 1, with 2^(n-2) - 1 pairs of singular values, counted with multiplicity.

## Theorem: the fold

Let x have no half unit, and split a = (a1, a2), b = (b1, b2). Put y+ = (a1 - b2, a2 + b1) and y- = (a1 + b2, b1 - a2),
operands of level n - 1 whose lower and upper halves are the two entries. Then, in an orthonormal basis,

```text
          B_(n-1)(y+)      0         w+
B_n(x) =      0       B_(n-1)(y-)    w-
            -w+^T         -w-^T       0
```

two matrices of the same kind one level down and one border row, that of e_h.

The splitting behind the fold is that of Biss, Christensen, Dugger and Isaksen, "Large annihilators in Cayley-Dickson
algebras II" (arXiv math/0702075, Definition 3.1, Lemma 3.2, Proposition 4.1 and Theorem 4.5;
[note](../../notes/math-0702075.md)). Off the quaternion subalgebra H_n = span(e_0, e_h, e_t, e_(t+h)), an element is
{u, v} = (u + v, i(-u + v)) / sqrt 2, and left multiplication acts on the two coordinates separately up to terms in H_n.
The agy reviewer of this record checked at n = 4, 5 and 6 that sqrt 2 v = y+ and that sqrt 2 u equals y- up to the
automorphism (z1, z2) -> (z1, -z2) of level n - 1, and that f_+(u) and f_-(u) are sqrt 2 times the paper's {0, e_u} and {e_u, 0}.
The record adds the complex antisymmetric form of that splitting, its single border row, and its use for level spacing.

*Proof.*

1. *B_n(x) is the compression of L_c, c = a + i b.* Let C be the conjugation of level n - 1. For imaginary b,
   R_b v = vb = conj(conj(b) conj(v)) = -C L_b C v, and C = -1 on the complement of e_0. So the compression of R_b is that of
   -L_b, and M = L_a - i R_b compresses to L_a + i L_b.
2. *The blocks between the sectors vanish.* K = L_h of level n - 1 is the J of that level, so it anticommutes with L_c: a and
   b have no coefficient at 0 or h. For 1 <= u < h and s = +1 or -1 the vectors f_s(u) = e_u - i s K e_u satisfy
   K f_s(u) = i s f_s(u), are orthogonal with squared norm 2, and span the complement of e_0 and e_h. The entry of the
   antisymmetric form between f_s(w) and f_r(u) is f_s(w)^H L_c conj(f_r(u)), and conj(f_r(u)) = f_(-r)(u). L_c exchanges the
   two eigenspaces of K, so the entry is zero unless r = s.
3. *The diagonal blocks are the folds.* For r = s the entry is ((1 - i s K) e_w)^H (1 - i s K) L_c e_u
   = 2 e_w^T (1 - i s K) L_c e_u, since i K is Hermitian and (1 - i s K)^2 = 2 (1 - i s K). With c = (c1, c2),
   L_c (e_u, 0) = (c1 e_u, -c2 e_u) and K (y1, y2) = (-conj(y2), conj(y1)), so the first half of (1 - i s K) L_c e_u is
   c1 e_u - i s e_u c2. Here conj is the Cayley-Dickson conjugation C of step 1, extended complex-linearly, so i is fixed,
   and C(c2 e_u) = C(e_u) C(c2) = e_u c2: e_u is imaginary for u >= 1, and c2 is imaginary because its coefficient at e_0 is
   x_h + i x_(t+h), which vanishes for an operand without half units. On the complement of e_0 the compression of R_(c2) is that of -L_(c2) by step 1, which leaves
   L_(c1 + i s c2). Its operand is (a1 - b2) + i (a2 + b1) for s = +1 and (a1 + b2) + i (b1 - a2) for s = -1; step 1 one level
   down makes the two blocks B_(n-1)(y+) and B_(n-1)(y-). The factor 2 is the squared norm.
4. *The border.* One basis vector is left, e_h. Its row has the entries e_h^T L_c conj(f), and L_c e_h = L_c K e_0 = -K c, so
   it carries the coefficients of the operand itself. QED

In the complex operand c = a + i b the fold is c1 + i c2 and c1 - i c2, one radix-2 butterfly.

**A half unit leaves the diagonal blocks zero** (X3): K commutes with itself, so step 2 reverses for the coefficient of c
at h. X3 checks only that the diagonal blocks vanish. By step 2 the half-unit coefficients x_h and x_(t+h) add
(x_h + i x_(t+h)) K between the sectors, invertible when either is nonzero, so a coupling of full rank beside the one border
row; the agy reviewer checked B_n(e_h) = K and B_n(e_(t+h)) = i K on the complement of e_0 at n = 4, 5 and 6, and the record
does not.

X1 to X3 check these identities in integers. Each is linear in x, so the 486 units of n = 4 to 8 cover every operand there.

## What it does to the ratio

Mean ratio and, in brackets, its standard error in units of 1e-4:

| family | n = 8 | n = 9 | n = 10 |
|---|---|---|---|
| unit: 2n drawn units | 0.5865 (18) | 0.5872 (16) | 0.5847 (17) |
| unit with the level of squared norm 2n included | 0.5796 (18) | 0.5837 (16) | 0.5834 (17) |
| split: 2n units, no half unit | 0.5755 (15) | 0.5776 (14) | 0.5822 (17) |
| sector: the two folded blocks of split | 0.5892 (19) | 0.5890 (18) | 0.5893 (18) |
| union: their levels merged, border row removed | 0.4139 (20) | 0.4219 (17) | 0.4286 (20) |
| gauss: all 2^n coefficients normal | 0.6296 (15) | 0.6307 (15) | 0.6333 (19) |
| gauss-1: the same, two half-unit coefficients zero | 0.5851 (13) | 0.5911 (12) | 0.5929 (12) |
| gauss-all: half units and preimages zero through depth n - 5 | 0.5785 (14) | 0.5813 (12) | 0.5834 (12) |
| unit-on: half units and preimages added, depth 1 to 4 | 0.6597 (14) | 0.6669 (12) | 0.6683 (12) |
| DIII: Gaussian antisymmetric | 0.6655 (13) | 0.6713 (11) | 0.6727 (11) |
| nested, depth n - 5 | 0.5837 (14) | 0.5889 (13) | 0.5903 (13) |
| three-row: the wrong border | 0.6484 (13) | 0.6539 (11) | 0.6522 (11) |

1. **No Wigner-Dyson class fits (S2, S3).** The unit mean lies at least 0.078 below the DIII control and more than 7 standard
   errors from each of the three published values at every n.
2. **The sectors do not move it (C1, S7).** The commutant of the letters is the span of I and J on 338 of the 340 supports
   counted (dimension 4 on two at n = 9), so the letters give no sector beyond the complex structure, and the ratio of that
   sector is the pooled ratio. The folded blocks read 0.589 at each n, more than 5 standard errors from each class.
3. **The missing coupling is the cause (S4, S5).** Setting 2 of 2^n Gaussian coefficients to zero lowers the ratio by 0.044,
   0.040 and 0.040, more than 23 standard errors each. Adding coefficients on the half units and their preimages raises the
   unit family to 0.660, 0.667 and 0.668, within 0.006 of the DIII control. Those coefficients carry an expected squared
   weight of 8n against 2n on the drawn units, so they dominate the operand; and the gauss family, with every half unit at
   unit variance, stays at 0.630 to 0.633, 0.036 to 0.041 below DIII, which the record does not explain.
4. **One border row gives the plateau (S6).** Merged without the border, the two blocks read 0.41 to 0.43. One border row makes
   the levels interlace the merged ones (S8) and restores part of the repulsion. A random matrix built the same way, DIII
   blocks joined by one Gaussian border row at each of n - 5 splits, reads within 0.006 of the unit family and 0.008 to 0.011
   above the split family; two blocks joined by three border rows read 0.648 to 0.654. At fixed depth the mean of the model rises with n, as the operand's does at
   small n.

## Where the model falls short

- Dense operands without half units read 0.005, 0.008 and 0.007 below the nested matrix at n = 8, 9 and 10, up to 4.4
  combined standard errors. The border row carries the operand that also builds the blocks, and the model takes it
  independent of them; that this causes the gap is a hypothesis.
- The depth is a choice. The nested mean falls with depth, from 0.5964 at depth 1 to 0.5834 at depth 6 for n = 10; depth
  n - 5 was fixed before the draw and after the exploratory runs that the predictions list.
- 2n drawn units contain a half unit with probability near 4n / 2^n (0.12, 0.07 and 0.04 at n = 8, 9 and 10); the split
  family excludes them and reads 0.003 to 0.011 lower. Split by that event, the stored unit samples read 0.6457 on 74, 0.6424
  on 32 and 0.6563 on 6 draws with a half unit, and 0.5782, 0.5824 and 0.5825 on the 526, 368 and 194 without, at n = 8, 9
  and 10. The model's match with the unit family is therefore partly a cancellation: the draws with a half unit raise the
  unit mean, and the model reads 0.0082, 0.0113 and 0.0081 above the split family, 3.9 to 5.9 combined standard errors.
- For a sparse operand the two folds y+ and y- share one support up to signs, so the two blocks are not independent, as
  the model takes them; for a Gaussian operand the butterfly makes them independent.
- Reported by the agy reviewer at n = 8 on 100 samples, not reproduced here: replacing the DIII leaves of the nested model
  by Cayley-Dickson blocks B_5(y) of Gaussian operands lowers it by 0.018, more than 3.8 standard errors, while replacing
  the border row of gauss-all by an independent one moves it by 0.002. If that holds, the leaf blocks, more than the border
  correlation, carry the gap of the first item.
- unit-on overwrites, rather than adds to, the coefficient of a drawn unit that is also a half unit or a preimage (about 2
  of 16 units at n = 8); predictions.md describes an addition. The effect on S5 is small and is not measured.

## What the record does not decide

- The limit of the ratio as n grows, and a closed form for the nested matrix.
- Whether the spectral reading of the splitting, its border row and the nested model, is known. A keyword search of
  OpenAlex on 2026-12-25 returned no source, and that search is too narrow to support a claim of novelty; the splitting
  itself is in the paper cited at the theorem.

## Reproduce

```sh
"$PYTHON" -B -W error scripts/cd_gram_level_spacing.py --check docs/evidence/cd-gram-level-spacing/result.json
"$PYTHON" -B -W error scripts/cd_gram_level_spacing.py --self-test
```

`--out` took 293 s and `--check` 316 s with six workers on a shared 12-thread host; the self-test takes about 2 s. Every
generator is a spawned child of value 0 of the draw, 48887.
