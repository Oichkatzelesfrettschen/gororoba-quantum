# Kingston matched phase retention

One static job tests whether changing the readout basis recovers the
relative sign of each Gram block on the device. Every comparison uses
equal prior odds within a known pair. Aer can predict the ideal signs
and model separate errors. It cannot observe the device's concurrent
gate histories, assignment errors or the isolated and packed contrast.

## Acquisition and controls

The [dry record](record.json) and [contract](case_meta.json) select
ibm_kingston on the default Open Plan. The 57 circuits receive 8,192
shots each at a 20 microsecond repetition delay. The 56 packed circuits
use eight disjoint four-wire replicas. One more circuit runs the first
rotated member alone on replica zero. The total is 466,944 circuit shots
and 3,678,208 four-bit observations. Preserve every register in stored
order. Circuit index gives identity, without a timing assumption.

* Sixteen rotated measurements cover eight opposite phases and both
  implementations of each of eight ideal states. Sixteen computational
  measurements supply every four-bit word. For a real coefficient the
  computational ZZ product already supplies the Z substitution. Eight
  additional YZ circuits supply that control for imaginary coefficients.
  Sixteen assignment circuits prepare every four-bit word.
  Each row estimates the joint preparation and measurement response.
  Compare the mask-5 product with its prepared sign. A reversal on
  mixed inputs can coexist with healthy all-zero and all-one marginals.
  The response includes preparation error and cannot identify a pure
  readout channel. Stored halves and lag products remain exploratory.
* The [phase derivation](../../../docs/evidence/gram-phase-pairs/README.md)
  gives U = A†B = λP. Selector wire 2 times data wire 0 uses mask 5.
  Real λ gives Z times P with sign λ. Imaginary λ gives Y times P
  with sign −Im λ. Replacing P by Z predicts zero. Reversing B at
  fixed A reverses the sign. Multiplying both by Z preserves U.
* The anchor is the aligned b = −i, d = +1 implementation. The isolated
  circuit copies the compiled packed replica before fusion. Contrast the
  signed products on the same wires. This single anchor measures a
  context difference. Drift and order remain possible explanations.
  The assignment controls run packed. They cannot isolate readout drift
  in the isolated arm.

## Estimands and decisions

For each placement and block write N = 8192, S for the sign-corrected
product sum and Z for its control sum. For each pair let x and y be its
two computational histograms. The correct rotated count is
R = N + (S₁ + S₂)/2. The computational oracle has count
B = Σ max(xᵢ,yᵢ). Both denominators equal 2N. Every deterministic
decoder chooses one label for each word. The maximum in each bin attains
the optimum. Randomization is a convex combination. The circuit label,
other replicas and the shot index remain hidden from the classifier.

The primary claim requires every signed mean positive, every absolute
control mean at most 0.15, and every pair gain positive. The
[analyzer](../../../scripts/gram_retention_check.py) reports four outcomes.

1. **Void** takes precedence. Require the complete bound archive, all
   eight placements, stable calibration during each circuit and every
   measured assignment contrast at least 0.80 (6,554 counts). A file or
   contract error stops the reader and voids interpretation. Retain all
   observations and diagnose the failure. Never prune or retry.
2. **Support** requires S/N > 0.05 and |Z|/N ≤ 0.10 for every block,
   and (R − B)/(2N) > 1/16 for all 64 site-pairs.
3. **Refuted** requires at least one S/N < −0.05, |Z|/N > 0.20 or
   (R − B)/(2N) < −1/16 on valid data.
4. **Unresolved** covers remaining valid outcomes. A small effect or
   imprecise contrast retains its measured value.

## Simultaneous uncertainty and sensitivity

Use bounded independent shots within each circuit, allowing arbitrary
dependence between sites and between tests. For a bounded [0,1] mean
the two-sided Hoeffding tail is at most 2 exp(−2 N ε²). Rescale signed
observations by (1 + value)/2. The 577 means comprise eight sites times
16 products, 16 controls, 16 common counts, 16 preparation parity means and eight assignment
probabilities, plus one isolated product. Use ε = 1/40, giving signed
radius 0.05. Assignment contrasts have radius 0.05. The health cut uses
the observed contrast as an operational screen.

For the computational oracle use ε = 3/80 on all 65,536 subsets of the
16 words in each of 128 histograms. The union bound

    2 × 577 × exp(−2N/1600) + 2 × 128 × 65536 × exp(−18N/6400)

is below 0.05. A maximum changes by at most the largest uniform error.
The gain radius is 1/40 + 3/80 = 1/16. This covers data-dependent
selection of a computational decoder. It gives simultaneous unconditional
coverage for this family under the shot model. Conditioning on health can change coverage. Calibration drift or
serial dependence limits the population interpretation. The physical
replications share an execution window.

For a computational decoder choosing the first label on set A, the
accuracy is (1 + p(A) − q(A))/2. Taking the maximum gives
(1 + TV(p,q))/2. The oracle therefore estimates the information
available to any decoder of a single computational word. The two
class errors each receive weight one half. The total union bound
evaluates to 0.042867 rounded up.

A narrower interpretation survives serial dependence. Within each
arm let X_t be a bounded observation in actual acquisition order.
Let m_t be its conditional expectation given its past. Conditional
on that past, Hoeffding's lemma bounds the exponential moment of
λ(X_t − m_t) by exp(λ²/8) for observations in [0,1]. Iteration and
λ = 4ε give the same upper tail for the average of X_t − m_t.
Apply the argument to the negative deviation and to every fixed
subset indicator. The targets become path-dependent average
conditional laws for the acquired sequences. The bounds on totals
survive permutation of stored shots. They describe neither a
stationary channel nor transfer to a future execution. A fixed
sample size and complete retention remain essential. Health selection
still precludes a conditional guarantee among passing jobs.

A sufficient design alternative has all signed means above 0.10, all
absolute control means at most 0.05, gains above 1/8 and assignment
contrasts at least 0.85. On the covered event these margins imply
support given intact custody and stable calibration. They give a
conditional design calculation under stated assumptions. Hardware
validity remains empirical.

## Competing explanations

The common count C = (W5 + W9)/2 uses computational words. At each
aligned imaginary phase define D = C(d+) − C(d−). The historical b = −i
direction predicts D > 0. Sum over sites and divide by 8N. A positive
contrast above 0.10 resolves the direction. A difference D(−i) − D(+i)
above 0.20 after normalization resolves a phase-dependent contrast.
The interaction coefficient for b = +i coded positive is the negative
of this normalized difference divided by four. These conservative radii
add individual bounds without assuming independent placements. Equal negative thresholds resolve the reverse directions. Smaller
contrasts remain descriptive. A common final-state channel predicts
equal population outputs at fixed U. A difference challenges that
model. It does not identify which gates, compilation or drift cause it.

The packed minus isolated product has radius 0.10. Absolute difference
above 0.10 resolves a context difference. A smaller value leaves the
context question open. The ideal eight-ray 9/16 bound concerns a
different single-copy task. Its general measurement remains unimplemented
on hardware. The integer results in gororoba-math,
`lean/GororobaMath/KernelMap/GramRetention.lean`, commit
`7b8ebca911ed64aad13feed1167cfc4ac510e041`, SHA-256
`a714cd82de02a349f24af8729dd1aceadfd0180fff3721f720939f992d8efdf9`,
cover the word oracle, interval separation, interaction and two-coordinate
dual identity. The concentration argument and physical assumptions stand separately.

## Gate and budget

The plan excludes the known corner, the prior failed wire 124 and the
three dead readouts of the planning snapshot. Fresh calibration may
change layouts. Require exactly eight replicas, minimum score 0.80,
every selected readout error at most 0.04 and passing compiled laws and
wire order. Require modeled minimum assignment 0.90, minimum product
0.50, maximum absolute control 0.10 and minimum gain 0.20. The planning
model gives 0.94031, 0.91553, 0.03149 and 0.45056 respectively.
The modeled screen uses rounded simulated frequencies only when they
identify unique integer counts. It provides planning evidence alone.

The [historical pricing comparison](../2026-11-29T063605.864320Z/CASE.md)
motivates a factor of 1.36. The estimate adds two seconds to N times the
sum of delays and compiled duration bounds at four ns per tick.
The model gives 12.478288896 seconds. Require 1.36 times the model within
18 expected seconds. Cap this single job and total at 20 seconds. Reserve
20 seconds from 344 remaining at planning. The free
[ANU draw](../../../docs/evidence/anu_qrng/draw-2026-12-14T042233Z.json)
assigns indices 0 and 1 to compiler and simulator respectively.

Use three workers and one native thread per worker. Reproduce planning
from gororoba_quantum with the pinned provider interpreter.

```sh
"$PYTHON" live_run.py --out ../results/live --groups pathion_gram_retention --backends ibm_kingston --shots 8192 --rep-delay 0.00002 --max-execution-seconds 20 --max-total-execution-seconds 20 --reserve-seconds 20 --min-remaining-seconds 20 --exclude-qubits ibm_kingston:0-4,16,113,121,124,146 --replica-floor 0.5 --max-replicas 8 --isolated-reference --seeds 1 --simulation-threads 3 --seed-transpiler qrng:docs/evidence/anu_qrng/draw-2026-12-14T042233Z.json#0 --seed-simulator qrng:docs/evidence/anu_qrng/draw-2026-12-14T042233Z.json#1
```

From the repository root, check the plan and later read the bound run.

```sh
case_dir=results/live/2026-12-14T042517.940281Z
"$PYTHON" scripts/gram_retention_check.py "$case_dir" --plan
"$PYTHON" scripts/gram_retention_check.py "$case_dir" --report "$RUN"
```

## Approval

The owner approves the case at 60ce24d47.

> Approve one guarded attempt after review, green checks and merge. Stop on any failed gate or uncertain send.

The approved wrapper uses one attempt, the contract command and the planning flags.
Stop on any failed gate, changed binding or uncertain send. Recover only
the matching job and preserve the raw archive before analysis.
