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

The prediction written before the run said that every pooled operand reads exactly. It fails on 12, in four jobs without decoupling.

The split by decoupling is post hoc: it was chosen after the misses were seen, and it is mixed with date, backend and twirling, which only four of the decoupled jobs use.
The prediction stood in the scratch script of the session and was not committed before the run. The
jobs of 2026-11-30 on ibm_kingston differ by one operand. The controlled comparison is the job of 2026-12-26 below, whose arms share one job and one set of qubits.

The job of 2026-12-26 on ibm_kingston holds five placements, each with and without an echo, as four fixed copies and as eight random frames. The exact dimension is 12.

| Circuits | Echo | Dimension by vote, per placement | Reversed votes of 128 | Label chi-square per degree |
|---|---|---|---|---|
| fixed | off | 12, 11.64, 7.74, 10.84, 12 | 0, 1, 19, 7, 0 | 2.6 to 18.8 |
| fixed | on | 12 on all five | 0 | 2.3 to 3.2 |
| frames | off | 12 on all five | 0 | 1.4 to 2.1 |
| frames | on | 12 on all five | 0 | 1.2 to 2.1 |

The prediction, which stood in a scratch script and was not committed, said that all ten fixed cells read 12; three without an echo do not. The label chi-square stays above 1 in every cell, with frames and an echo as well, and its source is open. The chi-square compares the contrast of the 32 labels of an arm with one common contrast and shot
noise. It is largest where votes reverse, so one job can show a label-dependent error without frames. The frames hold twice the shots of the fixed copies, about 1,024 against 512 for a label and arm; every choice of four of the eight frames, at equal shots, still reverses no vote on any placement.

The wires of different placements are uncorrelated within a shot: over 360 pairs the squared correlation is 1.02 times shot noise.

### The circuit, more than the processor, sets which labels suffer

The labels that fail repeat. For the operands e_1 +- e_26 and e_1 +- i e_26 the pooled votes of 2026-11-29 fail on labels among 0, 1, 4, 5 and 30 on ibm_fez, and among 0, 1, 4 and 5 on ibm_kingston, in both arms. The profile of a
circuit is its contrast for each label. Mean correlation of the profiles of one circuit between two jobs, against the largest mean over the 31 cyclic shifts of the labels:

| Pair of jobs | Circuit pairs | Correlation | Largest shifted | Another operand |
|---|---:|---:|---:|---:|
| none decoupled, different processors | 77 | 0.50 | 0.26 | 0.20 |
| none decoupled, same processor | 33 | 0.52 | 0.21 | 0.29 |
| both decoupled | 231 | 0.39 | 0.15 | 0.18 |
| one decoupled | 385 | 0.22 | 0.25 | 0.16 |

The last column pairs different operands in the same arm. It lies below the same operand and above zero, so a part of the pattern belongs to the label or to a shared circuit template and the larger part to the operand's circuit.

Two processors agree as well as two jobs on one. A readout bias of the selector would give the plus and the minus arm, whose ideal values are opposite, profiles of opposite sign; without decoupling the opposite arms
correlate at 0.46 between processors and 0.51 on one, so a bias is not the cause. Of the 71 reversed votes of the 14 jobs, 27 are reversed by more than three standard errors: these labels carry a wrong sign, and more shots leave it wrong. Between a decoupled and an undecoupled job the agreement is within the range of shifted labels. The prediction asked for a correlation above 0.5 between processors; the value lies on that line. It was written after
the repeated labels were seen, and the pairs share jobs, so they are not independent. Hypothesis: errors during idle times depend on the label through the state that waits, and a simulation of the scheduled circuit with
idle errors alone predicts the pattern. A simulated profile uncorrelated with the measured one refutes it.

### A prediction on jobs that took no part

[prediction-garnet.md](prediction-garnet.md) was committed before the vote was computed on the five real IQM Garnet jobs of the A_5 kernel circuits; [garnet_vote.py](garnet_vote.py) writes
[garnet-vote.json](garnet-vote.json). All three predictions hold: the selector is a function of the data bits in every circuit, every pooled operand and kind reads exactly in every job, and all 440 single circuits do.
With each label paired with the selector of the next shot, 32 of 440 circuits still pass, all of them circuits of the operand s016 with its two-label table, 24 of them with one selector value for both labels. Labels that the ideal law gives zero probability are left out of the count.
The jobs include the two of 2026-12-25 in which the contrast ratio showed a loss that stayed unexplained. The test is mild: these circuits have at most eight labels an arm and a higher contrast than those on Heron.

The shots of these jobs keep no memory: over 264 to 352 measured bits a job, the correlation with the next shot has a chi-square per degree of 0.92 to 1.22, and the difference between the two halves of a circuit 0.94 to 1.19.
Both predictions, written in the session before the run, asked for less than 1.3.

Limits. The outcome is a sample (x, f(x)) of a function that a table holds, so the circuit gives no advantage over reading the table. The vote needs
about as many shots per label as the contrast demands, and the failures on Heron lie at mean contrasts up to 0.18. A bound of Hoeffding type covers this: a vote over m shots with error rate p below one half fails with probability at most exp(-2 m (1/2 - p)^2), for any spread of p over the labels. That is why an uneven contrast shifts the ratio and leaves the vote. The records already hold a `sign_agreement` against the ideal signs, and
the coset-block analysis a `nullity_estimate` that uses them; the vote uses none.

## Alignment sets are initial segments, up to an affine map

For a pair e_i, e_j of A_n the kernel dimension N counts the aligned pairs {k, k XOR m}, m = i XOR j. These pairs form a subset of F_2^(n-1).

**Exact, finite.** For all 42,909 pairs of A_4 to A_8 this subset is an affine image of the initial segment {x < N}. The test looks for a half-space that holds the set, or that the set holds, and
repeats on the rest one dimension down. So N alone fixes the set up to an affine map, and with it the Walsh spectrum. The algebraic degree is then n - 1 - v_2(N) for N > 0, since {x < N} depends on the leading n - 1 - v_2(N) bits alone and holds their full product, where v_2 is the exponent of 2 in N; the script checks this too.

The sets reach degree n - 1, so the normal forms of quadratic functions over F_2 do not cover them.

**Conjecture.** The same holds for every n >= 4. One pair whose set fails the test refutes it. A written proof by induction on the level exists outside this repository and awaits review. Earlier results give the material for a proof: the recursion of the sign table in
[cd-sign-pauli-structure](../cd-sign-pauli-structure/README.md), the degrees of the sign rows in [cd-sign-row-anf](../cd-sign-row-anf/README.md), and the bent sign table in gororoba-math `lean/GororobaMath/CayleyDickson/SignBent.lean`.

## Replay

```sh
"$PYTHON" docs/evidence/a5-kernel-sign-decode/sign_decode.py --check docs/evidence/a5-kernel-sign-decode/result.json
"$PYTHON" docs/evidence/a5-kernel-sign-decode/sign_decode.py --self-test
"$PYTHON" docs/evidence/a5-kernel-sign-decode/garnet_vote.py --check docs/evidence/a5-kernel-sign-decode/garnet-vote.json
```
