# Signed box search with cached interval sums

## Predictions before the run

The earlier synthetic study and an independent timing example were known.
This is a separate numerical test. Use 8192 samples, periods 140 through
267 cadences, sixteen phases and widths 9 and 31. Plant a deficit at period
192, phase index 4, width 31. Include a gap, unequal weights, five nuisance
columns, a duplicate and a nearly dependent column.

- Predict equal accepted sets, maximum score difference below 1e-8 and
  identical full order between sparse and prefix sums. The plant must
  rank first and miss first place if the sign is reversed.
- A full constant, an empty interval and a box wholly in the gap must be
  rejected. Check against separate dense least squares on selected boxes.
- Predict fewer endpoint reads than sparse row reads and a lower median
  scan time including prefix construction over five alternating paired
  runs. Keep a failed timing prediction. No claim of general speedup.
- On the public Lightkurve Pi Mensae 100-cadence TESS fixture, compare
  single-window scores at widths 3 and 7 to the same tolerance when the
  fixture is readable. This exercise cannot identify a periodic source.

## What the experiment establishes

Predictions are in a0d5ededdac8. On a single cloud scratch worker with
Python 3.12.16 and NumPy 2.3.5, both methods accepted all 4096 boxes.
Their largest absolute difference was 1.89e-13 rounded up. All ranks
matched. The plant ranked first only with the intended sign. All three
degenerate cases failed admission. Six dense checks passed. With Astropy
8.0.3, 99 of 100 Pi Mensae rows passed the quality and error cuts.
All 192 single windows agreed to within 4.45e-15.

| Scan | Row or endpoint reads | Five elapsed times in milliseconds | Median |
|---|---:|---|---:|
| Sparse | 3413702 | 114.67, 109.84, 123.71, 115.10, 116.69 | 115.10 |
| Prefix | 342128 | 7.69, 10.95, 7.93, 8.53, 7.64 | 7.93 |

About 14.5 times faster in this run. The stable comparison is the roughly
tenfold reduction in row gathers, excluding the additional 8192-row prefix
pass. Both scans start with the same precomputed intervals and weighted
projection. Sparse expands indices in batches, prefix builds its table
inside the clock. Pre-expanding and storing all sparse indices would change
both memory and time. The comparison excludes common setup, phase generation,
ranking, dense checks and input reads. No timing gate or sensitivity gain
follows. The public fixture is a short processed light curve. Its row windows
exercise arithmetic only, with no claim about elapsed transit duration.

## Derivation and boundaries

For flux y, binary in-transit vector h, nuisance design X and diagonal
precision W, put D = sqrt(W). Let Q contain the retained left singular
vectors of DX. Set r = Dy minus Q times its projection coefficients
Q-transpose Dy. Zero weights remove gaps. For a dimming, the signed
numerator is minus the sum of D times r inside the box. The information
is the sum of w inside minus the squared norm of the sum of the rows
of DQ inside. Divide by the square root of information. This is a
residualized [box fit](https://arxiv.org/abs/astro-ph/0206099).
The intercept removes any constant template. The rank cutoff defines the
model for near dependence. Rescale badly scaled columns before using this
rule elsewhere. The information floor is numerical and unit dependent.
Near cancellation, compare against dense residuals before ranking a close tie.

Cache the exclusive prefixes of w, D times r and DQ. Subtract two rows
per disjoint half-open interval. With n rows and retained rank k, building
the table takes O(n(k+2)) storage and work. For J intervals across the bank
the scan uses O(J(k+2)) work instead of visiting each in-box cadence.
This runner also stores O(J) endpoints and bounded batch scratch. It never
forms an n by n projector or a full template by cadence matrix. Periods
are in row units. Real searches must locate endpoints in sorted physical
time and handle partial exposures with separate fractional boundary terms,
including their squares in the information.

General covariance invalidates the binary diagonal mass formula. For
precision A minus U U-transpose with A diagonal and positive definite
total precision, the quadratic mass becomes the interval sum of A's
diagonal minus the squared norm of summed U rows. Cache also the rows of
precision times y and precision times X. Residualize the resulting design
moments using a stable factorization under that same precision. For a
tridiagonal AR precision add twice the first off-diagonal sum over adjacent
included pairs, merging touching intervals first. Recompute that precision
for gaps. These extensions are derivations only. Route correlated cases to
the dense whitening control in [the ranking study](censored-ranking.md)
or a separately validated covariance solver.

## From screening to independent checks

1. Freeze training masks, weights and nuisance rules. Scan only observable
   windows. Retain aliases and near ties where the numerical margin is small.
   Expand the shortlist for uncertain shapes using a threshold chosen on
   calibration injections. A box rank is no bound on a physical-template rank.
2. Refit retained periods and harmonics with exposure averaging, stellar
   density, impact parameter and limb darkening following the
   [TLS motivation](https://arxiv.org/abs/1901.02015). Compare against
   [the repository transit profile](../../../gororoba_quantum/tess/transit_profile.py).
   Recheck the sign, alternate epochs, odd and even depths, secondary dips
   and the probability of missing events during gaps.
3. Inspect difference images with a catalog-constrained pixel response fit
   following [TGLC](https://arxiv.org/abs/2301.03704). Compare the source
   and displaced neighbors, robust comparison apertures and detector-column
   controls. Require an independent sector with changed detector placement
   to test whether the deficit follows the sky. Identical contamination
   of all comparisons needs an independent measurement.
4. Hold out source groups and detector/time blocks. Run the entire adaptive
   selection on blanks, inverted signs and injections before extraction.
   Compare recovery at the same held-out false-positive rate against both
   full box and full physical scans. Count missed shortlist entries and
   all searched periods. These stages remain unvalidated here.

## Replay

Use Bash at the repository root with PYTHON set. Set PIMEN to the local
copy of the [40320-byte Lightkurve fixture](https://raw.githubusercontent.com/lightkurve/lightkurve/f762d52b09f0e928b691e4a5700dcb849fcbcb27/tests/data/test-lc-tess-pimen-100-cadences.fits)
for the optional measured check. The digest below fixes the input.
A single worker keeps the inline functions in process. Leave assertions
enabled. Each scan uses 32 batches of 128 templates. The 30 second limit
covers this bounded example only. The real-data check prints a skip when
the file is unspecified.

~~~sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 GOROROBA_WORKERS=1
export PYTHONPATH="$PWD/gororoba_quantum${PYTHONPATH:+:$PYTHONPATH}"
awk '/^~~~python/{p=1;next} p && /^~~~/{exit} p' docs/evidence/tess-tglc-star-model/box-prefix.md | timeout 30 "$PYTHON" -B -
~~~

~~~python
import hashlib
import os
import time
from pathlib import Path
import numpy as np
from parallel import ordered_map

def prepare(y, w, X):
    if not np.isfinite(y).all() or not np.isfinite(w).all() or (w<0).any() or not w.any():
        raise ValueError("invalid rows")
    d = np.sqrt(w)
    U, s, _ = np.linalg.svd(d[:,None]*X, full_matrices=False)
    Q = U[:,s > 1e-11*s[0]]
    z = d*y
    residual = z-Q@(Q.T@z)
    return np.column_stack((w,d*residual,d[:,None]*Q))

def score(rows):
    mass = rows[:,0]
    info = mass-(rows[:,2:]**2).sum(1)
    good = info > 1e-10*np.maximum(1.,mass)
    out = np.full(len(rows),np.nan)
    out[good] = -rows[good,1]/np.sqrt(info[good])
    return out

def schedule(template):
    # Include any preceding interval crossing the left edge.
    p,start,width = template.T
    lo = start[:,None] + p[:,None]*np.arange(-1,1+n//p.min())
    hi = lo + width[:,None]
    use = (hi>0)&(lo<n)
    offset = np.cumsum(use.sum(1))
    return np.r_[0,offset[:-1]], lo[use].clip(0,n), hi[use].clip(0,n)

def batch(args):
    table, plan, fast = args
    off, lo, hi = plan
    if fast:
        totals = np.add.reduceat(table[hi]-table[lo],off,axis=0)
    else:
        length = hi-lo
        base = np.cumsum(length)-length
        ix = np.repeat(lo-base,length)+np.arange(length.sum())
        totals = np.add.reduceat(table[ix],base[off],axis=0)
    return score(totals)

def scan(rows, plans, fast):
    if fast:
        rows = np.vstack((np.zeros(rows.shape[1]),np.cumsum(rows,axis=0)))
    return np.concatenate(ordered_map(batch,[(rows,b,fast) for b in plans]))

def verify(slow,fast):
    assert np.array_equal(np.isnan(slow),np.isnan(fast))
    ok = np.isfinite(slow)
    assert ok.any() and np.isfinite(fast[ok]).all()
    error = np.max(abs(slow[ok]-fast[ok]))
    print("accepted, max error",ok.sum(),error)
    assert error < 1e-8

n = 8192
t = np.arange(n)
x = t/n
X = np.column_stack((np.ones(n),x,np.sin(t/71),np.cos(t/71),t>=4000))
Z = np.column_stack((X,x,x+1e-14*np.sin(t)))
w = (1+.35*np.cos(t/35))*((t<3000)|(t>=3500))*(t%17!=0)
plant = ((t-48)%192<31)
y = X@np.array([4.,2.,-1.,.7,.3])+.25*np.sin(t*1.72)-1.2*plant
rows = prepare(y,w,Z)
assert rows.shape[1]==7
p,j,b = np.meshgrid(np.arange(140,268),np.arange(16),[9,31],indexing="ij")
bank = np.column_stack((p.ravel(),(j*p//16).ravel(),b.ravel()))
plans = ordered_map(schedule,np.array_split(bank,32))
print("rows, endpoints",sum(int((h-l).sum()) for _,l,h in plans),
      2*sum(len(l) for _,l,h in plans))
# Alternation is sequential by design. Warm both paths and exclude that pair.
times = [[],[]]
for repeat in range(6):
    for fast in (repeat%2,1-repeat%2):
        start = time.perf_counter()
        z = scan(rows,plans,fast)
        elapsed = time.perf_counter()-start
        if repeat:
            times[fast].append(elapsed)
        if fast:
            cached = z
        else:
            direct = z
    verify(direct,cached)
print("seconds",np.round(times,5),np.median(times,axis=1))
assert np.isfinite(cached).all()
assert np.array_equal(np.argsort(direct),np.argsort(cached))
assert tuple(bank[cached.argmax()]) == (192,48,31)
reverse = scan(prepare(-y,w,Z),plans,True)
assert reverse.argmax()!=cached.argmax() and np.allclose(reverse,-cached)
prefix = np.vstack((np.zeros(rows.shape[1]),rows.cumsum(0)))
assert np.isnan(score(prefix[[n,50,3500]]-prefix[[0,50,3000]])).all()
# Full, independent weighted regressions on the original five columns.
def dense(trial):
    period,phase,width = trial
    h = ((t-phase)%period<width).astype(float)
    A = np.sqrt(w)[:,None]*X
    H = np.sqrt(w)*h
    r = H-A@np.linalg.lstsq(A,H,rcond=None)[0]
    return -(r@(np.sqrt(w)*y))/np.linalg.norm(r)
indices = [0,1,144,491,cached.argmax(),4095]
np.testing.assert_allclose(ordered_map(dense,bank[indices]),cached[indices],atol=1e-8,rtol=0)
print("rank, sign, rejection and dense checks pass")

if os.environ.get("PIMEN"):
    from astropy.io import fits
    f = Path(os.environ["PIMEN"])
    assert hashlib.sha256(f.read_bytes()).hexdigest() == "7577c14d6eef06d5c09c0f3d9521e8e756eea584bcc91ac407fd3d090e5979a1"
    data = fits.getdata(f,1)
    flux,err = (data[key].astype(float) for key in ("SAP_FLUX","SAP_FLUX_ERR"))
    valid = (data["QUALITY"]==0)&np.isfinite(flux)&np.isfinite(err)&(err>0)
    n = len(data)
    assert n==100 and valid.sum()>10
    flux = np.where(valid,flux-np.median(flux[valid]),0.)
    weight = valid/np.where(valid,err,1.)**2
    rows = prepare(flux,weight,np.column_stack((np.ones(n),np.arange(n))))
    single = [schedule(np.column_stack((np.full(n-b+1,n+1),np.arange(n-b+1),
                                        np.full(n-b+1,b)))) for b in (3,7)]
    print("Pi Mensae valid",valid.sum())
    verify(scan(rows,single,False),scan(rows,single,True))
else:
    print("Pi Mensae skipped")
~~~

## Correlated extension: predictions before execution

Keep the diagonal study fixed. Use a heteroskedastic exponential covariance
on retained timestamps plus two shared modes. Predict that a gap-aware
tridiagonal precision with low-rank corrections matches dense Cholesky
whitening on a short irregular fixture and the same Pi Mensae fragment
to 1e-8 in score. Treating every lag as one should miss that bound on
the synthetic fixture. Test touching intervals across a gap and reject a
constant, an empty window and a template copied into the nuisance basis.
A finite random mode aligned with the template should lower information.

For the original 4096 templates with missing rows removed and a jittered
clock, predict identical full rank order between sparse and cached scans,
maximum error below 1e-8, the same planted winner with the correct sign
only, fewer endpoint visits and lower median time including cache build
over five alternating pairs after warm-up. Report failures. Assume the
covariance throughout. No change to false-alarm admission or the previous
contamination test.
