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

The split by decoupling is post hoc: it was chosen after the misses were seen, and it is mixed with date and backend. The
jobs of 2026-11-30 on ibm_kingston differ by one operand. The controlled comparison is the job of 2026-12-26 below, whose arms share one job and one set of qubits.

The job of 2026-12-26 on ibm_kingston holds five placements, each with and without an echo, as four fixed copies and as eight random frames. The exact dimension is 12.

| Circuits | Echo | Dimension by vote, per placement | Reversed votes of 128 | Label chi-square per degree |
|---|---|---|---|---|
| fixed | off | 12, 11.64, 7.74, 10.84, 12 | 0, 1, 19, 7, 0 | 2.6 to 18.8 |
| fixed | on | 12 on all five | 0 | 2.3 to 3.2 |
| frames | off | 12 on all five | 0 | 1.4 to 2.1 |
| frames | on | 12 on all five | 0 | 1.2 to 2.1 |

The prediction said that all ten fixed cells read 12; three without an echo do not. The chi-square compares the contrast of the 32 labels of an arm with one common contrast and shot
noise. It is largest where votes reverse, so one job can show a label-dependent error without frames. The frames hold twice the shots of the fixed copies.

The wires of different placements are uncorrelated within a shot: over 360 pairs the squared correlation is 1.02 times shot noise.

### A prediction on jobs that took no part

[prediction-garnet.md](prediction-garnet.md) was committed before the vote was computed on the five real IQM Garnet jobs of the A_5 kernel circuits; [garnet_vote.py](garnet_vote.py) writes
[garnet-vote.json](garnet-vote.json). All three predictions hold: the selector is a function of the data bits in every circuit, every pooled operand and kind reads exactly in every job, and all 440 single circuits do.
With the selector shuffled against the labels, 28 of 440 circuits still pass, all in the three jobs that hold the operand s016 with its two-value table.
The jobs include the two of 2026-12-25 in which the contrast ratio showed a loss that stayed unexplained. The test is mild: these circuits have at most eight labels and a higher contrast than those on Heron.

Limits. The outcome is a sample (x, f(x)) of a function that a table holds, so the circuit gives no advantage over reading the table. The vote needs
about as many shots per label as the contrast demands, and at a contrast near 0.1 it fails. The records already hold a `sign_agreement` against the ideal signs, and
the coset-block analysis a `nullity_estimate` that uses them; the vote uses none.

## Alignment sets are initial segments, up to an affine map

For a pair e_i, e_j of A_n the kernel dimension N counts the aligned pairs {k, k XOR m}, m = i XOR j. These pairs form a subset of F_2^(n-1).

**Exact, finite.** For all 42,909 pairs of A_4 to A_8 this subset is an affine image of the initial segment {x < N}. The test looks for a half-space that holds the set, or that the set holds, and
repeats on the rest one dimension down. So N alone fixes the set up to an affine map, and with it the Walsh spectrum. The algebraic degree is n - 1 - v_2(N) for N > 0, where v_2 is the exponent of 2 in N; the script checks this too.

**Conjecture.** The same holds for every n >= 4. One pair whose set fails the test refutes it. A written proof by induction on the level exists outside this repository and awaits review. Earlier results give the material for a proof: the recursion of the sign table in
[cd-sign-pauli-structure](../cd-sign-pauli-structure/README.md), the degrees of the sign rows in [cd-sign-row-anf](../cd-sign-row-anf/README.md), and the bent sign table in gororoba-math `lean/GororobaMath/CayleyDickson/SignBent.lean`.

## Replay

```sh
"$PYTHON" docs/evidence/a5-kernel-sign-decode/sign_decode.py --check docs/evidence/a5-kernel-sign-decode/result.json
"$PYTHON" docs/evidence/a5-kernel-sign-decode/sign_decode.py --self-test
"$PYTHON" docs/evidence/a5-kernel-sign-decode/garnet_vote.py --check docs/evidence/a5-kernel-sign-decode/garnet-vote.json
```
