# Predictions for the grading characters and the N- -> N+ transport

Written before `grading_characters.py` exists or runs. The question (owner, 2026-12-01): is the sign diagonal that
the reviewers of pull request 1110 found carrying C(N-) to C(N+) the A5-013 action, or another map?

Reading of the sources, before the run: A5-013's phi(a, b) = (a, -b) on A_5 = A_4 + A_4 negates y_16..y_31, so on the
complex coordinates z_k = y_k + i y_(16+k) (k = 1..15) it is complex conjugation (`doubling_split_action.py` writes
it as z'_k -> (-1)^popcount(k) z'_k on split coordinates z_k = i^popcount(k) z'_k with rational z'). The reviewers'
diagonal +1 on e_1..e_7, -1 on e_8..e_15 is linear in z: the inner doubling sign of A_4 on both halves. For a mask m,
chi_m(e_k) = (-1)^popcount(k & m) e_k.

- G1 (proved, checked): every chi_m, m in F_2^5, is an automorphism of A_5, since e_p e_q = +-e_(p XOR q) and chi_m is
  a character; cd_core confirms it on all 1024 basis products for each of the 32 masks.
- G2: A5-013's phi is chi_16, and on z it is conjugation; the reviewers' diagonal is chi_8, linear on z. They differ.
- G3 (the decision): among the 16 linear maps z -> chi_m z (m in F_2^4) and the 16 anti-linear maps z -> chi_m conj(z),
  the ones that send the retained basepoint z0(N-) of `build_slice` exactly to z0(N+) are predicted to include
  chi_8 (linear) and, if A5-013 carries basepoint to basepoint, chi_m composed with conjugation for some m.

Falsifier of the naming: chi_8 does not send z0(N-) to z0(N+), or chi_16 does and chi_8 does not.
