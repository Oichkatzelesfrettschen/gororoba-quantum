# The degree-20 component of the W8 fiber cone, and point counts of the fiber components

## Identification over Q(i)

The quadric ideal K of the W8 fiber cone has two minimal primes, of degrees 20 and 30 (ledger row A5-421). Row A5-456
proves that the degree-20 one is the ideal of a hyperplane section of the closure of {(a a^T, a ^ c)}. The component
shares dimension, degree and span with a hyperplane section of the Segre variety P^3 x P^3, whose rank-4 section, the
incidence variety of points and planes of P^3, is the adjoint variety of SL_4.
[degree20_identification.py](degree20_identification.py) reaches the section of A5-456 by linear algebra on the quadrics
and compares it with those sections (A5-806):

- Let Z be the flat limit of the Segre cone {a (x) b} as b tends to a: the pairs of a symmetric matrix a a^T and a
  2-form a ^ c, with the decomposable 2-forms at a = 0. The component is the section of Z by w = 0 for a nondegenerate
  2-form w, at the N+ and at the N- basepoint. An explicit linear map carries the quadrics of K to those of the section,
  36 modulo w.
- The section is singular at every point with a = 0, and those points form a quadric threefold; whether it is
  singular elsewhere is not needed. A hyperplane section of P^3 x P^3 of rank 2, 3 or 4 has a singular locus of
  dimension 2, 0 or none, and the section of rank 1 is reducible. So the component is projectively equivalent to no
  hyperplane section of P^3 x P^3 over any extension of Q(i), and it is not the adjoint variety of SL_4.

The docstring of the script holds the proof and marks the steps that the script checks in exact linear algebra over
Q(i). The dimensions and linear spans of the two minimal primes come from the retained record
[quadric-ideals-macaulay2-w8-qi](../working/runs/quadric-ideals-macaulay2-w8-qi/README.md).

## Point counts

[component_point_counts.py](component_point_counts.py) reduces the retained Q(i) ideals of Iso, E8-bar and W8 (both basepoints) modulo 5
and modulo 13 at both square roots of -1, takes the minimal primes with Singular, and counts their points exactly
(A5-807).

| Projective set | Points over F_q | q = 5 | q = 13 |
|---|---|---|---|
| Iso, degree 23 | q^4 + 3q^3 + 2q^2 + q + 1 | 1056 | 35504 |
| E8-bar, degree 11 | q^4 + 3q^3 + 3q^2 + q + 1 | 1081 | 35673 |
| E8-bar, degree 4 | (q + 1)(q^2 + q + 1) | 186 | 2562 |
| intersection of the E8-bar components | q^2 + q + 1 | 31 | 183 |
| W8, degree 20 | (q^2 + 1)^2 (q + 1) | 4056 | 404600 |
| W8, degree 30 | q^5 + 3q^4 + 3q^3 + 2q^2 + q + 1 | 5431 | 463919 |
| intersection of the W8 components | q^4 + 2q^3 + 2q^2 + q + 1 | 931 | 33307 |

The first five F_5 counts replay unretained runs of November 2026. [predictions.md](predictions.md) fixed the first
five F_13 counts before the first run over F_13, and all five hold. The last two formulas carry no committed
prediction: their coefficients are the base-5 digits of the F_5 counts, and the F_13 counts agree. Two retained values
of q support each formula; the F_9 counts that the predictions name for the first four are unretained and support
nothing here; the identification above derives the degree-20 one, since Z cut by w has q^2 points over each of the
(q^2 + 1)(q + 1) points [a] and (q^2 + 1)(q + 1) points at a = 0.

Hyperplane sections of P^3 x P^3 over F_5 have 8711, 5586, 4961 and 4836 points at rank 1 to 4, and the same counter
returns those four numbers.

[identification.json](identification.json) and [point-counts.json](point-counts.json) are the records. Each script
takes `--check` and `--self-test`.
