# Predictions: nullity strata of null operands at n = 4

Written on 2026-12-25 before the seeds of the record were read. An exploratory run came first: 36,000 operands from a
pseudorandom generator with the literal seed 5 over F_5, F_13 and F_29 agreed with the rule below in every case, and never drew the
case a' = b' = 0. The registered run takes the primes 17, 37 and 32009 and values 20 to 40 of the ANU draw 2026-12-24T213726Z.

1. The pair (nullity of L_x, rank of the four generators) equals the value of the rule in the record's README at every draw:
   (4, 4), (6, 3), (8, 2), (8, 1) or (10, 1). One other pair refutes the theorem.
2. Every one of the six cases of the rule is drawn at every prime.
3. The rule without its clause on pure operands fails on some draw.
4. For pure operands the nullity is the sum of the nullities of L_a + i R_b and L_a - i R_b at every draw.
5. Over Q(i) the element y = e_1 + e_10 + i e_11 has half multiplicity 8 and nullity 6.
