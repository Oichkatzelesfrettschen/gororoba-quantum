# Kernels of null operands: idempotents and square-zero elements

A_n is the Cayley-Dickson algebra of dimension D = 2^n with the product of
[`cd_core.py`](../../../gororoba_quantum/cd_core.py), (a, b)(c, d) = (ac - d* b, da + b c*). Write h = 2^(n-1),
e_h = (0, 1) for the newest unit, x* for the conjugate and N(x) for the sum of the squared coordinates. A null operand is
a nonzero x with N(x) = 0 over a field K that holds a square root of -1. By row A5-661 of the
[findings ledger](../a5-exceptional-fibers/ledger.tsv) the null lines with Re(x) != 0 are the lines of the idempotents
other than 0 and 1, and those with Re(x) = 0 are the lines of square-zero elements. The
[count record](../a5-nilpotent-idempotent-counts/README.md) counts both and leaves their left kernels open; this record
reads those kernels. Predictions were committed before the seeds were drawn ([predictions.md](predictions.md)); all five
hold.

## Statements

1. **Two forced kernel vectors.** x (x* e_h) = N(x) e_h for every x and every n >= 1. With x = (a, b), x* e_h = (b, a*),
   and (a, b)(b, a*) = (ab - ab, a* a + b b*) = (0, N(x)). So x* and x* e_h lie in the kernel of L_x at every null x.
   They are dependent only when x* e_h = t x* with t^2 = -1, on two linear spaces of dimension D/2. The script checks the
   polarized identity at every basis pair of levels 1 to 8, and one flipped sign breaks it.
2. **Idempotents and square-zero elements share their nullities.** Write x = c + y with c in span(1, e_h) and y
   orthogonal to it, and J = L_(e_h), so J^2 = -I, L_c is a polynomial in J, and L_y anticommutes with J. For u = s + t e_h
   with s^2 + t^2 = 1, L_u (L_c + L_y) L_u = L_(u^2 c) + L_y. When N(y) != 0, every c with c c* = -N(y) is reached from any
   other, so the nullity of c + y depends on y alone. The choice c = t e_h is a square-zero element, the choice with
   Re(c) != 0 a multiple of an idempotent.
3. **Half the alternator.** Let w be real, nonzero and pure, with N(w) = r^2. L_w is real and skew with
   L_w^2 = -L_w^T L_w, so on the eigenspace of L_w^T L_w for the eigenvalue r^2 its eigenvalues are r i and -r i, exchanged
   by complex conjugation. The complex kernel of r i + L_w has therefore half the dimension of that eigenspace, which is
   the alternator Alt(w) = {b : w(wb) = (ww)b}. The operand is a multiple of the idempotent (1 + w/(r i))/2. The six
   elements of the record give nullities 2, 4, 6, 8, 12 and 16 from alternators of dimension 4, 8, 12, 16, 24 and 32.
4. **Generic value.** Over an algebraically closed field of characteristic 0 the left nullity of a generic null operand is
   4 at n = 3 and n = 4 and 2 at every n >= 5. *Proof.* The null cone is irreducible and nullity is upper
   semicontinuous, so the generic value is the least one, and by statement 1 it is at least 2. For n >= 5 some real w has
   dim Alt(w) = 4 (Pixton, Lemma 4.3; [note](../../notes/papers/pixton-2009-alternators.md)), and statement 3 gives a null
   operand of nullity 2. At n = 3 the nullity is 4 everywhere (row A5-766). At n = 4 the least alternator dimension is 8
   (Biss, Christensen, Dugger and Isaksen, Corollary 7.3; [note](../../notes/0905.2987.md)), so the value 4 occurs, and
   the real elements (1 + w/(r i))/2, dense among the idempotents, all have at least that nullity. Statement 2 carries each
   value to the square-zero elements. The sampled nullities modulo 32009 and 65521 equal these values on every draw at
   n = 3 to 7.
5. **The norm divides det L_x exactly twice from level five on.** Koebisu's Theorem 9.1 (arXiv 2608.08232) gives
   det L_x = N(x)^2 E(x)^2 at every n >= 2, and his Proposition 8.3 shows that N does not divide E at n = 5. The same holds at
   every n >= 5: on the line s + w, w real with dim Alt(w) = 4, det(s + L_w) has at s = r i a zero of order
   dim Alt(w) / 2 = 2, since L_w is diagonalizable, and N(s + w) = s^2 + r^2 has a simple zero there.
6. **The kernel sheaf.** Let Q be the quadric N = 0 in P^(D-1) over C, n >= 5, and L : O_Q(-1)^D -> O_Q^D left
   multiplication. Its kernel is O_Q(-2)^2, spanned by the sections x* and x* e_h, although the rank of L jumps on Q.
   *Proof.* By statement 1 the map s : O_Q(-2)^2 -> O_Q(-1)^D is injective on fibers outside a closed set of codimension
   D/2 - 1 >= 15, so outside it the cokernel of s is locally free. The image of s lies in ker L with equal generic rank by
   statement 4, so ker L / im s is a torsion subsheaf of that cokernel and vanishes there. Both sheaves are reflexive on
   the smooth variety Q, so they agree. Hence in K_0(Q) the class of coker L is D [O] - D [O(-1)] + 2 [O(-2)], of rank 2.
   At n = 3 the identity L_(x*) L_x = N(x) makes (L_(x*), L_x) a matrix factorization of N, and coker L is a bundle of rank 4,
   the setting of Buchweitz, Eisenbud and Herzog, *Cohen-Macaulay modules on quadrics* (1987). From n = 4 on
   L_(x*) L_x = N(x) fails, and from n = 5 on the two sections above are what remains of the four.

## Values that occur

For a real pure w statement 3 turns Pixton's Theorem 6.3 into a list: for n >= 7 the nullities of the operands r i + w are
exactly 2, 4, ..., 2^(n-1) - 8, 2^(n-1) - 4 and 2^(n-1). His Theorem 4.6 realizes each of them from n = 5 on. At n = 5 and n = 6
one value is open, nullity 10 (alternator dimension 20) and nullity 26 (dimension 52); Pixton expects both to be
excluded. An exploratory float search at n = 5, outside this record, minimized the sum of squares of the twenty eigenvalues
of L_w^T L_w - 1 nearest 0 over unit w from 160 starts: 122 runs reached 0, each at dimension 24 or 32, and none at 20.

## Novelty bound

Alternator dimensions are Pixton's, the factor N^2 and the case n = 5 of statement 5 Koebisu's, and the generic nullity at
n = 5 follows from the latter. The identity of statement 1, its use as the generic kernel at every n >= 5, statement 2, the case
n > 5 of statement 5 and statement 6 were not found in the notes and papers held here, by keyword search on 2026-12-24. They
are short consequences and may be folklore.

## Reproduce

    GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/cd_null_operand_kernels.py \
        --check docs/evidence/cd-null-operand-kernels/result.json

The run takes about 3 s. The nullities modulo a prime bound the generic value over C from above at that level and prove no
lower bound; statement 1 supplies it.
