# Predictions: six- and eight-term Cayley-Dickson kernel-nuller operands at N = 32

Written 2026-12-10T17:19:59Z, before the exhaustive runs. Successor to the four-term search of
[predictions.md](predictions.md) and [README.md](README.md); the four-term record keeps its bytes.

## Families
- Six-term: every index set of six distinct indices in 0..31 whose XOR is 0 (27,776 sets), first coefficient 1 and
  the other five in {1, -1, i, -i} (1024 patterns): 28,442,624 operands.
- Eight-term: every coset of a three-dimensional subspace of F_2^5 (155 subspaces, 620 cosets), first coefficient 1
  and the other seven in {1, -1, i, -i} (16,384 patterns): 10,158,080 operands.
- Counts per operand as in the four-term record: dark rows, kernels, live kernels; throughput for every operand with
  a live kernel.

## Timing (exploratory, not a result)
300 random operands of each family: six-term 0 live in 300; eight-term live counts 0 (295), 1 (4), 2 (1).

## Predictions
- E1: the six-term maximum live count is at most 6, and under 1% of six-term operands have a live kernel.
- E2: the eight-term maximum live count is at most 12.
- E3: no operand of either family reaches 24 live kernels, the count of eight textbook four-input kernel-nullers
  (3 kernels per 4 inputs), and no operand with a live kernel exceeds throughput 3/4.
- E4: the best throughput among live operands of either family is at most 1/4, the four-term maximum.

## Counts against
- E3 failing would mean an algebraic family matches or beats the textbook design per input: the MATH-350 question
  answered in the algebra's favor.
- E1, E2 or E4 failing refutes the prediction, not E3; each is reported with its maximizing operand.
