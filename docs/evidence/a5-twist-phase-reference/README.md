# Phase-referenced readout of the A_5 twist

`result.json` is the output of [`scripts/a5_twist_phase_reference.py`](../../../scripts/a5_twist_phase_reference.py)
`--out`. [predictions.md](predictions.md) holds R1 to R5, committed before the first run of this script (28d3e31df); all five held
on that run. An exploratory replay of the same identity on I, -I, qind and one off-diagonal twist preceded the
predictions, so R1 and R2 confirm an observed outcome on a cd_core-derived product rather than predict an unseen one.

The record extends [the identifiability record](../a5-scalar-mutation-identifiability/README.md), whose Gram-pair
readout determines Q^2 and passes the indefinite involution qind (-1 on e_10), and
[the twist-moment record](../a5-twist-moments/README.md), whose `twisted_product` it reuses.

## Findings-ledger row

- A5-755: the scalar part of one twisted product is an amplitude reference that recovers a column of the signed twist.
  - For x = e_a and y = e_a + e_b with a xor b = k, x <>_Q y = -e_0 + sigma Q e_k, sigma = cd_sign(32, a, b).
  - With p_0 and p_+- the projection probabilities of the normalized product onto e_0 and (e_0 +- e_l)/sqrt 2,
    Q[l, k] = -(p_+ - p_-) / (2 sigma p_0); the common normalization cancels.
  - The identity and qind have equal Gram values on all 31 pure units and equal coordinate intensities in the k = 10
    product, and opposite referenced contrasts (-1 and +1) at l = 10.

## What the record establishes

Products are exact Fractions from cd_core through `twisted_product`; the readout never sees Q.

- **R1, held.** Every entry of I, -I, q1, q3 and qind is recovered: 4,805 of 4,805.
- **R2, held.** The Gram-blind pair (I, qind): equal h_Q at every pure unit (the trace on all 32 coordinates, as in
  the twist-moment record), equal intensities in the probe product (a, b) = (1, 11), contrasts -1 and +1.
- **R3, held.** A readout that uses only the coordinate intensities of the product assigns I and qind the same column,
  so the sign comes from the e_0 reference. The check is the intensity equality of R2 restated as a readout, not an
  independent estimator.
- **R4, held.** The readout of the untwisted product, compared with qind, differs at exactly Q[10, 10]: the reading
  follows the product, not the expected matrix. Given R1 for I, the outcome follows; it guards the comparison code.
- **R5, held.** -I is read as -I in the cd_core basis. Conjugation maps B_t onto B_(-t), so the recovered sign is a
  statement about the labelled basis and not an isomorphism invariant.

`--self-test` checks that a flipped output coordinate and a wrong table sign each flip the reading of the
off-diagonal entry of q3, and that the identity read against q1 fails at its two diagonal entries.

## Limits

- The identity is two lines of algebra; the advance is the observable, which separates the Gram-blind pair that the
  readout table of the identifiability paper outline lists as its limit.
- No circuit is designed. A compiled test must derive the product from the algebra rather than prepare the state w,
  and must keep the e_0 and e_l amplitudes coherent: an interferometric readout of two amplitudes, not a count of
  computational-basis outcomes.
- The phase-retrieval map of the DeepMind Formal Papers library (`PaperLib/Analysis/InnerProductSpace/PhaseRetrieval`,
  formal-papers commit 91adefe) is cited as background: the file was located, not read or built.

## Replay

    "$PYTHON" -B -W error scripts/a5_twist_phase_reference.py --check docs/evidence/a5-twist-phase-reference/result.json
    "$PYTHON" -B -W error scripts/a5_twist_phase_reference.py --self-test

The first producer took 2.8 s for the record under the system CPython. The final producer passes `--check` and
`--self-test` (also under `-O`) on CPython 3.14.9 with sympy and python-flint on the compute workstation.
