# Predictions for the product formula on all eight blocks

[predictions.md](predictions.md) compares the product formula with the exact evolution on the blocks of e_4 and
e_0. These predictions extend the comparison to every block, for both operands, at theta = 1/4, t in {1, 2} and
every step count n from 1 to 16. They are written after the first record and its review, and before any code builds
the other six blocks. Notation as in predictions.md; S_n is the n-step symmetric product formula and
E = exp(theta G), both restricted to one block.

- **Z16, commuting blocks.** On the four blocks of e_1 + e_10 with the bit of value 4 set, every entry of S_n - E is
  below 1e-60 in absolute value at every n. Falsifier: a larger entry.
- **Z17, anticommuting blocks without e_0.** On the three such blocks of e_1 + e_10 and the seven of e_1 + e_9, the
  survival of every basis input under S_n is cos^2(n arccos(cos^2(t theta / n))) and under E is
  cos^2(sqrt 2 t theta), to 1e-60. The survival error of each of the 12 and 28 inputs therefore equals the recorded
  contrast error at that n. Falsifier: an input with another value.
- **Z18, entry error.** On the blocks of Z17 the largest entry of |S_n - E| at n = 8 is below
  theta^3 |t|^3 / (2 n^2), the leading remainder of the symmetric formula with
  ||[B, [B, A]]|| = ||[A, [A, B]]|| = 4 |t|^3: 1.2207e-4 at t = 1 and 9.7656e-4 at t = 2. Falsifier: a larger
  entry. The ratio of the entry to the bound is recorded without a prediction.
- **Z19, block of e_0.** At t = 1 the four inputs of the block follow Z17. At t = 2 the survival errors of the
  inputs e_0, e_1, e_b, e_(1 xor b) agree between the two operands position by position to 1e-60, by the sign
  conjugacy of the two blocks. Falsifier: a position where they differ. The values at e_1, e_b and e_(1 xor b) for
  t = 2 are recorded without a prediction.
