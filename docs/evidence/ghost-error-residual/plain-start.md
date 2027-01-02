# Two checks of the second split: refits from a plain start, controls inside the boxes

Run on 2027-01-01 (UTC) after a reader asked for both, with the parameters of `result.json` at commit 0c55d7191 and the code of
a2d01b5ca with digests as cache keys. The parameters of the refits were not kept, so this page repeats by its listing and has no gate.

## Prediction, written at 23:00Z before the run

1. Shuffled controls with every factor cut to its box: on every run and local rung (2, 3, 5) the best shift keeps a higher
   fit-half distance than the rung. Against: one rung at or below.
2. Members left out, rung 0 and the combination refitted from the plain start with every step size: the mean held distance
   on 055624 and 020454 within 0.003 of the record, and the combination below the baseline on both.

Both hold.

## Controls cut to the boxes, fit-half mean TV

| Run | Rung | The rung | Rung 0 | Control | Control cut to the boxes | Values cut, all shifts and replicas |
|---|---|---|---|---|---|---|
| 152922 | 2 | 0.02573 | 0.03383 | 0.05000 | 0.04095 | 82 |
| 152922 | 3 | 0.03040 | 0.03383 | 0.04532 | 0.04533 | 25 |
| 152922 | 5 | 0.02418 | 0.03383 | 0.06011 | 0.05275 | 133 |
| 055624 | 2 | 0.03476 | 0.04485 | 0.05006 | 0.05010 | 16 |
| 055624 | 3 | 0.03644 | 0.04485 | 0.04559 | 0.04559 | 48 |
| 055624 | 5 | 0.02117 | 0.04485 | 0.06407 | 0.06407 | 48 |
| 020454 | 2 | 0.02038 | 0.02329 | 0.02671 | 0.02671 | 0 |
| 020454 | 3 | 0.00951 | 0.02329 | 0.05756 | 0.05756 | 0 |
| 020454 | 5 | 0.00739 | 0.02329 | 0.10615 | 0.10649 | 12 |

A cut factor no longer keeps the group's sum of rates.

## Members left out, held mean TV

| Run | Rung 0, plain start | Rung 0, record | Combination, plain start | Combination, record | Wall time, 12 workers |
|---|---|---|---|---|---|
| 020454 | 0.023372908 | 0.023372908 | 0.007633049 | 0.007855329 | 718 s |
| 055624 | 0.048178992 | 0.048178992 | 0.027670272 | 0.027571474 | 3828 s |

152922 was not run from a plain start: its combination has 42 parameters against 13.

## Listing

Run from the repository root. The first attempt ended at a memory cap of 2 GiB after the controls; the refits ran again alone
under 5 GiB, with the peak at 3.7 GB.

```python
import json,sys,time
from pathlib import Path
sys.path[:0]=['scripts','gororoba_quantum']
import numpy as np, ghost_residual as g
from gororoba_quantum import parallel
def cold(item):
    name,rungs,k=item
    m=g.worker_models()[name]; f=g.fit_ladder(m,rungs,drop=k); m.cache.clear(); return g.encode(f[k])
if __name__=='__main__':
    rec=json.loads(Path('docs/evidence/ghost-error-residual/result.json').read_text())['runs']; ms=g.load_models()
    for n,m in ms.items():
        for r in ('2','3','5'):
            row=rec[n]['rungs'].get(r)
            if not row or not row['control']: continue
            ps=[g.decode(p) for p in row['params']]; placebo=any(x in row['rungs'] for x in('1','1b','4')); best=[]; out=0
            for s in range(1,row['control']['shifts']+1):
                q=g.shuffled(m,ps,row['rungs'],s); c=[]
                for p in q:
                    e={}
                    for a,v in p.items():
                        lo,hi,_=g.KINDS[a[0]]; e[a]=min(max(v,lo),hi); out+=e[a]!=v
                    c.append(e)
                best.append(float(np.mean(g.fit_distances(m,c,placebo))))
            print(n[13:28],'rung',r,'fit',round(row['fit'],5),'baseline',round(rec[n]['rungs']['0']['fit'],5),'control',round(row['control']['fit'],5),'clipped control',round(min(best),5),'clipped values',out,flush=True)
    for n in (g.CONTROL_RUN,g.SOURCE_RUN):
        t=time.time(); m=ms[n]; ch=g.eligible(m); rr=rec[n]['rungs']['5']['rungs']
        got=parallel.ordered_map(cold,[(n,r,k) for k in ch for r in (['0'],rr)],min_items=2)
        pairs=[got[i:i+2] for i in range(0,len(got),2)]; s=g.scored_rows(m,ch,pairs); w=rec[n]['rungs']['5']['leave_one_out']
        print(n,'cold',s['baseline'],s['held'],'warm',w['baseline'],w['held'],round(time.time()-t),'s',flush=True)
```
