# Clock readout of the spectrum of J_t: derivation, mimics and the result that rejects it

`result.json` is the output of [`scripts/a5_spectral_clock.py`](../../../scripts/a5_spectral_clock.py) `--out`;
`--check` recomputes it and compares bytes, and `--self-test` runs thirteen controls in normal and `-O` modes: ten
pair a property on the record's input with a mutated product, parameter or delay ladder on which it fails, and three
feed `validate` a tampered record. [predictions.md](predictions.md) holds K1 to K13, which entered git in a commit of
their own (d8aa14174) before the producer. On the first complete run twelve predictions held in full and K6 held
except for one clause of its control, which fails at t = 1
([corrections](#corrections)).

The record answers one question. The [identifiability record](../a5-scalar-mutation-identifiability/README.md)
shows that the scalar mutations B_t share every real kernel of A_5 and that J_t = L^(t)_(e_1) has the spectrum
{+-i} once and {+-i t} fifteen times. An outside note of 2026-12-03 proposes to read that spectrum as two rotation
rates of an encoded evolution. The record states which parts of that proposal hold exactly, what the readout cannot
see, and which compiled form would only return a programmed number.

Evidence classes: K1 to K13 are **exact** statements about 32 x 32 rational matrices built from
`gororoba_quantum/cd_core.py`. The encoded Hamiltonian, the two compiled forms and the device nuisance law below are
**proposed**; no circuit is compiled, simulated or run, and no hardware job follows from this record without a written
case and the owner's approval ([AGENTS.md](../../../AGENTS.md#hardware-services)).

## Why the signal exists

Notation follows the [scalar-mutation record](../a5-scalar-mutation/README.md). For the imaginary unit e_1 and
y = a + v with v pure,

    e_1 *_t y = a e_1 - B(e_1, v) + t (e_1 v + B(e_1, v)).

The product e_1 e_k is a signed e_(1 xor k), so J_t preserves each plane P_m = <e_(2m), e_(2m+1)>, m = 0 to 15:

- on P_0 = <1, e_1> the parameter t drops out: e_0 -> e_1 and e_1 -> -e_0, since e_1 * 1 = e_1 and
  e_1 * e_1 = -1 in every B_t;
- on P_m, m >= 1, only the antisymmetric part acts: e_(2m) -> t s_m e_(2m+1) and e_(2m+1) -> -t s_m e_(2m), with
  s_m = cd_sign(1, 2m) (`plane_signs`: + + + - + - - + + - - + - + + -).

J_t is therefore skew with J_t^2 = -1 on P_0 and -t^2 on the other fifteen planes (K1, K2), so
H_t = i hbar Omega J_t is Hermitian and U_t(theta) = exp(theta J_t), theta = Omega tau, rotates P_0 by theta and
P_m by t s_m theta. Starting from e_(2m):

| Quantity | Definition | Reference plane P_0 | Ordinary plane P_m |
|---|---|---|---|
| transfer probability | \|<e_(2m+1)\|U e_(2m)>\|^2 | sin^2(theta) | sin^2(t theta) |
| population contrast C_m | P(e_(2m)) - P(e_(2m+1)) | cos(2 theta) | cos(2 t theta) |
| signed quadrature Q_m | P_+ - P_-, on (e_(2m) +- e_(2m+1))/sqrt 2 | sin(2 theta) | s_m sin(2 t theta) |

The reference plane measures theta itself, and an ordinary plane measures t theta: the ratio of the two phases
atan2(Q, C) is t s_m. `k2_evolution` checks the law exactly at the rational rotation exp(i theta) = ((3 + 4i)/5)^4
for t in {1/2, 1, 2, -3, -1, 0}. The exact step is the Euler form: on a plane where J_t = r K with K^2 = -1 the
exponential is cos(r theta) + sin(r theta) K, and the record checks the hypothesis (J_t^2 = -r^2 per plane) and builds
the rotation by r theta as the power w^(4r). Orthogonality, commutation with J_t and the group law hold for that
matrix but would also hold for a wrong sign or scale; the sign and the scale are fixed by the transfer and quadrature
values `validate` compares, and a float test compares the matrix with `scipy.linalg.expm` at all six t
([test](../../../tests/gororoba_quantum/test_a5_spectral_clock.py)). `k3_reference_phase` reads the plane rates
from J_t, so a changed generator changes it.

At the reference phase theta = pi/4 the pair (reference transfer, ordinary transfer) is (1/2, 1/2) in B_1 = A_5 and
(1/2, 1) in B_2 (K3), while the left and right kernels of the zero divisors of nullity 4, 8, 12 and 16 are the same
subspaces in both algebras (K9, `k9_kernels_b2_against_a5`). The kernels cannot separate B_1 from B_2 at any
precision; the ordinary transfer separates them by 1/2.

## What the readout cannot decide

- **Aliases (K4).** One delay reads the phase 2 t theta modulo 2 pi. At theta = pi/4 the pair (C, s_m Q) depends on t
  modulo 4: t = -3 and t = 5 read exactly as t = 1, and t = 3 as t = -1. On the half-integer grid -8 <= t < 8 the
  parameters indistinguishable from t = 1 are {-7, -3, 1, 5} with the delay pi/4, {-7, 1} with pi/8 and pi/4, and
  {1} with pi/16, pi/8 and pi/4: when every delay is an integer multiple of the shortest delay theta_1, that delay
  fixes t modulo pi/theta_1, which is the geometric ladder of the
  [conditional Ramsey note](../../notes/conditional_ramsey_hamiltonian.md). The transfer probability alone
  is even in t and also confuses t with 4 - t at pi/4. Without the declared sign table the pair at pi/4 does not
  separate B_3 from B_1 either, since t = 3 reads as t = -1.
- **The sign of t (K11).** J_(-t) = -C J_t C with C the conjugation, the isomorphism B_t -> B_(-t). In a fixed basis
  the orientation of P_0 is unchanged and that of every ordinary plane is reversed, so the sign of the phase ratio
  is t s_m under the declared sign table. Relabeling e_(2m+1) as -e_(2m+1) reverses it; the clock reads |t|, the
  isomorphism class, and reads the sign only as a statement about the labeling.
- **The rest of the sign table (K7).** A product that differs from A_5 at e_2 e_4 and e_4 e_2 has the same J_t for
  every t. The clock of e_1 reads the row and the column of e_1, 63 of the 1,024 signs, and no other entry.

## What could mimic it, per arm

| Change to the product | Transfer probability | Signed quadrature | Record |
|---|---|---|---|
| t -> t + 4k at pi/4 alone (k integer) | blind | blind | K4 |
| t -> -t | blind | sign of every ordinary plane | K11 |
| e_2 e_4, e_4 e_2 reversed | blind | blind | K7 |
| e_1 e_2, e_2 e_1, e_1 e_3, e_3 e_1 reversed | blind | sign of P_1 alone | K8 (a) |
| e_1 e_2 alone reversed | no unitary clock: J not skew, x^2 - t on P_1 | same | K8 (b) |
| definite twist q1 (7/5, 1/5 on e_2, e_3) | no unitary clock: J not skew, square -7/25 on P_1 | same | K10 |
| indefinite twist qind (-1 on e_10) | no unitary clock: J symmetric on P_5, square +1 | same | K10 |
| t = 0 (commutative product) | ordinary transfer 0 | 0 | K1, K3 |

The two twists fail in different ways. The
[successor design](../a5-scalar-mutation-identifiability/README.md#twist-discrimination-readout) already records that
qind has an isotropic Gram form (Q^2 = I gives trace 32 at every unit) and passes every Gram-pair test. The clock adds
that its left multiplication by e_1 is symmetric on P_5 with eigenvalues +-1: exp(theta J) is hyperbolic there, and no
change of basis makes it a rotation. Skewness of L_(e_1) is a precondition of the clock that the Gram form does not
test. The definite twist q1 also has trace 32 at e_1; its block on P_1 has eigenvalues +-i sqrt 7 / 5, so it becomes a
rotation at rate sqrt 7 / 5 after e_2 is rescaled by sqrt 7 (argued from the block; the record holds the square
-7/25). In the Euclidean encoding of the record neither i J is Hermitian, and a clock for such a product needs a
rescaled basis (q1) or a dilation of a non-unitary evolution (qind), which the record does not design.

## The two compiled forms and the rejection criterion

In the plane basis register qubit 0 carries the plane coordinate and qubits 1 to 4 the plane index m, and
J_t = -i D (x) Y with D = diag(r_m), r_0 = 1, r_m = t s_m (K5). The evolution is one multiplexed rotation of qubit 0
by the angles 2 theta r_m (`k5_angle_tables`, `direct`): 2 theta at m = 0 and +-2 t theta at the other fifteen
values. A compile of that table takes t as an explicit angle. It returns the programmed number and tests the
rotation calibration of the device. **The design is rejected in this form.**

The second form uses the definition of the mutation (K6). With the operators of A_5,

    J_t = ((1 + t)/2) L_(e_1) + ((1 - t)/2) R_(e_1),

L_(e_1) and R_(e_1) commute, R_(e_1) = L_(e_1) on P_0 and R_(e_1) = -L_(e_1) on the other planes, and both have
the spectrum {+-i} with multiplicity 16. Hence

    U_t(theta) = exp(theta (1 + t)/2 L_(e_1)) exp(theta (1 - t)/2 R_(e_1)),

checked exactly for the six t of K2 (`k6_left_right`). Each factor is the evolution of a t-free multiplication
operator with one angle magnitude on all sixteen planes (`left`, `right`). The two angles add on the plane where
e_1 commutes with the basis and subtract on the fifteen where it anticommutes. A reversed right rate on one plane
changes the product for t != 1; at t = 1 the right duration is zero and the control is empty.

**This form still programs t.** The durations (1 + t) theta / 2 and (1 - t) theta / 2 are a linear change of
variables of the pair (theta, t theta), and the phase ratio returns ((1 + t) - (1 - t))/((1 + t) + (1 - t)) = t.
Under the criterion that t enters no programmed control, the second form is rejected with the first. What it keeps
is narrower: the sixteen-entry angle table is replaced by two uniform evolutions, and the readout then tests the
sign pattern of R_(e_1) against L_(e_1).

Limits of the second form, stated before any case:

1. Withholding t from the analysis guards against analyst bias only (item 4 of the successor design). The form
   tests that left and right multiplication by e_1 agree on one plane and are opposite on fifteen: which basis
   units commute with e_1. A unit of the quaternions, or of any Cayley-Dickson algebra, has the same pattern on its
   own basis, so the test separates nothing about A_5 from them.
2. A gain error common to both factors cancels in the phase ratio. A differential gain does not. With relative
   gains 1 + eps_L and 1 + eps_R the two rates are (1 + t)(1 + eps_L)/2 +- (1 - t)(1 + eps_R)/2 and their ratio is

       t_eff = t + (1 - t^2)(eps_L - eps_R) / (2 + (1 + t) eps_L + (1 - t) eps_R),

   exactly (`two_evolution_gain_law`, 54 rational cases), t - (1 - t^2)(eps_R - eps_L)/2 to first order. The shift
   vanishes at t = +-1, where one factor is absent. At t = 0 the ordinary plane, static in the ideal, rotates at
   (eps_L - eps_R)/(2 + eps_L + eps_R) of the reference rate, so the t = 0 arm is a null arm for a constant
   differential gain ([Hardware probes](../../notes/algebra_circuit_rules.md#hardware-probes)). It is no null
   arm for a gain that depends on the sign or the size of the angle: at t = 0 both factors run the same angle
   theta/2, while at t = 2 they run 3 theta/2 and -theta/2, so a direction asymmetry, a nonlinear angle response
   or an additive pulse-edge offset cancels at t = 0 and biases t = 2 (hypothesis; no noise model is evaluated).
3. The mutation test of the same rules holds for the quadrature arm and fails for the transfer arm on the
   orientation mutant (K8 (a)), so a case reads both. Both arms are blind to a mutant away from e_1 (K7).
4. L_(e_1) and R_(e_1) commute and act on the same register qubit, so a transpiler that merges adjacent rotations
   returns the direct table unless a barrier separates the two evolutions (hypothesis until a circuit is compiled).

## A zero divisor as the generator

With u = e_1 + e_10 in place of e_1 the rates stop being a programmed table and become a spectrum (K12).
L^(t)_u is skew with characteristic polynomial x^8 (x^2 + 2)(x^2 + 2 t^2)^7 (x^2 + 4 t^2)^4: the reference plane
<1, u> at rate sqrt 2, the eight kernel directions static (the same subspace for every t != 0), seven planes at
sqrt 2 |t| and four at 2 |t|. For u = e_1 + e_9, of nullity 0, it is (x^2 + 2)(x^2 + 2 t^2)^15. The ratio sqrt 2 of
the two ordinary rates is a property of the sum L_(e_1) + L_(e_10) that neither summand carries.

This is the time-domain form of a failure the [photonic record](../a5-photonic-crosschecks/README.md) derived: both
operands herald with probability 1/2 on every basis input, because ||L_u e_j||^2 = 2 for both. K13 locates the
difference. With w_g the weight of a basis input on the eigenvalue g of G = L_u^T L_u (at t = 1):

| Operand | Basis inputs | Weights at g = 0, 2, 4 | Survival probability under exp(theta L_u) | theta^4 coefficient |
|---|---|---|---|---|
| e_1 + e_9 | all 32 | 0, 1, 0 | cos^2(sqrt 2 theta) | 4/3 |
| e_1 + e_10 | the 16 whose index has the bit of value 4 clear | 0, 1, 0 | cos^2(sqrt 2 theta) | 4/3 |
| e_1 + e_10 | the 16 whose index has the bit of value 4 set | 1/2, 0, 1/2 | cos^4(theta) | 5/3 |

Every input has sum_g g w_g = 2, the herald identity, so the two operands agree through order theta^2 on every
basis input. They differ at order theta^4 on sixteen inputs and at no order on the other sixteen. A basis survey at
one short time, or a herald rate at any shot count, measures the second moment alone; the kernel shows as the static
half of the weight on the sixteen inputs e_j with j xor 11 in the same class, where
(e_j -+ e_(j xor 11))/sqrt 2 are the kernel and the rate-2 vectors. L_(e_1) and L_(e_10) do not commute, so this
evolution is no product of two unit-rate evolutions; its compile (a product formula or a block encoding) and its
error budget are open.

## What would make us abandon the explanation

- **Exact level.** Any falsifier of K1 to K13 in [predictions.md](predictions.md). One occurred, in the control
  clause of K6 at t = 1; the identities of K6 hold at every t. The record would also be withdrawn if `cd_core` changed
  its sign convention, since s_m and the plane pairing follow it.
- **Design level.** As a test of the multiplication
  the e_1 clock is abandoned already: both compiled forms program t. It stands as a calibration-grade readout of a
  programmed encoded spectrum, and a case that uses it as one is abandoned if the t = 0 null arm shows a differential
  gain whose effect on t_eff exceeds the separation the case wants to resolve. A readout that no programmed angle
  supplies has to come from an operand whose spectrum the product creates, the zero divisor above; the
  [echo](#echo-of-four-quarter-turns) reads the same operand inside A_5 at t = 1.
- **Interpretation.** A device run that matched every law above would show that the device executes the programmed
  encoded evolution within a margin. It would not show that a physical system multiplies in A_5 or B_t, and it
  would establish no law of nature: H_t is chosen, not found.

## Verdicts

| # | Statement | Verdict | Evidence in `result.json` |
|---|---|---|---|
| K1 | J_t skew on the planes, rates 1 and t s_m | held at t = 1/2, 1, 2, -3, -1, 0 | `k1_rates`, `plane_signs` |
| K2 | squares -1 and -t^2; transfer, contrast and quadrature laws | held, exact rational rotation | `k2_evolution` |
| K3 | pairs (1/2, 1/2), (1/2, 1), (1/2, 0) at pi/4 for t = 1, 2, 0 | held | `k3_reference_phase` |
| K4 | alias sets {-7, -3, 1, 5}, {-7, 1}, {1} | held | `k4_alias_sets` |
| K5 | direct form: one multiplexed rotation with t as an angle | held | `k5_angle_tables` |
| K6 | left and right evolutions compose to U_t | identities held at all six t; the control clause (a reversed right rate changes the product) failed at t = 1, where the right duration is zero, and held at the other five | `k6_left_right_structure`, `k6_left_right` |
| K7 | a mutant away from e_1 leaves J_t unchanged | held | `k7_far_mutant` |
| K8 | orientation mutant flips the rate of P_1 alone; single flip gives (x^2 + 1)(x^2 + t^2)^14 (x^2 - t) | held | `k8_orientation_mutant`, `k8_single_flip` |
| K9 | kernels of four zero divisors equal in B_2 and A_5 | held | `k9_kernels_b2_against_a5` |
| K10 | q1 and qind give no skew J; squares -7/25 and +1 | held | `k10_twists` |
| K11 | J_(-t) = -C J_t C | held at t = 1/2, 2, -3 | `k11_conjugation` |
| K12 | spectra of L^(t)_u at e_1 + e_10 and e_1 + e_9 | held at t = 1/2, 1, 2, -3 | `k12_generators` |
| K13 | basis weights 16 + 16 at e_1 + e_10, coefficients 4/3 and 5/3 | held | `k13_basis_inputs` |

## Echo of four quarter turns

L_(e_1) and L_(e_10) of A_5 are skew with square -1, so exp((pi/2) L) = L and
C = L_(e_1) L_(e_10) L_(e_1)^T L_(e_10)^T is an echo of four quarter turns with no programmed parameter. Since
L^T = -L, C = (L_(e_1) L_(e_10))^2: +1 on a vector where the two operators commute and -1 where they anticommute.
`quarter_turn_echo` finds C diagonal, +1 on the sixteen basis inputs that carry kernel weight (K13) and -1 on the
other sixteen, against -1 on all 32 for the pair (e_1, e_9). The superposition (e_0 + e_4)/sqrt 2 changes its
relative sign under the first echo and keeps it under the second, at unit contrast and without the theta^4
suppression of the survival readout.

The echo restates K12 and adds no independent fact: (L_(e_1) + L_(e_10))^2 = -2 + {L_(e_1), L_(e_10)}, which is -2
where the two anticommute (rate sqrt 2) and -2 + 2 L_(e_1) L_(e_10), with eigenvalues 0 and -4, where they commute
(the kernel and the rate 2). Three limits follow.

- C equals -Z on the register qubit of the bit of value 4, exactly. A compiler that knows the product replaces the
  four signed permutations by that one gate, and a circuit that hard-codes -Z replays a programmed sign. A case has
  to show that the four operators run unmerged, and no mutation test against a sign-table mutant exists yet.
- The echo is computed at t = 1 alone. For t != +-1 the ordinary planes of L^(t)_(e_1) have square -t^2, a quarter
  turn is no longer the operator, and the identity fails. The echo separates the operand e_1 + e_10 from e_1 + e_9
  inside A_5; it does not separate B_1 from B_2.
- The reading is the commutation eigenvalue of [Hardware probes](../../notes/algebra_circuit_rules.md#hardware-probes)
  in echo form.

## Corrections

predictions.md keeps its bytes; the [review record](../../archive/reviews/a5-spectral-clock/README.md) holds the
findings behind each correction.

- **K6 at t = 1.** K6 lists t = 1 among its values and requires a reversed right rate to change the product. At
  t = 1 the right evolution has zero duration, so the mutant equals the baseline (`mutated_right_differs` is false
  there). The producer compared against t != 1 on the first run; the prediction as written fails at that value.
- **The second compiled form.** The first text of the record said its rates are not programmed. They are, by a
  linear change of variables, and both forms are rejected as tests of the multiplication.
- **Gain law.** The first-order law is replaced by the exact identity `two_evolution_gain_law`, and the null-arm
  claim is narrowed to a constant differential gain.

Two lines of evidence are shared with the earlier records: the convention of `cd_core`, and statement 1 of the
scalar-mutation record for K9, which this producer recomputes on four operands with its own code.

## Replay

    "$PYTHON" -B -W error scripts/a5_spectral_clock.py --check docs/evidence/a5-spectral-clock/result.json
    "$PYTHON" -B -W error scripts/a5_spectral_clock.py --self-test
    "$PYTHON" -B -W error -O scripts/a5_spectral_clock.py --self-test

The record takes 1.9 seconds of wall time and 39 MB on the compute workstation under the pinned interpreter
`ci-py3.14.7` with python-flint 0.9.
