# Which transit ranks survive a change of survey?

## Predictions before the first run

The results of the [strap study](strap-or-scatter-results.md) and the
[common shift check](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1628)
were already known. The far square is a retrospective noise check only.
The following tests concern constructed surveys and artificial transits.

1. With reversed survey coverage, the selection model should reverse the naive
   host ordering and lower the expected Brier loss for detections in the new survey.
2. At 5 percent empirical false positives in a held-out synthetic panel,
   the combined score should recover more injected transits than a flat white
   search, a feature prior with white noise, or whitening alone. A tie fails.
   Also report the actual error rates using thresholds frozen on a separate panel.
3. Whitening should lower the false alarms from shared column excursions at the
   white search's frozen numerical threshold. A wrong phase should score lower
   on average for injections. A signal confined to the nuisance space must vanish.

Use disjoint survey, calibration and test identities. Each search takes the
maximum over eight phases at one fixed period. Retain failures. No adjustment
on test labels and no inference of occurrence in real stars.

Before running the additional crowding test, predict that a comparison
aperture receiving 75 percent of the target dip will lower recovery at the
clean whitening threshold. This arm deliberately violates the noise model.

After the ranking run, before a second implementation check, predict that
a full 96-dimensional whitening and a rotation of the three nuisance columns
agree with the separable weights to 1e-9, that the opposite sign misses the
correct phase of a noiseless deficit, and that a constant template is rejected.
A fully missing epoch should have unit likelihood factor under a missed event.

## What the ranking measures

[Giorgi v2](https://www.preprints.org/manuscript/202612.2884) ranks stars across
Kepler and K2 by pooled evidence. His [analysis](https://github.com/federicogiorgi/exoplanets3)
already accounts for detectability, including geometry and recovery. Enrichment
of detected hosts does not establish a true occurrence ratio. The nine TESS
candidates still require vetting. Keep TIC 233236594 as a frozen ambiguous
gap and detector example, outside training. No candidate is scored here.

This extension asks whether selection and instrument noise change the order
of a synthetic follow-up queue. The two feature bins stand for neighborhoods,
with a shared fixed Beta(2,8) prior on the probability x of one planet.
Detection probability is x times selection. A miss contributes 1 minus that
product, including the possibility of an unseen planet. Counts are constructed
expectations, with no false positives in the source survey. Geometry is 0.1.
Source window probabilities are 0.2 and 1, conditional recoveries 0.5 and 0.9.
The new windows are 1 and 0.8. A detection forecast also multiplies by recovery
on calibration injections. Search odds use the probability of a covered transit
before looking at its pixels to avoid charging the search twice for a miss.
The expected Brier loss uses the assumed population and calibration recovery,
not independently measured probabilities. The naive forecast treats catalog
frequencies as occurrence. Conditional independent missed epochs contribute
the product of their miss probabilities. Correlated gaps need a joint window.

Write deficits as positive. Inject a repeating trapezoid into three simulated
pixel streams before any projection. The covariance separates into time and
pixel factors. The temporal precision removes a constant in each pixel.
Equivalently, whiten the template and data and project away the whitened
nuisance columns. Take their inner product divided by the remaining template
norm. Squared norm is the information for amplitude. The observation map
annihilates every nuisance signal, including a constant template. A prior
cannot reconstruct that kernel. A signed score retains phase information
that squaring would lose. See [sky transfer](sky-transfer/RESULT.md) and
[survey response](survey-response/RESULT.md) for related moving-track controls.

## Synthetic results and limits

The controls were fixed in d62f96f0f9fd and d5185fdbc0b2. The independent
projection tests followed in a904fa94889a. The source rates 0.005 and 0.0072
reverse under selection adjustment to posterior means 0.4590 and 0.0815.
With calibration recovery 0.57837, expected Brier loss falls from 0.016301
to 0.015888. This is a deliberately confounded counterexample.

The search adds prior log odds to the maximum standardized score. This
heuristic is uncalibrated as a posterior. Each panel pairs 4096 empty scenes
with injected copies, with identical noise between methods. Recovery weights
use the planted occurrence times coverage. Empty scenes have equal group
weights. The fixed-rate diagnostic uses 205 of 4096 empty test scenes
(5.005 percent), separate from the frozen calibration threshold.

| Search | Frozen false positive | Frozen recovery | Fixed-rate recovery | Frozen with contamination |
|---|---:|---:|---:|---:|
| White, flat | .05273 | .19630 | .19012 | .19630 |
| White, features | .05444 | .26253 | .24395 | .26253 |
| Detector only | .05103 | .56377 | .55971 | .14671 |
| Combined | .05249 | .60784 | .60047 | .21260 |
| Detector and naive frequency | .04712 | .49011 | .49749 | .10331 |
| Naive frequency with exposure (exploratory, 2026-12-30) | .04883 | .53678 | .53960 | .13247 |
| Combined, calibrated prior (exploratory, 2026-12-30) | .05225 | .62663 | .62218 | .20049 |

The registered naive arm ranks by catalog frequency alone, which ignores
source selection and the new survey's exposure. The exploratory row restores
exposure: at the fixed rate it recovers .53960 against .49749, and .55971 for
the detector alone, so exposure accounts for about two thirds of the
registered arm's deficit to the detector.

The registered combined arm adds the prior log odds to the score z at unit
weight. For a unit-variance Gaussian score of mean mu under a transit, the log
likelihood ratio is mu z - mu^2/2, so the posterior log odds rank as
z + (log odds)/mu, and unit weight overweights the prior by mu. Here mu is the
mean depth 1.8 times the whitened signal norm 1.468, or 2.643. The calibrated
row divides the log odds by that mu, which is fixed by the constructed law and
fitted to nothing. It ignores the depth spread and the eight-phase maximum, so
it is still not a posterior.

True and opposite phases average 2.634 and -0.508 under whitening. At the
white cutoff 6.345, 216 empty scenes pass the white search and zero pass
the whitened search. This meets the third prediction's false-alarm clause on
scale alone: under the constructed covariance a white score has standard
deviation 2.61 to 2.69 across phases against 1 for a whitened score (checked
2026-12-30), so the zero count is no evidence about whitening. The scales
differ, so this shared cutoff measures no ranking gain. The fixed-rate comparison does, by .04076 for the
combined arm over the detector, and so do the frozen thresholds of each arm, by .04407 at .05249 against .05103
false positives. A comparison pixel receiving 75 percent of the signal
breaks the assumed spatial pattern. Combined recovery then falls below the
white feature search at their frozen thresholds. All implementation checks pass.

The deterministic quadrature panels have disjoint row ranges. The four ID
namespaces represent two source groups, calibration and test. ID disjointness
checks the design only. Detector and time labels index separate simulated
panels with the same known covariance law. This cannot test transfer to a
different noise law or audit real sky aliases. The phases share data and the
quadrature points are dependent. No binomial confidence or survey-wide
false-alarm claim follows. On the retained far square the smallest post-gap
scale is 3.834 and the median quiet scale 1.016. These are moving-track
residuals, unsuitable as stellar transit labels.

## Replay

From the repository root in Bash, set PYTHON to the interpreter with NumPy
and SciPy. The deterministic Sobol rule uses no scrambling. Keep assertions
enabled. The two small numerical loops cover two groups and seven scores.
The run uses one thread, less than 256 MiB of numerical arrays and a 20 s limit.

~~~sh
cd docs/evidence/tess-tglc-star-model
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
awk '/^~~~python/{p=1;next} p && /^~~~/{exit} p' censored-ranking.md | timeout 20 "$PYTHON" -B -
~~~

~~~python
import hashlib
from pathlib import Path
import numpy as np
from scipy.special import ndtri, softmax
from scipy.stats import qmc

# Midpoint quadrature over a shared Beta(2,8) group distribution.
x = (np.arange(4096) + .5) / 4096
def posterior(n, hits, selection):
    z = x * selection
    return softmax(np.log(x) + 7*np.log1p(-x) + hits*np.log(z)
                   + (n-hits)*np.log1p(-z)) @ x

# Historical and deployment surveys, two feature bins.
sel = .1 * np.array([.2, 1.]) * np.array([.5, .9])
counts = [50, 72]
occ = np.array([posterior(10000, h, s) for h, s in zip(counts, sel)])
raw = np.array(counts) / 10000
truth = np.array([.5, .08])
print("source rates, posterior", raw, occ)
assert raw[0] < raw[1] and occ[0] > occ[1]

# Three pixel columns: target, PSF wing and comparison. Unit independent
# pixel noise plus a shared term. All components have AR(1) correlation.
t = np.arange(32)
dip = np.array([1., .45, 0., 0., 0., 0., 0., .45])
box = dip[(t[None,:] - np.arange(8)[:,None]) % 8]
psf = np.array([1., .35, 0.])
K = .45 ** abs(t[:,None] - t)
C = np.eye(3) + 3*np.ones((3,3))
L = np.linalg.cholesky(K)
M = np.linalg.cholesky(C)
def weights(K, C):
    B = np.linalg.inv(K)
    u = B.sum(0)
    P = B - np.outer(u,u)/u.sum()
    w = (box @ P)[:,:,None] * (psf @ np.linalg.inv(C))
    a = w.reshape(8,-1)
    norm = np.sqrt(((a @ np.kron(K,C))*a).sum(1))
    return (a/norm[:,None]).T

white = weights(np.eye(32), np.eye(3))
gls = weights(K,C)
assert np.max(abs(np.tile([1.,-2.,4.],32) @ gls)) < 1e-10
# Deterministic quadrature. No stochastic scrambling or fitted covariance.
grid = qmc.Sobol(99, scramble=False).random_base2(14)
def panel(rows):
    noise = L @ ndtri(rows[:,:96]).reshape(-1,32,3) @ M.T
    phase = (8*rows[:,96]).astype(int)
    group = (rows[:,97] > .5).astype(int)
    signal = (1.3 + rows[:,98,None,None]) * box[phase,:,None]
    def score(pixel, w):
        return pixel.reshape(-1,96) @ w
    return group, phase, [(score(noise,w), score(noise + signal*psf,w),
                            score(noise + signal*[1.,.35,.75],w))
                           for w in (white,gls)]

# Attributes are synthetic. No sky or detector identity enters a score.
ids = [dict(camera={i}, ccd={i}, sector={i}, column={100*i,100*i+1,100*i+2},
            block={i}, sky=set(range(i*10000,i*10000+4096))) for i in (1,2,3,4)]
assert all(a[k].isdisjoint(b[k]) for i,a in enumerate(ids) for b in ids[i+1:] for k in a)
cal = panel(grid[4096:8192])
test = panel(grid[8192:12288])
def cut(a):
    return np.sort(a)[-206]  # strict exceedance gives 205/4096
def peak(a):
    return a.max(1)
z0, z1, _ = cal[2][1]
recovery = (peak(z1) > cut(peak(z0))).mean()
exposure = .1 * np.array([1.,.8])
print("cal recovery", recovery)
for rate in (raw, occ):
    p = rate*exposure*recovery
    q = truth*exposure*recovery
    print("expected Brier", np.mean(q*(1-q)+(q-p)**2))

# Rank by a plug-in log odds plus a unit-amplitude profile score.
def rank(data, model, prior, arm):
    p = prior[data[0]]
    return peak(data[2][model][arm]) + np.log(p/(1-p))
flat = np.full(2,.5)
prior = occ*exposure
def power(hit):
    # Equal group sizes, conditional weighting by true transiting rate.
    return np.average(hit,weights=(truth*exposure)[test[0]])
# Exploratory (2026-12-30): mu is the mean whitened signal norm at the true
# phase; the log likelihood ratio mu*z - mu*mu/2 puts the log odds on the
# z scale as log odds / mu.
mu = 1.8*((box[0,:,None]*psf).ravel() @ gls[:,0])
odds = np.log(prior/(1-prior))
calibrated = 1/(1+np.exp(-odds/mu))
# Exploratory (2026-12-30): the naive frequency with new-survey exposure.
for name,m,p in (("flat",0,flat),("feature",0,prior),("detector",1,flat),
                 ("combined",1,prior),("naive",1,raw),
                 ("naive, exposure",1,raw*exposure),("calibrated",1,calibrated)):
    threshold = cut(rank(cal,m,p,0))
    null, inj, dirty = (rank(test,m,p,i) for i in range(3))
    print(name, np.round([threshold,(null>threshold).mean(),power(inj>threshold),
                          power(inj>cut(null)),power(dirty>threshold)],5))
print("norm and mu",mu/1.8,mu)
sd = np.sqrt((white*(np.kron(K,C) @ white)).sum(0))
print("white score deviation per phase",sd.min(),sd.max())
a, b, _ = test[2][1]
j = np.arange(len(b))
print("phase and opposite", b[j,test[1]].mean(), b[j,(test[1]+4)%8].mean())
limit = cut(peak(cal[2][0][0]))
print("same cutoff counts", (peak(test[2][0][0])>limit).sum(),(peak(a)>limit).sum())

# Retrospective far square, no fitted planet or synthetic injection.
path = Path("strap-or-scatter/remedies-far1.npz")
assert hashlib.sha256(path.read_bytes()).hexdigest() == "8fe324f8b71b1e57434a57f113c974fb220af800f3629780adc5aac495eb3cff"
with np.load(path) as data:
    start = np.argmax(np.diff(data["time"]))+1
    A,V = data["tables"][1:85,0,0,start:start+50].T
assert A.shape == (50,84) and np.isfinite(A).all() and (V>0).all() and np.isfinite(V).all()
z = abs(A-np.median(A,axis=1,keepdims=True))/np.sqrt(V)
print("far",np.median(z[:10],axis=1).min()/.67448975,
      np.median(np.median(z[20:],axis=1))/.67448975)
# Separate dense implementation on the same covariance.
W = np.linalg.inv(np.linalg.cholesky(np.kron(K,C)))
X = np.tile(np.eye(3),(32,1))
U = np.linalg.qr(np.array([[1.,2,1],[0,1,3],[4,0,1]]))[0]
def dense(S, H):
    D = W @ H
    R = np.eye(96) - D @ np.linalg.pinv(D)
    h = R @ W @ S
    norm = np.linalg.norm(h,axis=0)
    if np.any(norm < 1e-10):
        raise ValueError("unobservable template")
    return W.T @ h / norm
S = (box[:,:,None]*psf).reshape(8,96).T
for H in (X, X@U):
    np.testing.assert_allclose(dense(S,H),gls,atol=1e-9,rtol=0)
try:
    dense(X,X)
except ValueError:
    pass
else:
    raise AssertionError("accepted constant template")
assert (S[:,0] @ gls).argmax() == 0 and (-S[:,0] @ gls).argmax() != 0
def missed(c):
    c = np.asarray(c)
    if not np.all((0 <= c) & (c <= 1)):
        raise ValueError("invalid completeness")
    return np.prod(1-c)
# Stand-alone check of the missed-epoch factor; no score above calls it.
assert missed([0.]) == 1 and np.isclose(missed([.8,0.,.5]), .1)
for bad in ([-.1],[1.1],[np.nan],[.5,2.]):
    try:
        missed(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("accepted invalid completeness")
~~~

## Next test

Preserve [Giorgi's section 2](https://github.com/federicogiorgi/exoplanets3/blob/main/Text_S1_settings_of_the_tests.txt)
as a separate benchmark. Freeze Kepler plus K2 feature scaling, feature release
dates and labels. Require a uniform TESS sample with its own selection function.
Run giants first. If their slope fails to exceed 0.5 and the 95th percentile
of 200 scrambled controls, withhold the small-planet interpretation. Apply the
same criteria to small planets and report likelihood for both. No qualifying
input was verified here. A list of objects of interest cannot substitute.

For an instrument pilot with authorized cutouts, replace the noise array in
panel with 32 consecutive three-pixel deficits per target, matching cadence
and preserving flags. Withhold incomplete windows from this fixed-shape test.
Use the same eight phase injections before extraction. Estimate covariance
only from separate control blocks. Split by connected groups sharing a sky
source, sector, camera, CCD or detector column and stop if folds overlap.
Run the frozen comparisons on independent blank cutouts, inverted signs and
contaminated controls. The present single-period statistic cannot validate
a multi-period search. Repeat its entire selection on nulls before catalog use.

## Follow-up predictions for contaminated controls

Before running this extension, retain the original three-pixel result above.
Use the same calibration and test row ranges and phase bank, with five independent
comparison errors plus a shared component and one target. Subtract the mean or
median of the five comparison phase scores. Calibrate each maximum on clean nulls
at 205/4096 and freeze. With one comparison seeing the full dip, predict higher
unweighted test recovery for the median than the mean. Omitting that comparison
by oracle label should improve on the full mean. Report all five omissions,
including the wrong ones. If all comparisons see the full dip, both contrasts
must equal their null values within 1e-9 and lose all discrimination. A tie in
either superiority test fails. These are synthetic tests after the first study.

### Five comparisons

At commit 61439f6d92eb the follow-up criteria were frozen. One target and five
comparisons share a time-correlated disturbance. Independent Gaussian errors
in the model are represented by deterministic Sobol quadrature. The 226
dimensions allocate seven sequences of 32 values, phase and depth. This new
panel shares the original row indices, not its noise realization. Scores use
a positive deficit convention. For each phase subtract the comparison score
location from the target score before maximizing. Each column has its own
clean calibration threshold. Counts below are out of 4096 in each row.

| Arm | Mean | Median | Omit first | Omit second | Omit third | Omit fourth | Omit fifth |
|---|---:|---:|---:|---:|---:|---:|---:|
| Empty | 205 | 192 | 207 | 193 | 202 | 219 | 186 |
| Clean injection | 3054 | 2942 | 2993 | 2974 | 3004 | 3008 | 2962 |
| First comparison contaminated | 2232 | 2600 | 2993 | 1889 | 1897 | 1938 | 1923 |
| All contaminated | 205 | 192 | 207 | 193 | 202 | 219 | 186 |

The median trades 112 clean recoveries for 368 more when one comparison
is contaminated. Only the oracle knows which one to omit. Picking the best
omission on test labels would invalidate the calibration.

The frozen thresholds give unequal test false positives, 205 for the mean and
192 for the median. An exploratory reading of 2026-12-30 sets each arm to
205 of 4096 on the test empties:

| Contaminated comparisons | Mean | Median |
|---|---:|---:|
| None | 3056 | 2994 |
| One | 2238 | 2655 |
| Two | 1273 | 1985 |
| Three | 607 | 410 |

The lead of the median reverses once three of the five are contaminated, since
the median then falls on a contaminated score.

Adding the same
phase vector to every stream, target included, leaves each contrast unchanged. No statistic
of those contrasts can distinguish these paired scenes. An independent
uncontaminated measurement or an external constraint on the common signal
is required. Unequal contamination need not lie in this kernel.

Run the second block separately from the root with PYTHON set.

~~~sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
awk '/^~~~python/{n++;next} n==2 && /^~~~/{exit} n==2{print}' docs/evidence/tess-tglc-star-model/censored-ranking.md | timeout 20 "$PYTHON" -B -
~~~

~~~python
import numpy as np
from scipy.special import ndtri
from scipy.stats import qmc

time = np.arange(32)
shape = np.array([1., .45, 0., 0., 0., 0., 0., .45])
bank = shape[(time[None,:]-np.arange(8)[:,None])%8]
K = .45**abs(time[:,None]-time)
B = np.linalg.inv(K)
v = B.sum(0)
W = bank @ (B-np.outer(v,v)/v.sum())
W /= np.sqrt((W*bank).sum(1))[:,None]
u = qmc.Sobol(226, scramble=False).random_base2(14)[4096:12288]
eps = ndtri(u[:,:224]).reshape(-1,7,32) @ np.linalg.cholesky(K).T
y = (eps[:,1:] + np.sqrt(3)*eps[:,:1]) @ W.T
dip = (1.3+u[:,225,None]) * (bank[(8*u[:,224]).astype(int)] @ W.T)
def contrasts(data):
    target, refs = data[:,0], data[:,1:]
    loo = (refs.sum(1,keepdims=True)-refs)/4
    pooled = np.concatenate([refs.mean(1,keepdims=True),
                             np.median(refs,axis=1,keepdims=True),loo],axis=1)
    return target[:,None,:]-pooled

null = contrasts(y)
assert np.max(abs(contrasts(y+dip[:,None,:])-null)) < 1e-9
limit = np.sort(null[:4096].max(2),axis=0)[-206]
assert np.all((null[:4096].max(2)>limit).sum(0)==205)
a = y[4096:].copy()
def report(data):
    print((contrasts(data).max(2)>limit).sum(0))
report(a)
a[:,0] += dip[4096:]
report(a)
a[:,1] += dip[4096:]
report(a)
a[:,2:] += dip[4096:,None,:]
report(a)

# Exploratory (2026-12-30): each arm at 205/4096 on the test empties.
equal = np.sort(contrasts(y[4096:]).max(2),axis=0)[-206]
for dirty in range(4):
    a = y[4096:].copy()
    a[:,:1+dirty] += dip[4096:,None,:]
    print(dirty,(contrasts(a).max(2)>equal).sum(0)[:2])
~~~

## External test admission record

**Status: unrun.** This is a source and schema audit. No candidate or star
counts were fitted. The [settings, sections 1 and 2](https://github.com/federicogiorgi/exoplanets3/blob/main/Text_S1_settings_of_the_tests.txt)
and [replication code](https://github.com/federicogiorgi/exoplanets3/blob/main/code/013_replication.R)
require a different experiment from the synthetic ranking above.

- Freeze the [input provenance](https://github.com/federicogiorgi/exoplanets3#how-to-run-it)
  of the processed star table, including Kepler DR25 automated candidates,
  Zink's uniform K2 sample, search denominators and exposures. Use Gaia DR4
  dwarfs at 3900 to 6800 K with log g above 3.9. Fit means and sample standard
  deviations of temperature, log g and metallicity on Kepler and K2 together.
  Apply those constants to TESS and clip at four standard deviations.
  A historical label cutoff does not predate later Gaia features.
- Retain the 1 to 25 day domain and both radius bands, 1.4 to 4 and 4 to 16
  Earth radii. Cluster tested features into 1500 groups. Choose 1000 to 8000
  neighbors from the pooled training sample to expect 20 planets on average.
  With k equal to training detections over total exposure, use
  log((5 + local count)/(5 + k times local exposure)) as predictor.
  Fit a free-intercept Poisson slope with log expected detections as offset
  for positive exposure. Bootstrap stars with their planets 500 times.
  Preserve the giant gate above and 200 training scrambles weighted by
  detectability with multiplicity intact. Report likelihood and ill-defined
  scramble slopes. Keep pixel scores out of this benchmark.

### Survey audit

- [Ment and Charbonneau, sections 2 and 3.5](https://arxiv.org/pdf/2302.04242)
  and [J/AJ/165/265](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/AJ/165/265).
  Of 512 nearby late M stars, 363 have the required TESS observations after
  multiplicity and coverage cuts. Two-minute PDCSAP excludes impulsive
  outliers (flag 512). Table 1 supplies identifiers, sectors, photometry,
  mass and radius, without the Gaia feature triple. The per-light-curve
  injections cover 0.1 to 7 days and radius ratios through 0.1. Larger
  ratios reuse the edge sensitivity. Geometry multiplies detection efficiency.
  There is no calibrated long-period or full giant arm. The cool sample
  also cannot furnish 1500 distinct tested groups.
- [Vach et al., sections 3 to 5](https://arxiv.org/pdf/2403.03261) and
  [J/AJ/167/210](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/AJ/167/210).
  The 7219 observed young stars pass age, magnitude, stellar size and
  temperature cuts and a RUWE screen with a resolved companion exception.
  Table 1 includes TIC temperature, mass and radius, without the required
  DR4 gravity and metallicity. The injections into undetrended light curves
  cover 0.5 to 20 days and 1 to 10 Earth radii. Recovery checks ephemeris and
  signal-to-pink-noise at least eight. Geometry uses 0.8 times stellar radius
  over semimajor axis. The reported population analysis covers 2 to 8 Earth
  radii at 1.6 to 20 days. Missing upper period and giant coverage remain.
- [Beleznay and Kunimoto, sections 2 and 3](https://arxiv.org/pdf/2207.12522).
  Bright AFG dwarfs (T below 10.5) with QLP curves number 198721 by
  isochrone selection and 141518 by gravity, with 221945 in the union.
  These are overlapping denominators. TIC-based cuts require a separate
  DR4 match. Raw-light-curve injections and automated vetting cover hot
  Jupiters at 0.9 to 10 days and about 9 to 28 Earth radii. Geometry uses
  0.9 times the sum of stellar and planet radii over semimajor axis.
  This lacks small planets and part of the registered giant domain.
- [Triple-9](https://arxiv.org/abs/2203.15826) vets 999 selected objects
  of interest. It lacks the searched non-host denominator and survey
  recovery needed for the offset. Uniform vetting alone is insufficient.

The audit used published tables and methods. Retrieval of the two catalog
readmes failed. On 2026-12-30 both catalog viewer links answer with status
200, as the viewer also does for a nonexistent catalog, while the CDS metadata
query and readme paths return an unavailable page or 404. Catalog contents,
row joins and released per-star recovery arrays remain unverified. Joining different surveys' planet lists would
change the experiment. Next request one search's target and rejection table,
vetted detections, observing windows and per-target recovery grid spanning
both bands. Require unique source and release keys and distinguish geometric
from conditional recovery before integrating each exposure. Before fitting,
check duplicate sky matches against both training surveys, freeze the
crossmatch and feature versions, and report exclusions and zero exposures.
No slope or detection improvement in TESS follows from this audit.

### Four further survey checks

The registered test and a narrower overlap fit both remain unrun. The
following checks use the primary methods and public product descriptions.
The check found no verified small table joining every searched target,
including misses, to host features and the detection probability of this
same search.

- [COUNTESS I, Table 1 and sections II and III](https://arxiv.org/html/2606.13789v1).
  The machine-readable parent catalog of 391059 northern continuous viewing
  zone stars includes TIC ID, temperature, gravity and iron abundance from
  the Gaia DR3 and 2MASS analysis. Only 26114 have the searched light curves.
  Match that subset and freeze the feature conversion to the DR4 scale.
  The reported 0.85 to 124.72 days and 1.03 to 16.35 Earth radii refer to
  the known-object comparison. Recovering 115 of 159 known objects conditions
  on previous selection. No check verified an injection grid including
  the shared-event masks, two-stage detrending and vetting. This is the
  strongest coverage lead, with the selection function still open.
- [Cui et al., sections 2 to 4 and Data Availability](https://arxiv.org/html/2601.09492v1).
  RAVEN searches 2097359 FGK targets selected at 3900 to 7300 K on the TIC
  scale. The simulation pool of about 1.2 million has different quality cuts.
  The analysis models observation including geometry, detection and validation
  over 0.5 to 16 days and 2 to 20 Earth radii. The
  [Zenodo usage example](https://zenodo.org/records/17804280) describes
  `occurrence_rate_posteriors_10x10.h5` as 6960 draws on a 10 by 10 grid.
  Those axes cannot identify individual stellar exposures. The binary was
  not downloaded. Even with a target join, 16 to 25 days and the lower end
  of the small band remain outside support.
- [Gillis et al., Figures 5 and 7 and section IV](https://arxiv.org/html/2602.23364v1).
  The 8134 mid-to-late M dwarfs yield 77 vetted candidates. The paper reports
  machine-readable planetary parameters. Its six magnitude and rotation
  sensitivity groups cover 0.2 to 30 days and 0.5 to 6.5 Earth radii.
  Geometry enters separately. Group maps require membership, window and
  stellar matches to support individual offsets. Neither the required dwarf
  feature overlap nor the full 4 to 16 Earth-radius control is established.
- [T16 Planet Hunt](https://doi.org/10.3847/1538-4365/ae5b6c),
  [sections IV and VI](https://arxiv.org/html/2604.18579v1).
  The Cycle 1 candidate list spans 0.5 to 27 days, with 411 single events
  lacking fitted orbital parameters among 11554 candidates. A candidate
  table and known-object recovery cannot provide the non-host exposures.
  The authors defer full injection and reliability calibration.

For a separate RAVEN pilot, freeze the intersection at 1 to 16 days and
2 to 4 versus 4 to 16 Earth radii, assigning the boundary once. First obtain
the searched TIC rows with both hits and misses, feature release keys and
conditional recovery or end-to-end selection by target for that exact sample.
Check whether geometry is already included before combining factors. A single
population map cannot recover the association of exposure with the feature
ranking. Swapping unequal exposures between two stars preserves their sum
but changes the Poisson offsets paired to the two ranks. Fitting that map
as if it described each target would leave the selection confounding intact.

[Accelerated box search](box-prefix.md) checks a separate screening calculation.

## Calibrated prior on scrambled panels: predictions before the run

Recorded 2026-12-30, exploratory. The unscrambled test rows already gave
fixed-rate recovery .60047 at unit prior weight and .62218 with the log odds
divided by mu = 2.643. Draw ten test panels of 4096 points each from
independently scrambled 99-dimensional Sobol sequences. The scramble seeds
are indices 500 through 509 of the ANU QRNG draw
`docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json`, in index order. Each
panel pairs its empty scenes with injected copies and sets each arm's own
threshold at 205 of 4096 empties. The weights 1 and 1/mu come from the model
and are not refitted.

- Predict that fixed-rate recovery with weight 1/mu exceeds that with weight 1
  in each of the ten panels. A tie or a lower value in any panel fails the
  prediction. Report all ten pairs and the mean difference, about .02 expected.
- The panels share the noise law, the model and the weights with the first
  study, so a pass shows stability over quadrature points alone and no
  transfer to another noise law or to real sky.

Run the third block from the root with PYTHON set. It first reproduces the three
unscrambled values as its known-good check. The panels map through `parallel.py` in seed order. A block read from
standard input runs on one worker, since a worker process cannot import it.

~~~sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 GOROROBA_WORKERS=1
export PYTHONPATH="$PWD/gororoba_quantum${PYTHONPATH:+:$PYTHONPATH}"
awk '/^~~~python/{n++;next} n==3 && /^~~~/{exit} n==3{print}' docs/evidence/tess-tglc-star-model/censored-ranking.md | timeout 60 "$PYTHON" -B -
~~~

~~~python
import numpy as np
from parallel import ordered_map
from scipy.special import ndtri, softmax
from scipy.stats import qmc

x = (np.arange(4096) + .5) / 4096
def posterior(n, hits, selection):
    z = x * selection
    return softmax(np.log(x) + 7*np.log1p(-x) + hits*np.log(z)
                   + (n-hits)*np.log1p(-z)) @ x

sel = .1 * np.array([.2, 1.]) * np.array([.5, .9])
occ = np.array([posterior(10000, h, s) for h, s in zip([50, 72], sel)])
truth, exposure = np.array([.5, .08]), .1 * np.array([1., .8])
odds = np.log(occ*exposure/(1-occ*exposure))

t = np.arange(32)
box = np.array([1., .45, 0., 0., 0., 0., 0., .45])[(t[None,:]-np.arange(8)[:,None]) % 8]
psf = np.array([1., .35, 0.])
K = .45 ** abs(t[:,None] - t)
C = np.eye(3) + 3*np.ones((3,3))
L, M = np.linalg.cholesky(K), np.linalg.cholesky(C)
B = np.linalg.inv(K)
u = B.sum(0)
w = (box @ (B - np.outer(u,u)/u.sum()))[:,:,None] * (psf @ np.linalg.inv(C))
a = w.reshape(8,-1)
gls = (a/np.sqrt(((a @ np.kron(K,C))*a).sum(1))[:,None]).T
mu = 1.8*((box[0,:,None]*psf).ravel() @ gls[:,0])

def recoveries(rows):
    assert rows.shape == (4096, 99)
    noise = L @ ndtri(rows[:,:96]).reshape(-1,32,3) @ M.T
    assert np.isfinite(noise).all()
    phase = (8*rows[:,96]).astype(int)
    group = (rows[:,97] > .5).astype(int)
    signal = (1.3 + rows[:,98,None,None]) * box[phase,:,None]
    null = (noise.reshape(-1,96) @ gls).max(1)
    hit = ((noise + signal*psf).reshape(-1,96) @ gls).max(1)
    out = []
    for weight in (1., 1/mu, 0.):
        shift = weight*odds[group]
        out.append(np.average(hit+shift > np.sort(null+shift)[-206],
                              weights=(truth*exposure)[group]))
    return out

known = recoveries(qmc.Sobol(99, scramble=False).random_base2(14)[8192:12288])
np.testing.assert_allclose(known, [.60047, .62218, .55971], rtol=0, atol=5e-6)
# Indices 500 through 509 of anu_qrng/draw-2026-12-28T194132Z.json.
seeds = (46013, 20675, 39179, 54509, 15025, 5585, 61087, 4602, 12172, 5426)
def panel(seed):
    return recoveries(qmc.Sobol(99, scramble=True, rng=seed).random_base2(12))
pairs = np.array(ordered_map(panel, seeds))
gain = pairs[:,1] - pairs[:,0]
for index, pair, g in zip(range(500, 510), pairs, gain):
    print(index, np.round(pair, 5), round(float(g), 5))
print("mean gain", round(float(gain.mean()), 5), "positive panels", int((gain > 0).sum()))
lead = pairs[:,0] - pairs[:,2]
print("lead of weight 1 over no prior", np.round(lead, 5), round(float(lead.mean()), 5))
~~~

### Result on the scrambled panels

The prediction is in ee1c04428. Run once on 2026-12-30, exploratory. It holds: the
calibrated weight recovers more in all ten panels.

| Seed index | Weight 1 | Weight 1/mu | Gain |
|---:|---:|---:|---:|
| 500 | .59490 | .61202 | .01712 |
| 501 | .61176 | .63457 | .02281 |
| 502 | .61898 | .63763 | .01864 |
| 503 | .60776 | .62183 | .01407 |
| 504 | .61874 | .63760 | .01886 |
| 505 | .63074 | .64873 | .01799 |
| 506 | .61622 | .63004 | .01382 |
| 507 | .60934 | .63027 | .02093 |
| 508 | .62520 | .63792 | .01272 |
| 509 | .62378 | .63542 | .01165 |

The mean gain is .01686, against .02171 on the unscrambled rows. An arm
without a prior, added after this run, recovers .55906 to .60050 on the
same panels. Weight 1 leads it in all ten, by .02273 to .05063 with mean
.03911, against .04076 on the unscrambled rows. The registered
combined arm and its numbers stand as the pre-registered result. The gain holds
under the constructed noise law alone.
