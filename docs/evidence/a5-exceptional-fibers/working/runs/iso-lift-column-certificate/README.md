# Certificate of the Iso -> N- lift over Q(i), checked independently

The induced slice map of Iso -> N- ([A5-727](../iso-induced-slice-map/README.md)) rests on a lift Lm with
H_j = sum_k Lm[k, j] PF_(sel k) modulo J + m PF, which Singular computed and checked by normal forms modulo
J + TR + m PF, TR the monomials above the Pfaffian weight bound; the export here re-establishes it exactly, without TR. This directory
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
   w(0) != 0 and w J_g[l] = sum_t c_(l, t) J0[t] for every generator of J_g, and each J0[t] is an exported combination
   of J_g (the reverse inclusion). Here w = 1, so J_g = J0 in the polynomial ring itself; J0 is prime (a regular
   sequence s4, s7, s8 and an irreducible quadric, the reviewers' argument) and vanishes at the origin.
3. **Controls (C3).** `--self-test` (normal and -O) rejects fifteen tampered inputs, each for its named reason: a
   negated Lm entry, the certificate without v u0 - 1, a nonzero witness vanishing at the origin (w = 1 - u0/u0(0)
   with its cofactors scaled), a witness with a v term (scaled likewise), a germ ideal missing a generator, a negated
   and a non-constant spanning coefficient, a negated exported lift entry, a repeated record, an unknown record, a unit
   record in a column file, a doubled sign, an empty polynomial, a spanning index 0, and an NJ the JG records
   contradict. Each certificate file has its own reader, so no file shadows another.
4. **Spanning.** For each of the 126 Pfaffians PF_q, PF_q - sum_k c_qk PF_(sel k), with constants c_qk, equals a
   combination of J_g, v u0 - 1 and s_r PF_p, with exported cofactors (`span.txt`); the checker verifies all 126.
   So the 17 selected classes span I_W / m I_W.
5. **Units free of v.** w and every generator of J_g lie in Q(i)[s1..s9], so w(0) != 0 makes w a unit of the local ring
   itself; a witness with a v term is a control that must fail.
6. **Cost (C4).** On the compute workstation at the final head (Singular 4.4.1, python-flint 0.9.0): export 37.5 s wall
   and 229 MB peak for the 17 columns, the 126 spanning targets and both germ inclusions; check 5.6 s and 81 MB through
   `parallel.ordered_map`; certificates 8.1 MB. The first pilot runs ran on the build host, against the owner's
   standing order.

## What it establishes, and what it does not

The identities live in R = Q(i)[s1..s9, v]. Substituting v = 1/u0, which u0(0) != 0 licenses, removes the
v u0 - 1 terms and places every cofactor in the local ring O of Q(i)[s1..s9] at the origin; the a_v (v u0 - 1) terms
are disposed of by that substitution, not by a unit argument in R. Let I_W = (PF_q) O and I_H = (H_j) O modulo J0. Items 1 and 2 give [H_j] = sum_k Lm[k, j] [PF_(sel k)] in
I_W / m I_W, so I_H lies in I_W modulo J0. Item 4 gives I_W = (PF_(sel k)) + m I_W modulo J0. Since Lm is invertible
(the inverse transpose of the retained G), each PF_(sel k) lies in I_H + m I_W modulo J0, so I_W = I_H + m I_W, and
Nakayama's lemma gives I_H = I_W in O modulo J0. Both frames are computed from the same C in the same coordinates s,
so Lm is a coefficient matrix between the two generator lists on the weight slice (the matrix, once independence is
certified). Its reading as the map that the change from the header slice to the weight slice induces is the
local-product step of A5-598 and stays conditional on it.

Two obligations remain outside this certificate, after the independence record below:

- **Independence (closed by A5-733).** [independence.py](independence.py) shows the 17 spanning classes linearly
  independent in I_W / m I_W, so Lm is the unique matrix between the two generator lists: in
  A_K = Q(i)[s1..s9] / (J0 + (s2^K)) every Pfaffian is weight-homogeneous, and exact ranks in each weight piece give
  12, 15, 17 and 17 independent selected classes at K = 1 to 4 ([independence.json](independence.json),
  [predictions](independence-predictions.md)). A constant relation in I/mI of the local ring is one in the polynomial
  ring modulo J0 + m I (clear the unit; its non-constant part lands in m I), and the quotient by s2^K only maps it, so
  17 at K = 3 proves independence. Grok's objection that s2 has weight 0 bears on the finiteness of the weight pieces,
  which the truncation supplies. The control (one selected Pfaffian replaced by the sum of two others) loses exactly
  one class.
- **Germ.** That J0 is the germ of the Iso closure at the basepoint is the input of A5-727 and is not rechecked here.
- **Local product.** That the header slice and the weight slice are two slices of one germ, related by the
  G_2(C) x C^* action, is the geometric step of A5-598: equivariance and transversality, then the inverse-function
  step. It is a separate obligation, not a matrix test.

The two Schur forms rest on two theorems of gororoba-math `lean/GororobaMath/LinearAlgebra/PfaffianBlock.lean` (sha256
556d29fb3da15975940be1631647f09a479d7732a81e7abdc367b11542d1199d at gororoba-math commit 4aad864be):
`Matrix.schur_pfaffian_six` (Pf_4(det(B) D + X^T adj(B) X) = Pf(B)^3 Pf_10(T) over a domain with 2 and Pf(B)
nonzero) for W, and `Matrix.schur_cleared_of_mul` (for B M = c X, c^|q| Pf(T restricted to B and q) =
Pf(B) c^(|q|/2) Pf(c D + X^T M) on q) for N_H with c = Pf(B_H) and M = A_H X_H. The checker verifies its hypothesis
B_H A_H = Pf(B_H) I, which gives B_H (A_H X_H) = Pf(B_H) X_H.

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
