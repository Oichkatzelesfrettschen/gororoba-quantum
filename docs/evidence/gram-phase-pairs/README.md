# What the Gram probability table erases

The two members of each of eight phase pairs have identical ideal
computational probabilities and orthogonal final pure states. A product
of two local Pauli measurements separates them exactly in the ideal
circuit. Every one-wire marginal is maximally mixed. The
[builder](../../../gororoba_quantum/gram_phase.py) implements the new
basis offline. The [IBM records](result.json) measure the original
basis. They cannot retrospectively measure the new observable.

## Which sign changes?

The [tower](../../../gororoba_quantum/pathion_gram_moment_tower.py)
selects one representative per unitary up to global phase. Divide its
two by two block by the first diagonal sign. Write the result as
A + B with A = diag(1,d) and B having off-diagonal entries b,c.
Here d is a sign, b a fourth root of unity and c = ±b. There are
4 × 2 × 2 possibilities. Use b = 1 or i to orient the positive member.
Its partner negates b and c together. The determinant d − bc stays
fixed. In particular the partner relation supplies equal labels without
establishing which label holds. A classical determinant already answers
the latter question.

The distinction between an overall sign and a branch-relative sign
also appears in gororoba-open, `crates/cd_kernel/src/cayley_dickson/boolean_phase.rs`.
That oracle uses a controlled reference branch. Here the first selector
supplies the reference. The second selector creates a measurement choice
that hides the sign. The [previous Gram analysis](../gram-register/README.md)
derives the two classical laws. The [eight sectors](../gram-pattern-contrast/README.md)
organize outcomes within a pattern. Phase pairs organize different
patterns with the same ideal law.

## Recovering the sign in another basis

Write U = A†B. Before the final selector Hadamards the four operator
branches in little-endian selector order are I, U, U†, I. They act on
the data half of a Bell pair with coefficient 1/2 each. The first final
Hadamard commutes through the second controlled operation. For selector
outcome signs s,r the data operator is

    K(s,r) = ((1 + rs)I + sU + rU†) / 4.

The factor 1/4 comes from four selector Hadamards. The Bell pair adds
1/√2 to matrix entries when read as amplitudes. Negating B exchanges
(s,r) with (−s,−r), so the word permutation is XOR 12. The ideal laws
depend only on selector parity or all-wire parity and survive that flip.
Before the Hadamards the partner changes two branch signs, so the
overlap is (1 − 1 − 1 + 1)/4 = 0.

Write U = λP. If b = dc then P = X and λ = b. Otherwise P = Y
and λ = ib. A selector toggle pairs branches I with U and U† with I.
For real λ the initial selector X times P has expectation λ after
the controlled operations. For imaginary λ the corresponding Y times P
has expectation Im λ. The final Hadamard sends X to Z and Y to −Y.
Thus measure selector 2 and data in these bases.

| λ | Selector 2 | Data | Expected product |
|---|---|---|---:|
| 1, −1 | Z | P | λ |
| i, −i | Y | P | −Im λ |

The circuit measures Y by applying S† then H before Z readout.
The product uses mask 5 on the rotated register. Both members use the
same axes. All four single-wire density matrices equal I/2 because
each branch is maximally entangled on data and reference and the
selector off-diagonals contain tr U = 0. Two wires therefore suffice
and one wire cannot distinguish the partners on this final state.
This minimality concerns one pair and this circuit. The observable
depends on the known block. It supplies a control for phase fidelity,
without a computational advantage claim.

The [tests](../../../tests/gororoba_quantum/test_gram_phase.py) compare
the amplitude formula with Qiskit at absolute tolerance 1e−12. At scale
4√2 the finite computations use exactly representable small Gaussian
integers. They check all 16 blocks, every one-wire Pauli, eight overlaps,
opposite eigenvalues and zero expectation after replacing P by Z.
The [witness prediction](witness.md) precedes those checks.

## An exact interpretation of agreement

Let n be the word count and x,y the selector counts for 00 and 11.
Reversing both selectors gives two original scores 8x − 3n and
8y − 3n. Their midpoint m = 4(x+y) − 3n is exactly agreement.
The discarded term u = 4(x−y) equals 2(W4 + W8). The orientations
are m ± u. The smallest possible worst discrepancy to these two scores
is |u|, attained uniquely at m. For any fixed numerical target t their
mean squared error is (m−t)² + u². This identity compares both
orientations of the same observations. It gives neither an accuracy
ordering on a fixed orientation nor a second sample.

In the eight parity sectors reversal permutes bins by XOR 6. Agreement
and vote stay fixed. Both common and differential counts change sign.
The integer proofs live in gororoba-math at
`lean/GororobaMath/KernelMap/GramPhase.lean`, commit
`e91d4d36a3801398203bad0a6f8b15d0c6e4eeb1`, SHA-256
`6d8f83faaed49c1053d7040ee6be00f742716eea8128b9c154e64a71e45768b7`.
Lean proves the sector permutation, midpoint identity, radius lower
bound with uniqueness at equality, risk identity and odd-energy test.
The circuit checks and empirical findings have separate evidence.

## Measured phase contrasts

For separately executed partners let C± be the placement-pooled
(W5 + W9)/2. Store E = C+ + C− and O = C+ − C−. The phase-even and
phase-odd coefficients are E/2 and O/2. The identity
O² − E² = −4 C+ C− explains why opposite signs favor odd energy.
Summing across four pairs weights large signals quadratically.
A common classical output channel on identical ideal distributions
predicts zero population O. A sample difference alone cannot rule out
fluctuations. An equivariant error process instead predicts zero
population E for this observable. The data can contain both components.

The table gives O for aligned pairs in record order, then the sum of
E² and O² over those four pairs. Each member uses all eligible sites.
Each historical site contributes 8,192 words per member. The final row
uses only 512 and remains void. Compare signs within rows or normalize
by exposure before comparing magnitudes across jobs.

| Job | Real d− | Real d+ | Imaginary d+ | Imaginary d− | ΣE² | ΣO² |
|---|---:|---:|---:|---:|---:|---:|
| Kingston November | 7122 | 5880 | −213 | 6822 | 44412885 | 131882337 |
| Kingston transfer | 6638 | 6455 | −1476 | 7151 | 59767246 | 139045446 |
| Fez | 8104 | 10160 | 969 | 9178 | 46809681 | 254075061 |
| Marrakesh | 5077 | 5105 | −142 | 5116 | 15471834 | 78030574 |
| Kingston prefix | 7305 | 8123 | 117 | 8357 | 55218916 | 189199292 |
| Kingston standalone, void | 375 | 398 | 221 | 244 | 325746 | 407406 |

All five historical jobs favor odd energy, including in the misaligned
class. The aligned imaginary d+ pair changes sign. Three other aligned
orientations remain positive. The phase energy inequality alone therefore
fails as a label discriminator. These retrospective results use the
[prior cohort](../gram-register/runs.json), its [extension](../gram-pattern-contrast/additions.json)
and [standalone manifest](standalone.json). Marrakesh site 11 stays
excluded. All 16 standalone sites remain in the stress case. Calibration,
compilation and simultaneous errors remain confounded. The distinction
between marginal association and conditional dependence follows Sarovar
et al., [Detecting crosstalk errors in quantum information processors](https://arxiv.org/abs/1908.09855v3),
section on conditional independence. The comparison makes no priority
claim beyond the inspected implementations.

## Equal-word-cost falsification

Each pair at a site supplies two streams. Split each stream into width-k
batches for the single-pattern baseline. For the paired score add
corresponding width-k/2 batches from both streams. Each arm uses each
word once and returns the same number of decisions. Both count a tie
as failure. A paired decision classifies the shared label. It cannot
independently validate both circuit implementations.

| Width | Historical decisions per arm | Single failures | Paired failures | Single outside Marrakesh | Paired outside Marrakesh |
|---:|---:|---:|---:|---:|---:|
| 32 | 319488 | 459 | 445 | 49 | 55 |
| 64 | 159744 | 76 | 64 | 0 | 0 |

At 32 words the three historical Kingston jobs move from 15 to 16,
7 to 14 and 10 to 11. Fez moves from 17 to 14 and Marrakesh from 410
to 390. Removing Marrakesh reverses the pooled advantage. The standalone
stress case moves from 1 to 3 failures in 4,096 decisions at 32 and
stays at zero in 2,048 decisions at 64. The [prediction](prediction.md)
of universal weak improvement fails. Retain the individual decoder.
Words, placements, widths and the two comparisons share observations.
Equal word budgets do not establish equal runtime costs.

## Reproduction and next decisions

Run from the quantum root with the pinned CI interpreter.

```sh
"$PYTHON" -W error -m pytest -q tests/gororoba_quantum/test_gram_phase.py
"$PYTHON" scripts/gram_phase_replay.py --self-test
"$PYTHON" scripts/gram_phase_replay.py --check docs/evidence/gram-phase-pairs/result.json
```

1. Reproduce the table from each job's `rows` and `energy`. The energy
   order is even then odd. Each batch triple gives decisions, single
   failures and paired failures. A changed digest stops admission.
2. For a future blinded test, freeze pair orientation and site inclusion
   before compilation. Compare opposite phases under matched layouts
   and separately varied compilation. A sign that follows compilation
   instead of phase refutes a stable phase-only explanation.
3. Measure the rotated product and its Z control under the same preparation
   and assignment checks. Vary isolated and packed context independently.
   A failed health check voids inference. A zero product after both
   orientations pass health challenges phase retention. Predefine
   uncertainty and multiplicity rules before acquiring data.
4. Preserve the independent standalone transfer question. A new hardware
   case needs a fresh allocation, review and approval. This work makes
   no provider request.
