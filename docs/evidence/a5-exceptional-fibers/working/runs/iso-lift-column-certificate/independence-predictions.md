# Predictions for the independence of the 17 Iso classes

Written before `independence.py` exists. A scratch run of the same computation on the compute workstation
(2026-12-01) already printed the counts below, so these predictions record an observation and test its reproduction
by the retained producer; the red team of pull request 1113 reported the order-3 count first.

Setting: R = Q(i)[s1..s9], J0 = (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9) (the retained germ, prime), I the ideal of the
126 raw 4-Pfaffians of W, m = (s1..s9), the torus weights (1, 0, 3, 2, 2, 1, 4, 4, 3). In the quotient
A_K = R / (J0 + (s2^K)) each Pfaffian is weight-homogeneous, so each weight piece of the image of J0 + m I is a
finite-dimensional space.

- I1: at K = 3 and K = 4 the 17 selected Pfaffians are linearly independent modulo the image of J0 + m I, weight by
  weight (4, 4, 6 and 3 classes in weights 3, 4, 5 and 6); at K = 1 and K = 2 fewer (12 and 15) are, and two selected
  Pfaffians (indices 15 and 125) vanish at K = 1.
- I2 (deduction): a constant relation sum c_k PF_(sel k) in (J0 + m I) O, O the local ring at the origin, gives one in
  R modulo J0 + m I (U f in J0 + m I with U = u + U1, u != 0, U1 in m, and U1 f in m I), whose image in A_K lies in the
  image of J0 + m I; so I1 at one K proves the 17 classes independent in I/mI.
- I3 (control): replacing one selected Pfaffian by a combination of two others drops the count by one.

Falsifier: a count below 17 at K = 3 or 4, or an inhomogeneous Pfaffian in A_K.
