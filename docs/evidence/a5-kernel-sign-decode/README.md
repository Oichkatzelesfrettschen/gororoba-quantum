# Kernel dimensions as counts of signs

Exploratory. Two readings of data and tables that the repository already holds; [sign_decode.py](sign_decode.py) computes both and
[result.json](result.json) holds the record, integers alone.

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

The job of 2026-12-26 on ibm_kingston, read the same way in a separate exploratory pass outside this script: with an echo, random frames
or both, the vote gives 12 on every placement, where the ratio gives 10.22 to 12.77. In the fixed form without an echo it fails on three of five, with
up to 19 of 128 signs reversed. There the contrast of the labels scatters by 18.8 times the shot noise. Reversed signs are therefore a mark of
coherent errors that one job shows without frames.

Limits. The outcome is a sample (x, f(x)) of a function that a table holds, so the circuit gives no advantage over reading the table. The vote needs
about as many shots per label as the contrast demands, and at a contrast near 0.1 it fails. The record already holds a `sign_agreement` against the ideal signs;
the vote uses none.

## Alignment sets look like initial segments

For a pair e_i, e_j of A_n the kernel dimension N counts the aligned pairs {k, k XOR m}, m = i XOR j. That set is a Boolean function on n - 1 bits.
For all 10,524 pairs of A_4 to A_7:

- algebraic degree + v_2(N) = n - 1 for N > 0, where v_2 is the exponent of 2 in N;
- the sorted absolute Walsh spectrum and autocorrelation equal those of the initial segment {x < N}.

A random set of the same size passes the second test in 8 of 972 draws.

**Conjecture.** Every alignment set is an affine image of {x < N}. Equal spectra are necessary and not sufficient. A pair whose set no affine map
sends to the segment refutes it. The recursion for the sign rows in [cd-sign-pauli-structure](../cd-sign-pauli-structure/README.md) is the likely route to a proof.

## Replay

```sh
"$PYTHON" docs/evidence/a5-kernel-sign-decode/sign_decode.py --check docs/evidence/a5-kernel-sign-decode/result.json
```
