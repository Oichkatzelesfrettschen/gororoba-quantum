# Kernel dimensions as counts of signs

Exploratory. Two readings of data and tables that the repository already holds; [sign_decode.py](sign_decode.py) computes both and
[result.json](result.json) holds the record.

## A vote per label reads the kernel dimension

The circuit of an operand gives each value x of its five data bits one selector value f(x), with all 32 values equally likely. The kernel
dimension N is a count of these signs. The analyses so far divide two contrasts, and an error that differs by label shifts the ratio. A
majority vote of the selector for each x needs no ideal sign and returns a count.

Measured over the 14 collected jobs of the kernel maps on ibm_fez, ibm_kingston and ibm_marrakesh, replicas pooled:

| Jobs | Operands read exactly |
|---|---:|
| with XX decoupling (7) | 35 of 35 |
| without (7) | 32 of 44 |
| single placements, all jobs | 394 of 628 |
| single placements, by the difference of the arms | 440 of 628 |

The last row compares the share of selector 0 in the plus arm with that in the minus arm for each label. The ideal values of the arms are opposite, so an offset common to both leaves the vote. A reviewer proposed it after the first results; pooled, it
reads 68 of 79. In 11 of the 394 placements wrong votes cancel in the count.

The prediction written before the run said that every pooled operand reads exactly. It fails on 12, in four jobs without decoupling.

The split by decoupling is post hoc: it was chosen after the misses were seen, and it is mixed with date, backend and twirling, which only four of the decoupled jobs use.
The prediction stood in the scratch script of the session and was not committed before the run. The
jobs of 2026-11-30 on ibm_kingston differ by one operand. The controlled comparison is the job of 2026-12-26 below, whose arms share one job and one set of qubits.

The job of 2026-12-26 on ibm_kingston holds five placements, each with and without an echo, as four fixed copies and as eight random frames. The exact dimension is 12.

| Circuits | Echo | Dimension by the count of the complex arms, per placement | Reversed votes of 128, all four arms | Label chi-square per degree |
|---|---|---|---|---|
| fixed | off | 12, 12, 7.5, 10.5, 12 | 0, 1, 19, 7, 0 | 2.6 to 18.8 |
| fixed | on | 12 on all five | 0 | 2.3 to 3.2 |
| frames | off | 12 on all five | 0 | 1.4 to 2.1 |
| frames | on | 12 on all five | 0 | 1.2 to 2.1 |

The prediction, which stood in a scratch script and was not committed, said that all ten fixed cells read 12; two without an echo do not, and a third has one reversed vote in an arm that the count leaves out. The label chi-square stays above 1 in every cell, with frames and an echo as well, and its source is open. The chi-square compares the contrast of the 32 labels of an arm with one common contrast and shot
noise. It is largest where votes reverse, so one job can show a label-dependent error without frames. The frames hold twice the shots of the fixed copies, about 1,024 against 512 for a label and arm; every choice of four of the eight frames, at equal shots, still reverses no vote on any placement.

The wires of different placements are uncorrelated within a shot: over 360 pairs the squared correlation is 1.00 times shot noise within each of the 96 circuits, and 1.02 times for the signed mean over the circuits.

### The failing labels point to coherent gate errors

The labels that fail repeat. For the operands e_1 +- e_26 and e_1 +- i e_26 the pooled votes of 2026-11-29 fail on labels among 0, 1, 4, 5 and 30 on ibm_fez, and among 0, 1, 4 and 5 on ibm_kingston, in both arms. The profile of a
circuit is its contrast for each label. Twelve jobs hold the same ten circuits, two operands on the units 1 and 3 and three on 1 and 26 in two arms. Mean correlation of the profiles between two jobs:

| Pair of jobs | Job pairs | Same operand | Other operand, same units | Other units | Opposite arm | Largest shifted |
|---|---:|---:|---:|---:|---:|---:|
| no echo, different processors | 7 | 0.51 | 0.52 | 0.22 | 0.46 | 0.31 |
| no echo, same processor | 3 | 0.55 | 0.49 | 0.31 | 0.51 | 0.23 |
| echo, gates twirled in neither | 6 | 0.87 | 0.55 | 0.17 | 0.45 | 0.25 |
| echo, gates twirled in one | 12 | 0.17 | 0.08 | 0.13 | 0.19 | 0.16 |
| echo, gates twirled in both | 3 | 0.45 | 0.32 | 0.11 | 0.47 | 0.25 |
| one job with an echo | 35 | 0.25 | 0.21 | 0.22 | 0.28 | 0.25 |

- Circuits on the same units share the pattern across processors, and circuits on other units share little of it. The pattern belongs to the circuit template.
- With an echo it repeats at 0.87 between jobs, and twirling the gates in one of the two removes it. Twirling turns coherent gate errors into random ones, so coherent errors make most of the pattern.
- A readout bias of the selector would give the two arms, whose ideal values are opposite, profiles of opposite sign. They agree, so that bias is not the cause.
- Of the 71 reversed votes of the 14 jobs, 27 are reversed by more than three standard errors: these labels carry a wrong sign, and more shots leave it wrong.

Limits. The analysis was chosen after the repeated labels were seen, a reviewer proposed the split by twirling, and the pairs share jobs: the echo rows rest on seven jobs of one night on ibm_kingston. A bias of the data bits toward 0 adds to the
pattern without an echo. Hypothesis: a simulation of the compiled circuit with coherent errors on its gates predicts the pattern. A simulated profile uncorrelated with the measured one refutes it.

### A prediction on jobs that took no part

[prediction-garnet.md](prediction-garnet.md) was committed before the vote was computed on the five real IQM Garnet jobs of the A_5 kernel circuits; [garnet_vote.py](garnet_vote.py) writes
[garnet-vote.json](garnet-vote.json). All three predictions hold: the selector is a function of the data bits in every circuit, every pooled operand and kind reads exactly in every job, and all 440 single circuits do.
With each label paired with the selector of the next shot, 32 of 440 circuits still pass, all of them circuits of the operand s016 with its two-label table, 24 of them with one selector value for both labels. Labels that the ideal law gives zero probability are left out of the count; a reachable label without shots, or with a tie, would count as wrong, and the fewest shots of a reachable label in one circuit are 249.
The jobs include the two of 2026-12-25, whose contrast is 0.35 and 0.59 where the calibrated model gives 0.63 and 0.85, a loss that stayed unexplained. The test is mild: these circuits have at most eight labels an arm and a higher contrast than those on Heron.

The shots of these jobs keep no memory: over 264 to 352 measured bits a job, the correlation with the next shot has a chi-square per degree of 0.92 to 1.22, and the difference between the two halves of a circuit 0.94 to 1.19.
Both predictions, written in the session before the run, asked for less than 1.3.

Limits. The outcome is a sample (x, f(x)) of a function that a table holds, so the circuit gives no advantage over reading the table. The vote needs
about as many shots per label as the contrast demands, and the failures on Heron lie at mean contrasts up to 0.18. A bound of Hoeffding type covers this: a vote over m shots with error rate p below one half fails with probability at most exp(-2 m (1/2 - p)^2), for any spread of p over the labels. That is why an uneven contrast shifts the ratio and leaves the vote. The records of these jobs already hold a `sign_agreement` against the ideal signs and
a `nullity_estimate` from the contrasts; the vote needs neither the ideal signs nor the size of a contrast. The Garnet script scores votes against the ideal values and estimates no dimension.

## Alignment sets are initial segments, up to an affine map

For a pair e_i, e_j of A_n the kernel dimension N counts the aligned pairs {k, k XOR m}, m = i XOR j. These pairs form a subset of F_2^(n-1).

**Exact, finite.** For all 42,909 pairs of A_4 to A_8 this subset is an affine image of the initial segment {x < N}. The test looks for a half-space that holds the set, or that the set holds, and
repeats on the rest one dimension down. So N alone fixes the set up to an affine map, and with it the Walsh spectrum. The algebraic degree is then n - 1 - v_2(N) for N > 0, since {x < N} depends on the leading n - 1 - v_2(N) bits alone and holds their full product, where v_2 is the exponent of 2 in N; the script checks this too.

The sets reach degree n - 1, so the normal forms of quadratic functions over F_2 do not cover them.

**Proved at every level.** Let n >= 2 and let i, j be distinct nonzero indices below 2^n. An affine surjection q of F_2^n onto F_2^(n-1), whose fibers are the pairs {k, k XOR m},
sends the aligned indices exactly to the values below N. Lean checks the statement as `Tower.exists_segment_coordinates` in gororoba-math
`lean/GororobaMath/CayleyDickson/AlignedPairSegment.lean` (commit 9a9ac058d, sha256 `8f5f18c1376c9b7f64f0a82ce39d4706d7a103fd2435efdddb7ea3f6fab75e9e`), with the three standard axioms and a kernel replay.

The proof is an induction on the level that carries a second set, the two pairs in {0, i, j, m}. Write S for the aligned pairs and E for those two. Some affine bijection onto F_2^(n-1)
sends S to {x < N} and E to {N, N + 1}, and 4 divides N. At n = 2, S is empty and E is the whole of F_2. Let n go to n + 1, with h = 2^n and with S and E taken from the lower parts of the two indices:

- Both indices in one half, with lower parts that are nonzero: the new S is S x F_2, and x -> 2x + (new bit) sends it to {x < 2N}.
- The indices in different halves, with lower parts that are distinct and nonzero: the new S is the complement of (S ∪ E) x F_2, where the last coordinate is a linear bit that tells k from k XOR m' for the lower m'. That product goes to {x < 2N + 4}, and flipping every bit sends its complement to
  {x < h - 2N - 4}.
- A lower part that is 0, or two equal lower parts: a pair in one half with a lower part 0, or a pair in different halves with either property, has no aligned index, and a linear bijection places E at {0, 1}.

In the first two cases the new E lies in the four points E x F_2, which land on the block next to the new segment. An affine map of the two lowest bits moves it to the first two of them and keeps the segment, since 4 divides its length.

**Earlier work.** [Zhilina](https://arxiv.org/abs/2608.28163), in Part II of a study of orthogonality graphs of real Cayley-Dickson algebras, builds the graph on the pairs (e_i, e_j) and (e_i, -e_j) by induction on the level (Lemma 3.19, Theorem 3.20 and Theorem 4.6),
which gives the set steps for two units in different halves. The paper does not state the affine form, and a search of the paper for the words affine, segment, hyperplane and Walsh finds none. Brown's thesis of 1972 treats sums of two basis units
at dimension 16 (Theorem 8.1) and holds no such statement for every level. The recursion of N is `Tower.alignedPairCount_succ_cases` of gororoba-math. Related results are the recursion of the sign table in
[cd-sign-pauli-structure](../cd-sign-pauli-structure/README.md), the degrees of the sign rows in [cd-sign-row-anf](../cd-sign-row-anf/README.md), and the bent sign table in gororoba-math `lean/GororobaMath/CayleyDickson/SignBent.lean`.

## Replay

```sh
"$PYTHON" docs/evidence/a5-kernel-sign-decode/sign_decode.py --check docs/evidence/a5-kernel-sign-decode/result.json
"$PYTHON" docs/evidence/a5-kernel-sign-decode/sign_decode.py --self-test
"$PYTHON" docs/evidence/a5-kernel-sign-decode/garnet_vote.py --check docs/evidence/a5-kernel-sign-decode/garnet-vote.json
```
