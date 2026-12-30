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

True and opposite phases average 2.634 and -0.508 under whitening. At the
white cutoff 6.345, 216 empty scenes pass the white search and zero pass
the whitened search. The scales differ, so only the fixed-rate comparison
measures ranking gain. A comparison pixel receiving 75 percent of the signal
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
enabled. The two small numerical loops cover two groups and five scores.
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
for name,m,p in (("flat",0,flat),("feature",0,prior),("detector",1,flat),
                 ("combined",1,prior),("naive",1,raw)):
    threshold = cut(rank(cal,m,p,0))
    null, inj, dirty = (rank(test,m,p,i) for i in range(3))
    print(name, np.round([threshold,(null>threshold).mean(),power(inj>threshold),
                          power(inj>cut(null)),power(dirty>threshold)],5))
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
assert missed([0.]) == 1 and np.isclose(missed([.8,0.,.5]), .1)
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
