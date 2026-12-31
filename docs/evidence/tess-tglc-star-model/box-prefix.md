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
degenerate cases failed admission on a direct prefix difference. Six dense
checks passed. With Astropy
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

A repair of 2026-12-30 (exploratory) drops empty intervals in the schedule
and sums surviving templates into a zero array, because
`np.add.reduceat` returns one row for a template with no interval. A full
constant, an empty interval, a box wholly in the gap and an out-of-range
start now return no score through the schedule and scan on both paths, in
every batch position and as a batch of their own. A rerun on a shared desktop
workstation (Python 3.14.7, NumPy 2.5.4, Astropy 8.0.3) keeps the read
counts, 4096 admissions and the rank order, with largest differences of
1.96e-13 on the bank and 4.45e-15 on Pi Mensae, both rounded up. The table
times the code before the repair. The load average was above 30, so the
rerun's times do not replace them; its prefix median stayed below its sparse
median.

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
for gaps. The [correlated replay](#correlated-replay) implements the lag-one case with two modes and
checks it against dense whitening. A covariance outside that family still
needs its own solver, checked against the dense control in
[the ranking study](censored-ranking.md).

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
    use = (hi>0)&(lo<n)&(hi>lo)
    return use.sum(1), lo[use].clip(0,n), hi[use].clip(0,n)

def batch(args):
    table, plan, fast = args
    count, lo, hi = plan
    totals = np.zeros((len(count),table.shape[1]))
    if not len(lo):
        return score(totals)
    # reduceat takes surviving templates alone; an empty one stays zero.
    nonempty = count>0
    off = (count.cumsum()-count)[nonempty]
    if fast:
        totals[nonempty] = np.add.reduceat(table[hi]-table[lo],off,axis=0)
    else:
        length = hi-lo
        base = np.cumsum(length)-length
        ix = np.repeat(lo-base,length)+np.arange(length.sum())
        totals[nonempty] = np.add.reduceat(table[ix],base[off],axis=0)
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
# Full constant, empty, wholly in the gap and out of range, through schedule
# and scan, placed first, in the middle, last and alone in a batch.
bad = np.array([[16384,0,n],[192,50,0],[9000,3000,500],[9000,8500,10]])
good = bank[:3]
for fast in (False,True):
    kept = scan(rows,[schedule(good)],fast)
    for one in bad:
        for at in range(len(good)+1):
            out = scan(rows,[schedule(np.insert(good,at,one,axis=0))],fast)
            assert np.isnan(out[at]) and np.array_equal(np.delete(out,at),kept)
    assert np.isnan(scan(rows,[schedule(bad)],fast)).all()
print("degenerate templates rejected on both paths")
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

### Results of the correlated extension

The predictions in 8127cdd88da9 hold for this fixture. Both methods
admit all 4096 trials in exactly the same order. The largest absolute
difference is 2.23e-14 rounded up. Period 192, offset 48 and width 31
win only with the intended sign. The dense reference on 90 windows of
96 irregular synthetic observations differs by at most 7.60e-14.
Forcing unit lags with the same modes and design changes the score by
as much as 0.2593. Across 93 seven-row windows of the 99 valid Pi Mensae
rows, the largest discrepancy from dense whitening is 1.15e-13 rounded up.
This tests the implementation under an assumed model, without fitting
or validating that model against the star.

A rerun of 2026-12-30 (exploratory, same desktop) also holds the sparse path
against dense whitening: at most 7.52e-14 on the 90 irregular windows and
8.92e-14 on the 93 Pi Mensae windows. The cached path there differs by at
most 7.51e-14 and 8.95e-14, the bank by 2.23e-14, all rounded up. The plan
takes its length from the retained index and requires a phase inside the
period and a width below it. Row and interval counts match the table's run. The table
times the code before this change, and under the rerun's load the cached
median stayed below the sparse one. Three periodic templates with three or
more separated runs each agree with dense whitening within 1.02e-13 on both
paths. An edge term taken from the first run alone passes every other check
and misses this one by 1.28.

| Scan | Five times in ms | Median ms |
|---|---|---:|
| Sparse | 144.00, 134.60, 128.79, 141.98, 124.52 | 134.60 |
| Cached | 14.50, 14.55, 8.92, 11.60, 13.94 | 13.94 |

The first run gives about 9.65 times the throughput on the same cloud
worker as the diagonal experiment. The benchmark alternates paired scans
after warming each once. It excludes the shared covariance preparation,
template construction and interval mapping. The clock includes expansion
of sparse indices or construction of the prefix table, the shared boundary
correction and the projected scores. The sparse path gathers 3016513 rows.
The cached path reads 321942 endpoints after building a 521280-byte table.
Both also read 160971 right-edge terms. This comparison excludes a
pre-expanded sparse index cache. No timing ratio is an admission gate.

### Why the prefix still works

After dropping invalid samples take covariance C = K + U U-transpose.
K has entries sigma_i sigma_j exp(-abs(t_i - t_j)/3). Absorb a positive
mode covariance factor into U. Times are in typical cadence units.
For z_i = y_i/sigma_i the first innovation is z_0 and the next is
(z_i - rho_i z_previous)/sqrt(1 - rho_i squared), with rho_i computed
from the actual elapsed time. The bidiagonal innovation operator F gives
Q0 = F-transpose F. A removed exposure leaves a longer transition, even
when its surviving neighbors occupy consecutive array rows.

Woodbury gives precision Q0 minus Q0 U (I + U-transpose Q0 U) inverse
times U-transpose Q0. Compute a thin SVD of F U with left vectors V
and singular values s. In innovation coordinates, B scales each V direction
by 1/sqrt(1+s squared) and leaves the complement alone. Thus B F whitens
C. Take Q from the retained left singular vectors of B F X, dropping
singular values at or below 1e-11 of the largest. The residual precision
P equals Q0 minus T T-transpose, where T concatenates

- F-transpose V scaled columnwise by s/sqrt(1+s squared), and
- F-transpose B Q.

The implementation caches P y and T directly. For indicator h the signed
score is minus h-transpose P y over the square root of h-transpose P h.
The information is the tridiagonal mass minus the squared norm of the
summed T rows. Cache the diagonal plus twice the outgoing edge in each
row, then subtract the outgoing edge contribution at the last selected row
of each run. Merge touching intervals after mapping to retained rows or
the edge between them is lost. The runner assumes sorted nonoverlapping
input intervals. A wider band needs a separate prefix for each lag d
summed on the intersection of selected rows with those shifted back by d,
including cross-run pairs. This runner implements lag one only.

A signal in X leaves zero information and is rejected, as are constant
and empty windows. Adding a unit-variance random mode equal to one test
box instead changes its information from 4.71320 to 0.82497, matching
I/(1+I). This finite variance still permits discrimination. It does not
resolve the equal-contamination ambiguity in the earlier comparison study.
The numerical floor rejects information below or equal to 1e-10 times
the larger of one and the tridiagonal mass. Near cancellation or severe
scaling, check the dense residual before interpreting a candidate.

For n rows, m random modes and k nuisance columns, the thin factorizations
cost O(n(m+k)^2) for small m+k. The table has n+1 rows and two plus the
retained correction columns. Storage and build cost scale as O(n(m+k+2))
in addition to interval schedules and batch scratch. Each interval costs
O(m+k+2). Arbitrary dense covariance lacks this guarantee. The dense
reference is confined to the short fixtures. The synthetic bank is
defined in original cadence indices with jitter used for noise alone.

No real false-positive rate was measured. The original held-out requirements
apply to any new search, with covariance parameters learned away from the
test blocks. Recalibrate the entire search under the selected noise law.
Validate conditional residuals, irregular gaps, detector transfer, contaminated
controls and injection recovery before drawing a sensitivity conclusion.

### Correlated replay

Use the same root, interpreter and optional PIMEN fixture as above. Run
this second block separately. It uses the same one-worker resource limits
and 30 second deadline.

~~~sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 GOROROBA_WORKERS=1
export PYTHONPATH="$PWD/gororoba_quantum${PYTHONPATH:+:$PYTHONPATH}"
awk '/^~~~python/{n++;next} n==2 && /^~~~/{exit} n==2{print}' docs/evidence/tess-tglc-star-model/box-prefix.md | timeout 30 "$PYTHON" -B -
~~~

~~~python
import hashlib
import os
from pathlib import Path
from time import perf_counter
import numpy as np
from parallel import ordered_map

def prepare(t, sigma, U, X, y):
    dt = np.diff(t)
    if ((dt<=0).any() or (sigma<=0).any() or
            not np.isfinite(np.column_stack((t,sigma,U,X,y))).all()):
        raise ValueError("invalid observations")
    rho = np.exp(-dt/3)
    scale = np.sqrt(-np.expm1(-2*dt/3))
    a = np.r_[1.,1/scale]/sigma
    b = -rho/(scale*sigma[:-1])
    def F(z):
        out = a[:,None]*z
        out[1:] += b[:,None]*z[:-1]
        return out
    def adj(z):
        out = a[:,None]*z
        out[:-1] += b[:,None]*z[1:]
        return out
    V,s,_ = np.linalg.svd(F(U),full_matrices=False)
    h = np.hypot(1,s)
    def B(z):
        return z-V@((1-1/h)[:,None]*(V.T@z))
    q,d,_ = np.linalg.svd(B(F(X)),full_matrices=False)
    q = q[:,d>1e-11*d[0]]
    T = adj(np.column_stack((V*(s/h),B(q))))
    diag = a*a+np.r_[b*b,0.]
    edge = np.r_[2*a[1:]*b,0.]
    py = adj(F(y[:,None]))[:,0]-T@(T.T@y)
    return np.column_stack((diag+edge,py,T)),edge

def canonical(owner,lo,hi):
    # Input ordered by template then left endpoint, no overlap.
    keep = hi>lo
    i,l,h = owner[keep],lo[keep],hi[keep]
    if len(i)==0:
        return i,l,h
    touch = (i[1:]==i[:-1]) & (l[1:]==h[:-1])
    return i[np.r_[True,~touch]],l[np.r_[True,~touch]],h[np.r_[~touch,True]]

def plan(args):
    bank,index = args
    p,phase,width = bank.T
    assert ((0<=phase)&(phase<p)&(width<p)).all()
    length = int(index[-1])+1
    left = phase[:,None]+p[:,None]*np.arange(-1,1+length//p.min())
    owner = np.broadcast_to(np.arange(len(p))[:,None],left.shape)
    return canonical(owner.ravel(),np.searchsorted(index,left.ravel()),
                     np.searchsorted(index,(left+width[:,None]).ravel()))

def totals(args):
    table,edge,segments,count,fast = args
    i,l,h = segments
    result = np.zeros((count,table.shape[1]))
    if not len(i):
        return result
    first = np.r_[0,np.flatnonzero(np.diff(i))+1]
    if fast:
        sums = np.add.reduceat(table[h]-table[l],first,axis=0)
    else:
        lengths = h-l
        base = lengths.cumsum()-lengths
        ix = np.repeat(l-base,lengths)+np.arange(lengths.sum())
        sums = np.add.reduceat(table[ix],base[first],axis=0)
    sums[:,0] -= np.add.reduceat(edge[h-1],first)
    result[i[first]] = sums
    return result

def scan(data,plans,count,fast):
    table,edge = data
    if fast:
        table = np.vstack((np.zeros(table.shape[1]),table.cumsum(0)))
    values = np.vstack(ordered_map(totals,[(table,edge,p,count,fast) for p in plans]))
    mass = values[:,0]
    info = mass-(values[:,2:]**2).sum(1)
    ok = info>1e-10*np.maximum(1.,mass)
    score = np.full(len(info),np.nan)
    score[ok] = -values[ok,1]/np.sqrt(info[ok])
    return score,info

def design(t):
    x = t/t[-1]
    X = np.column_stack((np.ones(len(t)),x,np.sin(t/71),np.cos(t/71),
                         x>.5,x,x+1e-14*np.sin(t)))
    U = np.column_stack((.25*np.cos(t/12),.3*np.sin(t/23)))
    return U,X

def fixture(t,sigma,y,synthetic):
    n = len(t)
    U,X = design(t)
    lo = np.arange(n-6)
    hi = lo+7
    ids = np.arange(len(lo))
    windows = [(ids,lo,hi)]
    data = prepare(t,sigma,U,X,y)
    z,info = scan(data,windows,len(lo),True)
    C = np.outer(sigma,sigma)*np.exp(-abs(t[:,None]-t)/3)+U@U.T
    H = ((np.arange(n)[:,None]>=lo)&(np.arange(n)[:,None]<hi)).astype(float)
    def dense(H):
        # Direct covariance factorization with only independent nuisance columns.
        A = np.linalg.solve(np.linalg.cholesky(C),np.column_stack((X[:,:5],H,y)))
        J = A[:,:5]
        res = A[:,5:]-J@np.linalg.lstsq(J,A[:,5:],rcond=None)[0]
        g = res[:,:-1]
        return -(res[:,-1]@g)/np.linalg.norm(g,axis=0),(g*g).sum(0)
    ref,mass = dense(H)
    print("dense",n,len(z),np.max(abs(z-ref)))
    np.testing.assert_allclose(z,ref,rtol=0,atol=1e-8)
    sparse = scan(data,windows,len(lo),False)[0]
    print("dense, sparse path",n,len(sparse),np.max(abs(sparse-ref)))
    np.testing.assert_allclose(sparse,ref,rtol=0,atol=1e-8)
    np.testing.assert_allclose(info,mass,rtol=1e-8,atol=1e-8)
    if synthetic:
        assert data[0].shape[1]==9  # diagonal, y, two modes and the five independent of the seven design columns
        boxes = np.array([[20,3,4],[31,5,9],[13,0,1]])
        runs = plan((boxes,np.arange(n)))
        assert np.bincount(runs[0]).min()>2
        R = np.zeros((n,len(boxes)))
        for i,l,h in zip(*runs,strict=True):
            R[l:h,i] = 1
        want,wmass = dense(R)
        for fast in (False,True):
            got,ginfo = scan(data,[runs],len(boxes),fast)
            print("dense, several runs",fast,np.max(abs(got-want)))
            np.testing.assert_allclose(got,want,rtol=0,atol=1e-8)
            np.testing.assert_allclose(ginfo,wmass,rtol=1e-8,atol=1e-8)
        wrong = scan(prepare(np.arange(n),sigma,U,X,y),windows,len(lo),True)[0]
        print("wrong lags",max(abs(wrong-ref)))
        assert max(abs(wrong-ref))>1e-8
        k = np.argmax(np.diff(t))+1
        pair = canonical(np.array([0,0]),np.array([k-3,k]),np.array([k,k+4]))
        assert len(pair[0])==1
        bad = canonical(np.arange(2),np.array([0,1]),np.array([n,1]))
        for fast in (False,True):
            np.testing.assert_allclose(scan(data,[pair],1,fast)[0],ref[k-3],rtol=0,atol=1e-8)
            assert np.isnan(scan(data,[bad],2,fast)[0]).all()
        contaminated = prepare(t,sigma,U,np.column_stack((X,H[:,3])),y)
        assert np.isnan(scan(contaminated,windows,len(lo),True)[0][3])
        mode = prepare(t,sigma,np.column_stack((U,H[:,3])),X,y)
        reduced = scan(mode,windows,len(lo),True)[1][3]
        print("information",info[3],reduced)
        assert 0<reduced<info[3]
        np.testing.assert_allclose(reduced,info[3]/(1+info[3]),rtol=1e-8)

u = np.arange(96)
fixture(u+.12*np.sin(u)+15*(u>=43),1+.1*np.cos(u),np.sin(u/3),True)
if os.environ.get("PIMEN"):
    from astropy.io import fits
    f = Path(os.environ["PIMEN"])
    assert hashlib.sha256(f.read_bytes()).hexdigest()=="7577c14d6eef06d5c09c0f3d9521e8e756eea584bcc91ac407fd3d090e5979a1"
    lc = fits.getdata(f,1)
    stamp,flux,err = (lc[k].astype(float) for k in ("TIME","SAP_FLUX","SAP_FLUX_ERR"))
    good = (lc["QUALITY"]==0)&np.isfinite(stamp+flux+err)&(err>0)
    time = stamp[good]
    unit = np.median(err[good])
    fixture((time-time[0])/np.median(np.diff(time)),err[good]/unit,
            (flux[good]-np.median(flux[good]))/unit,False)
else:
    print("Pi Mensae skipped")

raw = np.arange(8192)
index = raw[((raw<3000)|(raw>=3500))&(raw%17!=0)]
t = index+.12*np.sin(index)
sigma = 1/np.sqrt(1+.35*np.cos(index/35))
U,X = design(t)
y = X[:,:5]@np.array([4.,2.,-1.,.7,.3])+.25*np.sin(index*1.72)-1.2*((index-48)%192<31)
data = prepare(t,sigma,U,X,y)
p,j,b = np.meshgrid(np.arange(140,268),np.arange(16),[9,31],indexing="ij")
bank = np.column_stack((p.ravel(),(j*p//16).ravel(),b.ravel()))
plans = ordered_map(plan,[(chunk,index) for chunk in np.array_split(bank,32)])
print("rows, intervals, prefix bytes",sum((h-l).sum() for i,l,h in plans),
      sum(len(l) for i,l,h in plans),(len(t)+1)*data[0].shape[1]*8)
times = [[],[]]
for rep in range(6):
    for fast in (rep%2,1-rep%2):
        start = perf_counter()
        z,_ = scan(data,plans,128,fast)
        elapsed = perf_counter()-start
        if rep:
            times[fast].append(elapsed)
        if fast:
            cached = z
        else:
            direct = z
    assert np.isfinite(cached).all() and np.max(abs(direct-cached))<1e-8
    assert np.array_equal(np.argsort(direct),np.argsort(cached))
print("seconds",times,np.median(times,axis=1))
print("max difference",np.max(abs(direct-cached)),"winner",bank[cached.argmax()])
assert tuple(bank[cached.argmax()])==(192,48,31)
negative = scan(prepare(t,sigma,U,X,-y),plans,128,True)[0]
assert negative.argmax()!=cached.argmax() and np.allclose(negative,-cached)
~~~
