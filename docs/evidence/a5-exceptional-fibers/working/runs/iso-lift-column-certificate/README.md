# Certificate of the Iso -> N- lift over Q(i), checked independently

The induced slice map of Iso -> N- ([A5-727](../iso-induced-slice-map/README.md)) rests on a lift Lm with
H_j = sum_k Lm[k, j] PF_(sel k) modulo J + m PF, which Singular computed and checked by normal forms. This directory
exports that statement for all 17 columns as exact polynomial identities with cofactors, and checks them with a
separate program that recomputes every polynomial from the retained frames (ledger row A5-731).
[predictions.md](predictions.md) holds C1 to C4, written before either program existed for one column; the owner's
scope (2026-11-30) was one column first and all 17 if that was cheap.

## What is certified

R = Q(i)[s1..s9, v]. From `../iso-induced-slice-map/map-im-qi.sing`: the frames C, F and FH; the four germ equations
J0; W = det(B) D + X^T adj(B) X and N_H = Pf(B_H) D_H + X_H^T A_H X_H; PF_q = pf4(W, q) for the 126 quadruples q;
H_j = pf4(N_H, q_j) for the 17 header quadruples; u0 = Pf(B)|axis Pf(B_H)|axis.

1. **Column identities (C1).** For each j, D_j = H_j - sum_k Lm[k, j] PF_(sel k) equals
   sum_l a_l J_g[l] + a_v (v u0 - 1) + sum_(r, q) b_(r, q) s_r PF_q in R. `check_column.py` recomputes C, F, FH, W,
   N_H, every PF_q, H_j and u0 itself, takes Lm only from the retained map G of `induced-im.json` as
   inverse(transpose(G)), and checks each identity exactly. The exported Lm agrees with the derived one on every
   column.
2. **Unit evidence (C2).** u0(0) != 0; the weight pivot Pfaffian depends on s2 alone; the witness w of `unit.txt` has
   w(0) != 0 and w J_g[l] = sum_t c_(l, t) J0[t] for every generator of J_g. In the local ring O at the origin, w and
   u0 are units, so J_g O = J0 O and each D_j lies in (J0 + m PF) O. Only these two certified units are cleared.
3. **Controls (C3).** The checker rejects a negated nonzero entry of Lm, the certificate without v u0 - 1, a witness
   shifted to vanish at the origin, a witness with a v term, and a negated spanning coefficient (`--self-test`, normal
   and -O).
4. **Spanning.** For each of the 126 Pfaffians PF_q, PF_q - sum_k c_qk PF_(sel k), with constants c_qk, equals a
   combination of J_g, v u0 - 1 and s_r PF_p, with exported cofactors (`span.txt`); the checker verifies all 126.
   So the 17 selected classes span I_W / m I_W.
5. **Units free of v.** w and every generator of J_g lie in Q(i)[s1..s9], so w(0) != 0 makes w a unit of the local ring
   itself; a witness with a v term is a control that must fail.
6. **Cost (C4).** On the compute workstation (Singular 4.4.1, python-flint 0.9.0): export 43 s wall and 229 MB peak
   for the 17 columns and the 126 spanning targets; check 6.6 s and 80 MB through `parallel.ordered_map`; certificates
   8.1 MB. The first runs of this pilot ran on the build host (11 s and 4.7 s), against the owner's standing order.

## What it establishes, and what it does not

Let I_W = (PF_q) O and I_H = (H_j) O modulo J0. Items 1 and 2 give [H_j] = sum_k Lm[k, j] [PF_(sel k)] in
I_W / m I_W, so I_H lies in I_W modulo J0. Item 4 gives I_W = (PF_(sel k)) + m I_W modulo J0. Since Lm is invertible
(the inverse transpose of the retained G), each PF_(sel k) lies in I_H + m I_W modulo J0, so I_W = I_H + m I_W, and
Nakayama's lemma gives I_H = I_W in O modulo J0. Both frames are computed from the same C in the same coordinates s,
so the chart identification is the identity on O and the map it induces on the generator classes is the matrix Lm.

Three obligations remain outside this certificate:

- **Independence.** That the 17 spanning classes are linearly independent in I_W / m I_W, which makes Lm the unique
  matrix of the map, rests on Singular's standard bases in the producer (`generators 17` of the map log).
- **Germ.** That J0 is the germ of the Iso closure at the basepoint is the input of A5-727 and is not rechecked here.
- **Local product.** That the header slice and the weight slice are two slices of one germ, related by the
  G_2(C) x C^* action, is the geometric step of A5-598: equivariance and transversality, then the inverse-function
  step. It is a separate obligation, not a matrix test.

The Pfaffian identity Pf_4(Schur) = Pf(B)^3 Pf_10(T) that the frame construction uses is
`Matrix.schur_pfaffian_six` in gororoba-math `lean/GororobaMath/LinearAlgebra/PfaffianBlock.lean`, over a domain
with 2 nonzero, which covers the localized ring here.

## Files

- `export_column.sing`: the retained map script up to the lift, followed by the export; `export_column.log` its log.
- `span.txt`: per target q, the constants (SC) and the cofactors of J_g (SJ), v u0 - 1 (SV) and s_r PF_p (SP).
- `column-1.txt` to `column-17.txt`: per column, the exported Lm column (LM), the cofactors of J_g (AJ), of
  v u0 - 1 (AV) and of s_r PF_q (AP). `unit.txt`: J_g, u0, w and the cofactors of w J_g in J0 (CW).
- `check_column.py`: the independent check; `--check` and `--self-test`.

## Commands

```
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/check_column.py --self-test
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/check_column.py --check
```

Regenerating the certificates: `Singular -q export_column.sing` from this directory.
