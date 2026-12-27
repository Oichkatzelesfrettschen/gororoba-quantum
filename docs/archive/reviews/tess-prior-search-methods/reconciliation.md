# Review of the record of prior search methods

The change adds `docs/evidence/tess-tglc-star-model/prior-search-methods.md` with its pointer in the directory
README, and corrects one sentence of record 25 in `background-box-size/RESULT.md`. The brief gave each reader five
claims with their falsifiers (source statements match their sources; licenses and Python limits match the packages;
each proposed use is a deduction with a test that can fail and agrees with the linked records; the arithmetic; no
private string) and four lenses (derivation, mathematics, the weakest refuting test, what is missing).

## First reader: agy on Helium at medium effort

Read at `47c380012`. The run reported a change of the checkout's configuration, which its own check identified as
branch tracking entries written by the push of the second commit; no tracked file changed.

| # | Finding | Severity | Disposition |
|---|---|---|---|
| 1 | The refuting test of the staged search invokes the Poisson model of noise peaks for the recovery of sources, which that model does not predict | fix first | survives; fixed: the loss of sources is binomial in the per-segment probability of clearing the floor, and the Poisson model sets the count of noise clusters |
| 2 | The veto paragraph proposes the agreement rule as untested and reads the score share as a weight, while the fourth and fifth segment reads already measure both | fix | survives; fixed: the paragraph cites the measured rates of the fourth read and the separation of the fifth, and lists what the published vetting adds beyond them |
| 3 | The maximum-likelihood paper's forward model is its section III.1, and its remark on slow objects is a surmise in section IV.1 about low velocity | fix | survives; fixed |
| 4 | Eq. 1 of the multi-year paper is a squared distance | fix | survives; fixed |
| 5 | Both papers number sections in Roman numerals | note | survives; fixed |
| 6 | ADAM Core carries BSD 3-Clause modules derived from THOR | note | survives; the table and the linking paragraph say so |
| 7 | Table 3 of Stetzler et al. gives lower bounds and an error on the depth loss | note | survives; fixed |
| 8 | Segment sums add in the numerator of the score, not in the normalized score | note | survives; fixed |
| a | Weakest deduction: the staged search scales S/N by equal independent bins and ignores the ramp segment | lens | accepted: the paragraph states equal weights and the weaker segment |
| b | The template-bank counts assume a flat metric and smooth overlaps | lens | accepted: stated as a limit of the proposed use |
| c | Weakest test: two Lambert solvers agree trivially on one wide arc | lens | accepted: the test asks for bodies that span eccentricity and inclination, with the spacecraft's state |
| d | Missing: the clipping rounds of the scattered-light model, clipping on the card, local against analytic normalization | lens | accepted: the first two are added as source statements; the third is the local S/N of Han et al., now named |

The reader confirmed the other source statements of Han et al., Messenger et al., Lawler et al. and the packages, the
package versions, licenses and Python limits, the arithmetic, and the absence of private strings.

## Second reader: a free OpenCode seat on the resolved head

Read at `580a4a083` with the first reader's dispositions in the brief. The two seats of the free pair refused
(free usage limit reached), and the fallback seat of the pair's order, a free row of the Go plan at high effort,
returned the report. It found no new defect, confirmed the eight fixes, the source statements, the arithmetic of the
corrected sentence of record 25 (1 - sqrt(1 - 0.20) = 0.106, 1 - sqrt(1 - 0.23) = 0.123) and the absence of private
strings.

| # | Finding | Disposition |
|---|---|---|
| a | The binomial loss assumes independent segments of equal weight and ignores the ramp segment | accepted: stated in the paragraph |
| b | One squared-distance bound sets spacing only where the metric is flat; elsewhere spacing follows the measured loss | accepted: the proposed use measures the loss between neighboring tracks, and the limit is stated |
| c | Two solvers that agree on one wide arc leave short-arc linking untested | already applied after the first reader |
| d | Missing: the injection test and the pointing jitter of the maximum-likelihood paper | accepted: added as a source statement under completeness |
