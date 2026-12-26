# Zero-divisor clock of A_5

The [spectral-clock record](../a5-spectral-clock/README.md) rejects the clock of e_1 as a test of the
multiplication, because both of its compiled forms program t, and names the operand e_1 + e_10 as the successor.
[result.json](result.json) is the record of that successor, exact identities with simulated values at theta = 1/4,
with the echo of four quarter turns as a control inside the same record. [predictions.md](predictions.md) states Z1
to Z15 with falsifiers and entered git in a commit of its own (fd3b5107f) before the producer; its bytes are
unchanged since. The record contradicts none of the fifteen. That they held on the first complete run is the
author's statement: git retains the order of the commits and no transcript of the run.

**Evidence class.** The algebra and the product-formula identities are exact (rational arithmetic). The values at
theta = 1/4 are simulated: enclosures in ball arithmetic at 256 bits, with every inequality decided by enclosures.
The encoded evolution is proposed; no circuit is compiled and no device result exists.

Convention: `gororoba_quantum/cd_core.py`; x *_t y = (xy + yx)/2 + t (xy - yx)/2; A = L^(t)_(e_1), B = L^(t)_(e_b),
G = A + B, with b = 10 (e_1 + e_10 is a zero divisor of A_5) or b = 9 (an invertible control). The survival of a
basis input e_j is <e_j, exp(theta G) e_j>^2.

## Why the signal exists

A and B preserve the eight blocks {j, j xor 1, j xor b, j xor 1 xor b} (`blocks`, Z1). On a block without e_0 both
square to -t^2, and they either commute or anticommute (Z2):

| Operand | Blocks with the bit of value 4 set | Other blocks without e_0 | Block of e_0 |
|---|---|---|---|
| e_1 + e_10 | commute (4) | anticommute (3) | anticommute at t = +-1, neither for t^2 != 1 |
| e_1 + e_9 | anticommute (4) | anticommute (3) | the same |

Where they commute, exp(theta G) is a product of two rotations by t theta, and e_4 survives with probability
cos^4(t theta): G^2 (G^2 + 4 t^2) e_4 = 0 with weights 1/2 on the kernel and 1/2 on the rate 2 |t|. Where they
anticommute, G^2 = -2 t^2 and the survival is cos^2(sqrt 2 t theta) (Z3). The two series agree through theta^2 and
differ at theta^4, 5 t^4 / 3 against 4 t^4 / 3 (Z4). The input e_0 satisfies (G^2 + 2) e_0 = 0 for both operands
and every t, so its survival cos^2(sqrt 2 theta) is a reference that carries no t.

## What the readout reduces to

- The e_1 + e_10 arm at e_4 is two commuting rotations by t theta. The contrast is commutation against
  anticommutation on one block, the sign that the [echo](#the-echo-as-a-control) reads there.
- Any pair of anticommuting quaternion units obeys the law of the e_1 + e_9 arm. What belongs to A_5 is which blocks
  commute: the four with the bit of value 4 set, the inputs that carry kernel weight of e_1 + e_10.
- t enters A and B. The record shows that the composed operator has the predicted spectrum of a supplied B_t. It
  recovers no unknown t; that test needs a multiplication operation supplied separately, with its setting hidden
  from the readout.
- Survival is even in t: G^2 is the same matrix at t and -t (Z5).

## Product formula

S_n(theta) = (exp(theta A / 2n) exp(theta B / n) exp(theta A / 2n))^n uses A and B alone.

- On a commuting block S_n is exact at every n (Z6): exponentials of commuting matrices multiply. The record
  checks it at a rational rotation for n = 1, 2, 3 and at theta = 1/4 for n = 1 to 16.
- On an anticommuting block without e_0, with alpha = t theta / n, one step is
  cos^2(alpha) + sin(alpha) cos(alpha) A/t + sin(alpha) B/t (Z7), a rotation by arccos(cos^2(alpha)), so the n-step
  survival is cos^2(n arccos(cos^2(t theta / n))). The step is the identity
  exp(a I/2) exp(a J) exp(a I/2) = cos^2(a) + sin(a) cos(a) I + sin(a) J of two anticommuting units I, J with
  square -1, which holds at every angle; the record checks it at one rational rotation and at theta = 1/4.
- **One step returns no contrast.** At n = 1 the e_1 + e_9 arm has survival cos^4(t theta), the law of the other
  arm (Z8). The whole contrast is an effect of the product-formula order, and its error is the error of the
  e_1 + e_9 arm alone.

At theta = 1/4 (`theta_quarter`):

| t | Ideal contrast | n = 1 | n = 2 | n = 6 | n = 7 | n = 8 (operating) | n = 16 |
|---|---|---|---|---|---|---|---|
| 1 | 0.001206770641 | error 0.001206770641 | 0.000299721020 | 0.000033237468 | 0.000024417784 | 0.000018694081 | 0.000004673039 |
| 2 | 0.015160950983 | error 0.015160950983 | 0.003675588620 | 0.000404664350 | 0.000297213704 | 0.000227509171 | 0.000056849693 |

The budget 0.00030 on the absolute error of the contrast and the operating step count n = 8 were fixed in
predictions.md before the run. The error is below the budget from n = 2 at t = 1, by 2.8e-7, and from n = 7 at
t = 2, by 2.8e-6 (Z10); both margins are thin, so a case would run at n = 8 or above and not at the first admissible
count. The record decides the budget on enclosures at every n from 1 to 16.

**The error decreases for every n.** Let x = |t| theta with 0 < sqrt(2) x <= pi/2 and u = x/n. Since 1 - cos^2(u) = sin^2(u), the step angle is
arccos(cos^2(u)) = 2 arcsin(sin(u)/sqrt(2)) for 0 <= u <= pi/2. Its derivative 2 cos(u)/sqrt(1 + cos^2(u)) decreases, so the angle is concave in u, vanishes at 0
and has slope sqrt(2) there. Hence n arccos(cos^2(x/n)) increases strictly with n to sqrt(2) x, and the survival cos^2 of it decreases strictly to the ideal
cos^2(sqrt(2) x). At theta = 1/4 and t = 1, 2 the hypothesis holds (sqrt(2) x <= 0.71), so the budget met at n = 8 is met at every later n. []


The reference at e_0 is equal for the two operands at every n, theta and t (Z11): a diagonal sign matrix that fixes
e_0 conjugates the block of e_0 of one operand to that of the other (`reference_blocks_conjugate_by_signs`, exact),
so every word in A and B has the same e_0 to e_0 entry. The enclosures at theta = 1/4 agree to 1e-60, a numerical
statement beside the exact one. Its product-formula error at n = 8 is 0.000018694081 at t = 1
and 0.000060745025 at t = 2, within a factor of two of the first-order estimate 3.0e-4 (1 + 3 t^2) / n^2. At t = 1
the block of e_0 is an ordinary anticommuting block, so the reference error equals the contrast error at every n
(checked at each n from 1 to 16).
The budget binds the contrast and not the reference.

### All eight blocks

[predictions-blocks.md](predictions-blocks.md) (Z16 to Z19, commit c0747c6f5, written after the first record and
before the code that builds the other six blocks) extends the comparison of S_n with exp(theta G) to every block of
both operands at theta = 1/4 (`eight_blocks`). All four held.

- On the four commuting blocks of e_1 + e_10 every entry of S_n - exp(theta G) is below 1e-60 at every n from 1 to
  16 (Z16).
- On the three anticommuting blocks of e_1 + e_10 and the seven of e_1 + e_9 every basis input has the survival
  error of the contrast at that n (Z17), so the table above holds for 12 and 28 inputs and not for e_4 alone.
- The largest entry of |S_n - exp(theta G)| on those blocks at n = 8 is 0.000078873919 at t = 1 and 0.000572821157
  at t = 2, a fraction 0.646 and 0.587 of the bound theta^3 |t|^3 / (2 n^2) (Z18).
- On the block of e_0 the two operands agree position by position (Z19). At t = 2 and n = 8 the survival errors of
  e_0, e_1, e_b, e_(1 xor b) are 0.000060745025, 0.000009149256, 0.000175306614 and 0.000099522458, recorded without
  a prediction for the last three.

## The echo as a control

At t = 1, A and B are skew with square -1, so the word A B A^T B^T is the echo of four quarter turns and equals
(A B)^2: +1 where the two commute and -1 where they anticommute (`echo`). It reads the commutation pattern of the
table above at unit contrast. It is an evolution at t = +-1 alone: at t = 2 the word is +-t^4 on every block
without e_0 and is not orthogonal (Z15), so B_1 and B_2 share no echo protocol and the echo measures no t.

| Control | Change of the table | Probe e_4 | Reference e_0 | Echo at t = 1 |
|---|---|---|---|---|
| plane of e_4 (Z12) | e_1 e_4, e_4 e_1, e_1 e_5, e_5 e_1 reversed | laws exchanged, contrast changes sign exactly at every n | unchanged | not recorded |
| plane of e_2 (Z13) | e_1 e_2, e_2 e_1, e_1 e_3, e_3 e_1 reversed | unchanged | unchanged | sign reversed on the four inputs of the block of e_2, nowhere else |
| far (Z14) | e_2 e_4, e_4 e_2 reversed | A and B unchanged | | |

A mutant reverses one plane of L_(e_1) in both orders, which keeps the operator skew (`skew`, every table); a
one-sided reversal gives a non-skew operator and no evolution. `reversed_products` lists the entries each table
reverses. The exact statements behind Z12 and Z13 are the relation and the squares on the probe block and the
equality of the probe and reference blocks with those of `cd_core`; the values at theta = 1/4 sample them.
Reading "single-plane echo mutation" as this two-sided reversal is an
interpretation of this record. The probe at e_4 is blind to a mutation outside its block (Z13), which the echo over
all inputs detects.

## What would make us abandon the explanation

- **Exact level.** Any falsifier of Z1 to Z19; none occurred. The record would be withdrawn if `cd_core` changed
  its sign convention.
- **Design level.** The readout is abandoned as a test of an unknown multiplication for the reason stated above: t
  is supplied. As a check that a composed operator has the spectrum of a supplied B_t it is abandoned for a device
  whose error on the contrast at the chosen n exceeds 0.00030, since the contrast at t = 1 is 0.0012.
- **Interpretation.** A device run that matched every value would show that the device executes the programmed
  composition within a margin. It would not show that a physical system multiplies in A_5.

## Open

- No circuit: the block encoding or the rotations that realize exp(phi A) and exp(phi B), their gate counts and
  their noise are not derived.
- The reference error has no closed form for t^2 != 1; the estimate is first order.
- A readout with the setting of the multiplication hidden from the analysis is not designed.

## Replay

    "$PYTHON" -B -W error scripts/a5_zero_divisor_clock.py --check docs/evidence/a5-zero-divisor-clock/result.json
    "$PYTHON" -B -W error scripts/a5_zero_divisor_clock.py --self-test

`--check` recomputes the record and compares bytes (1.6 s, 38 MB under ci-py3.14.7 with python-flint 0.9).
`--self-test` runs twelve controls (2.1 s): eight pair a property on the
record's input with a mutant table, operand, parameter or step count on which it fails, and four feed `validate` a
tampered record. Gates
`core-a5-zero-divisor-clock` and `core-a5-zero-divisor-clock-self-test`.
