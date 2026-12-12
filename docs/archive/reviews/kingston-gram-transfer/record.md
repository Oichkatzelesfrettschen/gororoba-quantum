# Kingston Gram transfer review

The T3 review covers calibration, shot allocation and hardware admission.
The common brief supplies the [case](../../../../results/live/2026-12-12T184146.637291Z/CASE.md),
the initial guard and the circuit change at `8c0cd163e`. It asks each reader to attack
the interpretation, coefficients, controls, join, pricing and stop rules with a counterexample
and a cheap test. The acting review checks the proposed repairs against the runner and the
retained November job. The independent reports address the original proposal.

## Coefficients and scope

Write the signed block as M = [[a,tb],[tc,d]], where a,b,c,d take signs and t takes
±1 or ±i. The off-diagonal element z of M* M / 4 equals (abt + cd conjugate(t))/4.
The two terms share a real or imaginary axis. Each contributes magnitude 1/4.
Cancellation gives zero and reinforcement gives magnitude 1/2. The diagonal entries
equal 1/2, so the eigenvalues are 1/2 ± |z|. Half the sum of their squares gives
1/4 + |z|². The moment test enumerates four instances per endpoint per phase family.
A general unit-modulus block can sit at the midpoint. The matrix with first row (1,1)
and second row (1,i) has |z|² = 1/8 and falls outside the signed library.

## Findings

| Reader | Finding and disposition |
|---|---|
| Acting review | Accept strict ties, raw unfiltered comparisons, per-wire controls and explicit pre-send verification. The raw check reproduces all 240 second-moment counts from November 29. |
| GLM 5.4 | Accept isolation binding, planning-state restriction and scaled charge check. The ideal oracle raises on failure. The runner slices each replica before calling the group summary. The requested delay overrides the backend default. |
| GLM 4.7 Flash | The overhead term estimates lock time. Queue time lies outside the model. Each pattern runs on every placement. The case admits overlap with old sites and measures a joint placement and calibration outcome. |
| Muse Ember | Accept the register permutation counterexample. The guard checks ordered joins. The wrapper binds shots and archive. The isolation tolerance motivates the retained exposure. The assignment pair screens faults and leaves raw probabilities intact. |
| DeepSeek | Accept the coefficient challenge, scaled price, score and receipt checks. Keep the control as a screen. The one-job decision measures raw classification under the observed errors. |
| SubQ Savant | Accept the unit-modulus counterexample and receipt check. The planner adds a uniquely named isolated member to the 34 logical circuits. Each assignment circuit occupies 15 replicas in the dry plan. The ordered manifest describes the submission and gives no wall-clock ordering guarantee. The case checker returns a list of violations. |
| Grok 4.7 | Accept explicit isolation, pricing and receipt checks. The fixed case path supplies the reference and RUN supplies a distinct fresh plan. The 35th member has the isolated suffix. The runner verifies calibration and normalizes distributions. The full policy comparison covers suppression and the per-job ceiling. |
| Sonnet 5.5 high | Accept the library restriction and the distinction between classification and amplitude. The first moment uses a separate circuit. A passive relaxation model alone cannot predict the assignment of a reset device. The assignment screen measures the contrast. |

## Decision limits

A pass keeps the library eligible under the stated packing policy. A signal miss with
correct labels fails the engineering criterion and preserves the classification result.
A void acquisition leaves eligibility unresolved. The 16 margins and health thresholds
form a fixed decision rule without a calibrated familywise error rate. A marginal
assignment screen cannot isolate correlated errors. The controls run in their own
circuits and the isolated repeat covers only one pattern. The execution ceiling and
combined ceiling refer to the same job. The reserve stays outside the charge.

## Dependence diagnostic

For each second moment let K count selector-zero registers in a shot across m placements.
The difference between the sample variance of K and the sum of the m individual sample
variances equals twice the sum of pair covariances. Divide by m(m−1) for the mean
pair covariance. The [reader](../../../../gororoba_quantum/gram_transfer.py) uses integer
cross-products. Its fixture holds the marginals fixed and produces −1/3, 0 and +1/3.
On the [retained run](../../../../results/live/2026-11-29T165013.404827Z/collect.json)
the 16 descriptive values span −0.000267 to +0.000451. Positive and negative terms can
cancel. This diagnostic changes neither eligibility nor the decision thresholds.
