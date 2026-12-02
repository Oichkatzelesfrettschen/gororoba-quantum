# W8 unit-replacement cells at a 12 h limit

The four W8 cells of `scripts/a5_weight_slice_unit_cells.py` (W8 -> N- and W8 -> N+ at the roots of -1
10754 and 21255, modulo 32009) ran once each under a 12 h timeout and a 26 GiB address-space limit,
all four at once on one 16-vCPU, 128 GiB cloud VM with Singular 4.4.1 (`singular-version.txt`). The
300 s route of the parent record leaves these cells at `timeout`; the longer limit locates the stall.

Each `.sing` file equals `cell_script("w8", root, orbit=orbit)` of the producer at the commit that adds
this directory, byte for byte (sha256 in `SHA256SUMS`). Each `.out` file is the Singular output, and
`status.txt` holds the exit status and wall seconds of each cell.

| Cell | Root | satstd basis: generators, seconds | Leading power of u | Exit |
|---|---|---|---|---|
| W8 -> N- | 10754 | 1,524, 19,377 | 5 generators | 124 at 43,201 s |
| W8 -> N- | 21255 | 1,524, 19,491 | 5 generators | 124 at 43,201 s |
| W8 -> N+ | 10754 | 1,524, 19,606 | 5 generators | 124 at 43,201 s |
| W8 -> N+ | 21255 | 1,524, 19,629 | 5 generators | 124 at 43,201 s |

Every cell prints `CERT unit_identity_bad 0 all_positive_degree 1`, the quadric ideal K with 144
generators, dimension 6 and multiplicity 50, `CERT pivot_nonzerodivisor_mod_J 1` and
`CERT satstd_isSB 1`. The saturated standard basis keeps 5 generators whose leading monomial contains u,
so each cell enters the colon iteration by u. None prints `CERT colon_equal_after_iterations` or a
`FIBER` line before the limit: the iteration runs for the remaining 6.6 h without stabilizing.

The cells write their basis to one shared file name, `iso-nm-p.c-u-full.hs.ssi`, so the single
55,343,989-byte file left on the VM is the last writer's and cannot be attributed to one cell. It is not
retained here; a rerun that resumes from a saved basis needs a per-cell file name first. The
[modulo-colon cell](../w8-modulo-colon/README.md) (A5-728) names its basis per cell and resumes from it.

The four cells hold two distinct computations. The REL, GEN, UNIT, NAKAYAMA, selected, generator-weight and
K-quadric lines of `w8-Nm-10754.out` equal those of `w8-Np-21255.out`, and those of `w8-Nm-21255.out` equal those
of `w8-Np-10754.out`, although the two scripts of each pair differ in 170 lines (the root and the slice matrix):

    for c in Nm-10754 Np-21255 Nm-21255 Np-10754; do
      grep -E '^(REL|GEN|UNIT|NAKAYAMA|selected|generator weights|K quadrics)' w8-$c.out | sha256sum
    done

This reads two digests, each twice. The sign automorphism of A5-013 exchanges N- and N+, and the substitution of the
other root of -1 is the Galois conjugation of F_32009(i) = F_32009, so the pairing is the expected one. A replay of each
script up to K on Singular 4.4.1 reproduces every one of those lines in about 28 s. The stall is therefore one
computation, seen at one prime under both roots.

Ledger row: A5-713. On the two closed coordinate sections `S_1` and `S_2` of `V(J_r)`, direct Rees elimination of the
unit-cleared Pfaffians `G_r[1..24]` from these scripts finishes in under 2 seconds per cell and certifies the Veronese
surface `v_2(P^2) subset C_20`, the degree-5 scroll `S(2, 3)` and disjoint twisted cubic `v_3(P^1) subset C_30`, and the
intersection conic in `C_20 cap C_30` inside the actual special fiber across all four cells and over `Q(i)`
([a5-w8-special-fiber-subloci](../../a5-w8-special-fiber-subloci/README.md), ledger row A5-722).
