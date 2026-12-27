# Second-pass red team: the box-size decision after four readers

You are an adversarial reviewer. Read to break the design below. Edit no tracked file, start no provider job,
fetch nothing, spawn no subagent, read no credential file. Write scratch files outside the worktree only. Every
path is relative to the worktree root. Report findings as a numbered list; each names the claim attacked, the
evidence (file and line, a command you ran, or a number you recomputed), a verdict (survives, refuted, unproven)
and what to do instead. End with the line `findings N`.

## The artifact

A shift-and-stack search for slow Solar System bodies in TESS sector 19 subtracts, per time bin, the median of
a b by b pixel box from a star-subtracted residual (`box_median_subtract`,
`docs/evidence/tess-tglc-star-model/blind_search_ccd.py`). The default is b = 15. The record under
`docs/evidence/tess-tglc-star-model/background-box-size/` (PREDICTION.md, RESULT.md, background_box_size.py,
fixed_track_reads.py, fixed_track_stack.py, tables/ for CCD 3, tables-ccd4/ for CCD 4) compares b = 5, 7, 9,
11 on CCD 3 and 7, 9 on CCD 4 against 15, with 256 injections a CCD (four per 256-pixel core, 64 cores) and a
reversed-track pass as the null. R is the largest reversed snr of a CCD; T is the median of the law of the
largest of 64 core maxima under a Gumbel fit to the 64 reversed core maxima. The statistic
g(b) = mean ln(injection snr_b / snr_15) - ln(null scale_b / null scale_15) reads the net depth change.

The owner asks whether a third CCD should decide, over the grid 5, 7, 9, 11, 13, 15, 17, 19, 21 px.

## What four earlier readers settled

Each line below was recomputed by the author from the retained tables with the script of the appendix.

S1. The first brief's white-noise term was wrong in sign. A pixel belongs to its own box, so the variance of
    a pixel minus its box median is 1 + (pi/2 - 2)/b^2 of the pixel variance: a fall of 0.9 percent at 7 and
    0.2 percent at 15 (simulation: 0.984 at 5, 0.998 at 15). The measured weight ratio 7 over 15 is 1.068
    (CCD 3) and 1.077 (CCD 4), so structure between 7 and 15 px carries about 6 percent of the variance.
S2. The signal model survives in form: a faint source loses the fraction c/b^2 of its flux, to first order
    and for any noise law. The constant c is not pinned: the filter is the tile ePSF (`centre_kernel`), the
    record uses 5.8, 8 and 9 in different places, and the measured flux ratios 0.888 (CCD 3) and 0.858
    (CCD 4) at 7 over 15 imply c near 6.8 and 8.7.
S3. An injection's score is the largest listed peak within 2.0 px (`near_in`), and a core lists 200 peaks,
    so an injection without a peak is a truncation. Pairs with a peak at one size only: at 7 px, 4 at 7
    alone against 1 at 15 alone on CCD 3, and 11 against 5 on CCD 4 (18 at neither). Dropping them lowers g.
S4. The error of g: the delete-one-core jackknife that drops a core's maximum and its injections together
    gives 0.020 (7 px) and 0.019 (9 px) on CCD 3, 0.024 and 0.020 on CCD 4, equal to the first brief's
    errors. Clustering injections by core raises the error of the injection mean by 7 percent, not 30.
S5. g at 7 and 9 px is positive on both CCDs under five null scales (T, the mean of the eight largest core
    maxima, their median, the 16th largest, the 8th largest):
    CCD 3, 7 px: +0.043, +0.043, +0.036, +0.050, +0.037. CCD 3, 9 px: +0.049, +0.027, +0.031, +0.042, +0.021.
    CCD 4, 7 px: +0.057, +0.037, +0.038, +0.045, +0.047. CCD 4, 9 px: +0.059, +0.027, +0.025, +0.034, +0.025.
    Jackknife errors run 0.008 to 0.032. At 11 px (CCD 3): +0.025, +0.015, +0.021, +0.015, +0.011.
    At 5 px (CCD 3): +0.025, +0.031, +0.025, +0.039, +0.047.
S6. The order of 7 and 9 depends on the null scale. The paired injection term favors 7 by +0.019 +- 0.002
    (CCD 3) and +0.018 +- 0.002 (CCD 4). The net 7 minus 9 is -0.006 +- 0.013 and -0.003 +- 0.014 under T,
    and +0.005 +- 0.009 and +0.013 +- 0.005 under the median, +0.007 +- 0.004 and +0.011 +- 0.004 under the
    16th largest, +0.016 +- 0.013 and +0.009 +- 0.008 under the top-eight mean. The Gumbel scale is
    smallest at 9 px on both CCDs. The first brief's reading "9 px leads" rested on T alone.
S7. Paired counts of injections above each size's own sampled quantile of the 64 core maxima, against 15 at
    its own (gained/lost, two-sided sign test): CCD 3, 7 px: median +18/-1, 16th +20/-4, 8th +14/-7 (p 0.19),
    largest +29/-0. CCD 3, 9 px: +16/-1, +16/-3, +11/-6 (p 0.33), +19/-1. CCD 4, 7 px: +28/-5, +32/-4,
    +29/-3, largest +12/-12. CCD 4, 9 px: +18/-4, +18/-2, +13/-1, largest +6/-12. CCD 3, 5 px: +19/-7,
    +21/-7, +21/-8, largest +4/-29.
S8. A free-shape extreme-value fit moves the shape between -0.09 and +0.16 across the eight cells and T by
    -0.29 to +0.18 (one reader's computation, not recomputed by the author): the tail shape is not
    identified by 64 maxima.
S9. Rule P2 of the first brief (third CCD above 2 standard errors and the three-CCD mean above 3) has about
    0.65 to 0.7 power at a true gain of 5 percent, and its tie-break "the larger box" inherits S6.
S10. Readers agree: 5 px is not a default candidate (flux 0.70 of 15, R set by one corner place at +1.5 sd);
    13 px is predicted at g +0.01 to +0.02, below what one CCD resolves; 17, 19, 21 px are predicted at
    0 +- 0.015 and need a change of `BOX_SIZES`.

## The design under attack

D1. Claim: a box of 7 or 9 px is deeper than 15 px by 2 to 6 percent on both CCDs, whatever the null scale.
    Status: measured after the statistic was chosen. Falsifier: a defensible null scale or selection under
    which g at 7 px is zero or negative on either CCD.
D2. Claim: the retained tables do not order 7 against 9; the model-free scales lean to 7.
D3. Rule to register before any fresh CCD. Primary: for each of the contrasts 7 against 15 and 9 against 15,
    the paired count of injections above each size's own 16th largest reversed core maximum, two-sided sign
    test at 0.025 each. Secondary: g under T and under the 16th largest, each with the full delete-one-core
    jackknife, both above zero. A smaller box becomes the default only when its primary test rejects in its
    favor and both secondary values are positive. When 7 and 9 both pass, the net 7 minus 9 under the 16th
    largest decides if it exceeds two standard errors, and 9 px stands otherwise, since it distorts flux
    less (6 against 13 percent). Otherwise 15 stays.
D4. Fresh data: one further CCD at 15, 9 and 7 px, reversed and injection passes only (six passes). The
    sizes 13, 17, 19, 21 are screened first by fixed-track reads of flux and weight on the retained cubes,
    and a size gets its passes only if its predicted g exceeds that of 9 px. Sizes 5 and 11 get none.
D5. Derivation offered for attack. With a linear box mean M the residual is (I - M) x. The search filters it
    with the raw profile p, which keeps the snr factor (1 - c/b^2) over the noise factor; the record's exact
    white-noise calculation gives signal 0.882 and noise 0.927 at 7 px, quotient 0.951. The filter matched
    to the transformed signal (I - M) p under the transformed covariance (I - M)(I - M)^T loses only the
    component of p in the null space of I - M, which for a sliding mean is the constant alone. So in white
    noise the whole 4.9 percent at 7 px (1.5 percent at 15 px) is recoverable by the filter, and none of it
    is fundamental. One reader held that half is recoverable, another about 1 percent at 15 px.
D6. The two-size statistic of tables-ccd4/two-size.tsv (the smaller of robust at 7 and 15, or their
    geometric mean) recovers 71 and 80 of 236 injections against 46 at 7 px alone, as a read at places a
    7 px search chose. Proposal: its own search with its own reversed null comes before more box sizes.
D7. The pooled null understates the far-shell spread by 12 to 18 percent (shell-null.tsv), and 64 percent of
    reversed peaks sit in the shell that holds 4 percent of trial tracks. Proposal: a null by shell.

## Questions

A. Attack D1 with a recomputation: is there a null scale, a peak-selection rule or a subset (shell, factor,
   core position) under which the gain at 7 or 9 px vanishes on either CCD?
B. Attack D3: is a sign test at a quantile estimated from 64 values valid when the quantile's own error is
   left out? What rule would you register instead, and what is its power at a true gain of 4 percent?
C. Attack D4: does one more CCD of the same sector and camera carry the decision for other sectors? Is any
   size of the owner's grid wrongly dropped? Name the cheapest measurement for each dropped size.
D. Check D5: derive the recoverable fraction for a sliding box mean and say what structured noise does to it.
E. Rank by expected depth gained per hour of one 12 GB card: the third CCD, the two-size search, the matched
   template, the null by shell. Say what is still missing from the list.
F. Name the weakest claim of S1 to S10 and D1 to D7 and the cheapest test that refutes it.

## Appendix: the recomputation script

Save it outside the worktree and run it as
`python3 -I SCRIPT docs/evidence/tess-tglc-star-model/background-box-size` from the worktree root.

```python
"""Exploratory: recompute the red-team readers' decisive claims from the retained tables."""
import csv, math, sys
from collections import defaultdict
import numpy as np
base = sys.argv[1]
sys.path.insert(0, base)
import background_box_size as bbs

def rows(p):
    with open(p, newline='') as h: return list(csv.DictReader(h, delimiter='\t'))

# A. White noise: variance of a pixel minus the median of its own box, relative to the pixel variance.
rng = np.random.default_rng(12345)  # exploratory arithmetic check, no retained record
for b in (5, 7, 9, 15):
    x = rng.standard_normal((120000, b * b)).astype(np.float32)
    d = x[:, (b * b) // 2] - np.median(x, axis=1)
    print('A white noise box %2d: Var(D - med)/Var(D) = %.4f ; own-pixel formula 1 + (pi/2 - 2)/b^2 = %.4f ; dropped-covariance form 1 + pi/(2 b^2) = %.4f' % (b, d.var(), 1 + (math.pi / 2 - 2) / b ** 2, 1 + math.pi / (2 * b * b)))

def T_of(v):
    loc, scale = bbs.gumbel_fit(v); n = len(v)
    return loc + scale * (math.log(n) - math.log(math.log(2.0)))
def top8(v): return float(np.mean(sorted(v)[-8:]))
def med(v): return float(np.median(v))
def k16(v): return sorted(v)[-16]
def k8(v): return sorted(v)[-8]
SC = (('T', T_of), ('top8', top8), ('median', med), ('16th', k16), ('8th', k8))

def core_of(c, r): return '%d,%d' % (min(int(c) // 256, 7), min(int(r) // 256, 7))

def binom_two(a, b_):
    n = a + b_
    if n == 0: return 1.0
    k = min(a, b_)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)

for folder, sizes in (('tables', (5, 7, 9, 11)), ('tables-ccd4', (7, 9))):
    t = base + '/' + folder
    cm = {b: {r['core']: float(r['value']) for r in rows(t + f'/reverse-core-maxima-b{b}.tsv')} for b in (15,) + sizes}
    keys = sorted(cm[15])
    inj = {}
    for b in (15,) + sizes:
        inj[b] = {}
        for r in rows(t + f'/injections-grid7-b{b}.tsv'):
            try: v = float(r['peak_score'])
            except (TypeError, ValueError): v = float('nan')
            inj[b][(r['column'], r['row'])] = v
    places = sorted(inj[15])
    ok = lambda v: v > 0 and math.isfinite(v)
    print('==', folder, 'injections', len(places), 'cores', len(keys))
    for b in sizes:
        only_b = sum(1 for p in places if ok(inj[b].get(p, float('nan'))) and not ok(inj[15][p]))
        only_15 = sum(1 for p in places if ok(inj[15][p]) and not ok(inj[b].get(p, float('nan'))))
        neither = sum(1 for p in places if not ok(inj[15][p]) and not ok(inj[b].get(p, float('nan'))))
        pairs = [(p, math.log(inj[b][p] / inj[15][p])) for p in places if ok(inj[15][p]) and ok(inj[b].get(p, float('nan')))]
        def g_of(drop, f):
            ks = [k for k in keys if k != drop]
            lr = [v for p, v in pairs if core_of(*p) != drop]
            return sum(lr) / len(lr) - math.log(f([cm[b][k] for k in ks]) / f([cm[15][k] for k in ks]))
        out = []
        for name, f in SC:
            g = g_of(None, f); jk = [g_of(k, f) for k in keys]; m = sum(jk) / len(jk)
            se = math.sqrt((len(jk) - 1) / len(jk) * sum((x - m) ** 2 for x in jk))
            out.append('%s %+.4f+-%.4f' % (name, g, se))
        print('  box %2d n %d | peak only at b %d, only at 15 %d, neither %d | g by null scale: %s' % (b, len(pairs), only_b, only_15, neither, ' ; '.join(out)))
        # D. paired recovered counts at each size's own sampled quantile of the core maxima
        sig = []
        for name, f in (('median', med), ('16th', k16), ('8th', k8), ('largest', max)):
            tb, t15 = f(list(cm[b].values())), f(list(cm[15].values()))
            gain = sum(1 for p in places if ok(inj[b].get(p, float('nan'))) and inj[b][p] > tb and not (ok(inj[15][p]) and inj[15][p] > t15))
            lose = sum(1 for p in places if ok(inj[15][p]) and inj[15][p] > t15 and not (ok(inj[b].get(p, float('nan'))) and inj[b][p] > tb))
            n15 = sum(1 for p in places if ok(inj[15][p]) and inj[15][p] > t15)
            sig.append('%s +%d/-%d (p %.2g; at 15: %d)' % (name, gain, lose, binom_two(gain, lose), n15))
        print('     counts at own quantile: ' + ' ; '.join(sig))
    if 7 in sizes and 9 in sizes:
        pr = [(p, math.log(inj[7][p] / inj[9][p])) for p in places if ok(inj[7].get(p, float('nan'))) and ok(inj[9].get(p, float('nan')))]
        for name, f in SC:
            def d_of(drop):
                ks = [k for k in keys if k != drop]
                lr = [v for p, v in pr if core_of(*p) != drop]
                return sum(lr) / len(lr), sum(lr) / len(lr) - math.log(f([cm[7][k] for k in ks]) / f([cm[9][k] for k in ks]))
            inj_term, g79 = d_of(None); jk = [d_of(k) for k in keys]
            se_i = math.sqrt((len(jk) - 1) / len(jk) * sum((x[0] - sum(y[0] for y in jk) / len(jk)) ** 2 for x in jk))
            se_g = math.sqrt((len(jk) - 1) / len(jk) * sum((x[1] - sum(y[1] for y in jk) / len(jk)) ** 2 for x in jk))
            print('  7 minus 9, scale %-6s: injection term %+.4f+-%.4f ; net %+.4f+-%.4f (n %d)' % (name, inj_term, se_i, g79, se_g, len(pr)))
```
