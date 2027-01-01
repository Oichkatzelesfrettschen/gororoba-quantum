# The finite automorphisms of A_5 on the strata

The automorphism group of A_5 over R is G_2 x S_3 x S_3 (Eakin and Sathaye 1990, Corollary 2.5, iterated from
dimension 8). Each S_3 has an involution eps, the sign of the upper half, and an element psi of order three that turns
every plane of a pure unit and its double by 120 degrees. `eps_4` and `psi_4` are the sedenion maps applied to both
halves of A_5; `eps_5` and `psi_5` belong to the top doubling.

[finite_symmetries.py](finite_symmetries.py) checks, in exact arithmetic over Q(sqrt 3) (ledger row A5-805):

- the four maps preserve all 1,024 basis products, satisfy the relations of S_3 x S_3, and generate a group of order 36;
- on the split coordinates z'_1 to z'_15, `psi_5` is the scalar e^(-2 pi i/3) and `psi_4` is the boost with c = -1/2 and
  s = i sqrt 3/2 that fixes z'_8. Both lie in the connected group H = G_2(C) x SO(2, C) x C^*, so they fix every
  H-orbit;
- on the split coordinates `eps_4` is a diagonal sign matrix and `eps_5` is one followed by complex conjugation. Both
  sign matrices keep the Lie algebra of H under conjugation, and the generators of that algebra are rational, so the
  involutions carry H-orbits to H-orbits;
- the involutions permute the orbits of nullity at least 8 as follows, with the nullity of every image unchanged.

| Map | Exchanged | Fixed |
|---|---|---|
| `eps_4` | X+ and X-, N+ and N-, V^a+ and V^a- | W8, E8-bar, Iso, B9, V, VB |
| `eps_5` | the same three pairs | the same six |
| `eps_4 eps_5` | none | all twelve |

Both involutions induce one and the same exchange, so the finite part acts on the orbits through a group of order two,
and `eps_4 eps_5` carries each fiber of an incidence to a fiber of the same incidence. Whether it acts nontrivially on
a fiber cone is not decided here.

An orbit is read from the closures that hold a point. The twelve membership patterns are distinct, and
[a5-strata-regularity](../../a5-strata-regularity/README.md) supplies the representatives and the closure ideals. The
kernel-pencil group of rows A5-378 and A5-379 holds `psi_4` and both involutions and leaves `psi_5` out, because
`psi_5` is a scalar there.

[result.json](result.json) is the record. `--self-test` runs nine controls, among them a quarter turn in place of
`psi_5`, which breaks basis products.
