# Nullity strata of null operands of the complexified sedenions

Let x = (a, b) be a null operand of A_4 over a field K of characteristic other than 2: x != 0 and N(x) = N(a) + N(b) = 0,
a and b octonions. Write a = a_0 + a' and b = b_0 + b' with a', b' imaginary, c = a_0 + b_0 e_8, and u x v for the imaginary part
of u v. The [kernel record](../cd-null-operand-kernels/README.md) (statement 7) shows that x*, x* e_8, x* a and x* b lie in the kernel of L_x and
span it at a generic x. This record finds the nullity of L_x and the rank of these four generators at every x.

## Theorem

| Case | Nullity of L_x | Rank of the generators |
|---|---|---|
| a', b', a' x b' independent | 4 | 4 |
| a', b' independent, a' x b' in their plane, not the next case | 6 | 3 |
| c = 0, a' and b' span an isotropic plane with a' x b' = 0 | 8 | 2 |
| a', b' on one line and not both 0, not the last case | 8 | 2 |
| a' = b' = 0 | 8 | 1 |
| c = 0, a' null and not 0, b' = i a' or b' = -i a' | 10 | 1 |

So the nullity takes the values 4, 6, 8 and 10 alone, and the four generators are dependent exactly where it exceeds 4. Both conditions
are a' ^ b' ^ (a' x b') = 0. Nullity 10 occurs exactly at the operands a (1 + i e_8) and a (1 - i e_8), a null and imaginary.

## Proof

**Operands with N(a) != 0.** Then N(b) = -N(a) != 0. The product (a, b)(p, q) = (ap - q* b, qa + b p*) vanishes when p = a* (q* b) / N(a)
and, after conjugation of the second component, (a* w) b* = a* (w b*) for w = q* b. So q -> q* b maps the kernel onto
{w : [a, w, b] = 0}, since a* and b* differ from -a and -b by scalars. The real part of w drops out. On imaginary u and v set
w(u, v) = <[a', u, b'], v>, an alternating form with a' and b' in its radical. The kernel has dimension 8 - rank w. When a' and b' are
dependent w = 0; otherwise w lives on the quotient of the 7-dimensional space by their plane, and an alternating form in 5
dimensions has rank at most 4. Two facts, both checked exactly, give the rank:

- a' ^ b' -> w is injective on the bivectors, of rank 21, so w = 0 only when a' and b' are dependent;
- (w ^ w)/2, whose components are the Pfaffians of w on four coordinates, is -4 times the contraction of the volume form with a' ^ b' ^ (a' x b'), as a polynomial identity in a' and b', so rank w = 4 exactly when a', b' and a' x b' are
  independent.

The map q -> q* b takes the generators x*, x* e_8, x* a, x* b to -N(b), a b, -N(b) a and -N(b) b. Their rank is the dimension of the span of
1, a', b' and a' x b': 4 or 3 when a' and b' are independent, 2 when they are dependent and not both 0, and 1 when both vanish.

**Real parts turn.** Let u = s + t e_8 with s^2 + t^2 = 1. By statement 2 of the kernel record L_u L_x L_u = L_z with z = u^2 c + y, y = (a', b'). The
elements u^2 run through all of SO(2) over C, which acts transitively on {c : c c* = k} for each k != 0 and scales each of the two null
lines by every nonzero factor. If N(a) = 0 and c != 0, some u moves a_0 to a value with N(a) != 0, and a', b' stay. The nullity is unchanged. So is the rank
of the generators: they are x* T with T the span of 1, e_8, a', b'. Conjugation gives z* v = u^(-1) (x* (u^(-1) v)), and x* (e_8 T) lies in
x* T by the identities x* (a e_8) - x* b = (N(a) + N(b)) e_8 and x* (b e_8) + x* a = N(a) + N(b), whose right sides vanish at a null x.

**Pure operands with N(a) = N(b) = 0.** Here a = a' and b = b'. For (p, q) in the kernel put v = q*. The two components read
a p = v b and a v = -p b, so z = p + i v solves a z = -i z b and z = p - i v solves a z = i z b. The kernel is the direct sum of the kernels of
L_a + s R_b, s = i and s = -i. Put f = a + s b and g = a - s b. Then <f, g> = N(a) + N(b) = 0, and for z = z_0 + z' the equation a z + s z b = 0 is

    <f, z'> = 0,    z_0 f + g x z' = 0.

Four facts on imaginary octonions are used. The operator g x is skew. For g null and not 0 the kernel K of g x is
the set of imaginary elements of the left kernel g O of g, of dimension 4 - 1 = 3. The form vanishes on g O, so K lies in the image K^perp. From g (g z') = 0 follows
g x (g x z') = <g, z'> g. And if f, g are null, orthogonal and independent, then f x g in their plane forces f x g = 0, since
f (f g) = 0 and (f g) g = 0.

- <a, b> != 0. Then N(g) = -N(f) != 0, so g x has the kernel spanned by g and the image g^perp, which holds f. The
  solutions are the multiples of g and one solution with z_0 = 1, so each s gives 2 and the nullity is 4. The generators are,
  up to sign, (a, b), (b, -a), (0, b a) and (a b, 0). They are independent, because a b and b a have the real part -<a, b> != 0 and a, b are
  imaginary and independent. The product a x b lies outside
  the plane: it is orthogonal to a and b, so inside this nondegenerate plane it would be 0, a b would be the nonzero scalar -<a, b>,
  and N(a b) = N(a) N(b) = 0 excludes that.
- a and b independent, orthogonal, a x b != 0. Then f x g = -2 s a x b != 0. A solution with z_0 != 0 gives g x f = -(1/z_0) g x (g x z'), a multiple of g.
  So f x g would lie in the plane of f and g and vanish by the last fact, which it does not; hence z_0 = 0 and z' lies in K and f^perp. If f were orthogonal to K it would be g x z' for some z', with the same
  contradiction. So each s gives 2, and the nullity is 4. The generators are independent since a, b and a b are.
- a and b independent, orthogonal, a x b = 0. Then f lies in K, so f = g x z' is solvable, a solution has <f, z'> = <g x z', z'> = 0, and f is
  orthogonal to K. Each s gives 1 + 3 = 4 and the nullity is 8. The generators (a, b), (b, -a), 0, 0 have rank 2.
- b = t a, or a = 0. Then f and g are multiples of one null vector. If both are nonzero the count of the previous case holds, 4. If f = 0, z_0 is
  free and z' lies in K, 4. If g = 0, z_0 = 0 and z' lies in f^perp, 6. One of f and g vanishes only for t = i or t = -i, and then one s
  gives 4 and the other 6. So the nullity is 8, or 10 when b = i a or b = -i a, where (a, b) and (b, -a) are dependent and the rank is 1.

Every null x falls under one of the three parts, and each case of the table follows. QED.

## Which fields

The proof above is written over an algebraically closed field and divides by 2 alone.

- The first part uses that a' ^ b' -> w is injective, a map of determinant 2^28 up to sign on the 21 bivectors, and the identity with the
  constant -4, which has integer coefficients. An alternating form of rank 4 has a nonzero Pfaffian on four coordinates in every characteristic.
- The turn by u asks for infinitely many values of a_0, for square roots and for s^2 + t^2 = 1, all present in the algebraic closure.
- The third part splits by (p + i v)/2 and (p - i v)/2 and uses that a skew operator g x has (im)^perp = ker.

Ranks do not change under an extension of K, and neither do the conditions of the table. The last case asks for a' != 0 and b' = +-i a' over K, and
the case a' = b' = 0 for a null c != 0, so both are empty when K holds no square root of -1. The table therefore holds over every field of characteristic other than 2. Over the field of
three elements the nullity and the rank of the generators are checked at all 7,176,640 null operands up to sign: 6,840,288 of nullity 4, 314,496 of nullity 6, and 8,736 and 13,120 of nullity 8 in
the third and the fourth case.

## Every level

Let A_n have dimension 2^n, n >= 2, over a field of characteristic other than 2, e_h the newest unit, y orthogonal to 1 and e_h, and c in the span of
1 and e_h with N(c) = -N(y).

**Theorem.** If c != 0, the nullity of L_(c + y) is half the dimension of ker(L_y^2 + N(y)); it depends on y alone. If N(y) = 0, the nullity of
L_y exceeds it by half the rank of the bilinear form <u, v> on ker L_y.

*Proof.* Pass to the algebraic closure, which changes no rank. Write E = L_(e_h), so E(p, q) = (-q*, p*) and E^2 = -1. For y = (a, b) with a and b imaginary,

    L_y E (p, q) = (-a q* - p b, p* a - b q),    E L_y (p, q) = (a q* + p b, -p* a + b q),

so E anticommutes with L_y. Let V+ and V- be the eigenspaces of E for i and -i. L_y exchanges them: let C be its part from V+ to V- and B its part from V- to V+.
With c = c_0 + c_1 e_h, L_c is l = c_0 + i c_1 on V+ and m = c_0 - i c_1 on V-, and l m = N(c). A vector (u, v) lies in ker L_(c + y) when
l u + B v = 0 and C u + m v = 0. One of l, m is not 0, say m: then v = -C u / m and B C u = l m u = -N(y) u, so the nullity is
dim ker(B C + N(y)) on V+. For l != 0 it is dim ker(C B + N(y)) on V- in the same way. E is skew, so V+ and V- are isotropic and dual to each other under the form.
L_y is skew, so
<B C u, v> = -<C u, B v> = <u, C B v> for u in V+ and v in V-: under this pairing C B is the transpose of B C, and both kernels have one dimension. L_y^2 is B C on V+ and C B on V-, so each is half of ker(L_y^2 + N(y)).

Let N(y) = 0 and k = dim ker L_y. L_y is skew, so (ker L_y)^perp = im L_y, and the form on ker L_y has the radical ker L_y n im L_y, of dimension rank L_y - rank L_y^2. Its
rank is k - rank L_y + rank L_y^2 = 2k - dim ker L_y^2, twice the excess. QED.

So the nullity at c = 0 is larger exactly where ker L_y is not isotropic. In A_4 this happens in the third case of the table, 8 against 6, and in the last, 10
against 8, and nowhere else. From n = 5 on it is common: many of the sampled null y have nullity 4 at c = 0 and 3 at c != 0.

[`scripts/cd_null_operand_levels.py`](../../../scripts/cd_null_operand_levels.py) compares the four numbers at 1,082, 1,300 and 390 elements y of A_4, A_5 and
A_6 modulo 17 and modulo 32009, at six values of c each ([levels.json](levels.json)). The elements have the coordinates 1, -1, i, -i on two to four units, or are dense.
The run also holds the determinant and the count over three elements.

## Half the multiplicity

At a real pure w the nullity of r i + L_w is half the dimension of the eigenspace of L_w^T L_w for N(w) = r^2 (statement 3 of the kernel record). The same
holds at every complex y orthogonal to 1 and e_h with N(y) = r^2 != 0: the eigenspace is the sum of the kernels of L_y - r i and L_y + r i, and
L_(e_h), which anticommutes with L_y, exchanges them. The algebraic multiplicity is no substitute: at y = e_1 + e_10 + i e_11, N(y) = 1, the eigenvalue 1 of
L_y^T L_y has algebraic multiplicity 16 and an eigenspace of dimension 12, and the nullity of L_(i + y) is 6. This refutes a conjecture of the
[review record](../../archive/reviews/cd-null-operand-kernels/record.md). There L_y is not diagonalizable at the eigenvalue i or -i.

## Sampled and exact checks

[`scripts/cd_null_operand_strata.py`](../../../scripts/cd_null_operand_strata.py) draws 90 operands from each of seven families modulo 17, 37 and
32009, with registered seeds, and compares both ranks with the table; all 1,890 agree, and every case is drawn at every prime. Without the
clauses on c = 0 the table fails at every prime. The splitting of the kernel holds at every pure draw. One operand over Z[i] shows each case over Q(i).
Predictions stand in [predictions.md](predictions.md); all five hold. The samples illustrate the theorem at three primes.

## Novelty bound

Moreno (1998) and Biss, Dugger and Isaksen (2008) treat real zero divisors, where the nullity in A_4 is 0 or 4. The table, the identity for (w ^ w)/2 in this
role and the value 10 were not found in the notes and papers held here, by keyword search on 2026-12-25. The proof is elementary, and
the result may be folklore.

## Lean

For c with nonzero real part the count is proved in Lean over every field with 2 != 0, in the form 2 dim ker L_(c + y) = dim ker (L_y^2 - N(c)):
`Tower.two_mul_finrank_ker_mulLeft_add` in gororoba-math `lean/GororobaMath/CayleyDickson/NullOperandCount.lean`, sha256
`870dbc35aa1c89441c08fb094c8530858287d3dc5478e0b01e630e5be8270e7d`, from the factorization (c + y)((c' - y) x) = N(c) x - y(y x), `Tower.add_mul_sub_mul_eq` in
`lean/GororobaMath/CayleyDickson/NullOperandFactor.lean`, sha256 `71bbb61294e1c880ddbe4069e12017281faa93e0b3918dde5d9ea50437b0de56`, both at gororoba-math commit d71af8757.
The case c = beta e_h, over every field with a square root of -1, is `Tower.two_mul_finrank_ker_mulLeft_smul_unit_add` in
`lean/GororobaMath/CayleyDickson/NullOperandPure.lean`, sha256 `5503abc41df67046e51a380c8e5d1eddcea62d664fe9b261b139d83c4b6c50df`, gororoba-math commit 50d2e9acc. The jump at c = 0
and the case c = beta e_h over a field without a square root of -1 are proved by hand only.

## Reproduce

    GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/cd_null_operand_strata.py \
        --check docs/evidence/cd-null-operand-strata/result.json

    GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/cd_null_operand_levels.py \
        --check docs/evidence/cd-null-operand-strata/levels.json

The first run takes about 5 s on six threads and the second about 70 s.
