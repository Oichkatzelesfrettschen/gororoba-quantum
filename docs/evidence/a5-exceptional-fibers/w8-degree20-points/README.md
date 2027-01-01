# F_5 points of the degree-20 component of the W8 fiber cone

The quadric ideal of the W8 fiber cone has two minimal primes, of degrees 20 and 30 (ledger row A5-421). The degree-20
component has the dimension, degree, span and Hilbert function of a hyperplane section of the Segre variety
P^3 x P^3, and the rank-4 section is the adjoint variety of SL_4. A point count separates varieties that share those
numbers. [count_points.py](count_points.py) reduces both retained Q(i) ideals (the N+ and the N- basepoint) modulo 5 at
both square roots of -1, takes the degree-20 prime with Singular, and counts its points exactly (A5-806).

| Variety over F_5 | Points |
|---|---|
| degree-20 component, four cases, each in two variable orders | 4056 |
| Segre section by a matrix of rank 1, 2, 3, 4 | 8711, 5586, 4961, 4836 |
| section w = 0 of the degenerate Segre cone Z | 4056 |

- The component modulo 5 is no hyperplane section of P^3 x P^3: the rank of the matrix is the only invariant of such a
  section, and none of the four counts agrees.
- Z is the flat limit of the Segre cone {a (x) b} as b tends to a: pairs of a symmetric matrix t a a^T and a 2-form
  a ^ c, with the decomposable 2-forms at a = 0. Its section by a nondegenerate 2-form w has (q^2 + 1)^2 (q + 1)
  points: q^2 for each of the (q^2 + 1)(q + 1) points [a], and the same number (q^2 + 1)(q + 1) on the quadric
  threefold at a = 0. The formula was derived after the count 4056 was known, so its agreement is a retrospective
  check.

Equal counts do not identify two varieties. The identification of the component with the section of Z stays open
(A5-807); an explicit linear change of the 15 coordinates that carries the 36 quadrics over would prove it. The count
is a statement modulo 5, and it excludes a Segre section over Q(i) only for an equivalence that reduces modulo a prime
over 5.

[result.json](result.json) is the record. `--self-test` runs four controls: a dropped quadric, the formula of another
rank, permanents in place of minors, and a 2-form of rank 2.
