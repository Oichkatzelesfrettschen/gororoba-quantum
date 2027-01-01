# Case: period sets of the unread pulsars on a Kaggle CPU session

| Item | Value |
|---|---|
| Question | P1 to P6 of [PREDICTIONS-period-sets.md](../PREDICTIONS-period-sets.md) |
| Falsifier | any limit of that table |
| Machine | Kaggle CPU session, 4 cores, 30 GB, private, internet on; free of charge |
| Input | this public repository at the commit in [run.py](run.py); the release from Zenodo 16051178, checked by sha256 |
| Work | `period_sets.py --set read`; if the control holds, `--set fresh` |
| Control | the `read` set ran on another machine with the same seed: names and right names agree to one trial in 200 per pulsar |
| Estimate | 355 s on two threads and 2.5 GB for a file of 33,000 arrivals, so about 6 to 8 core hours with the cut records: 2 to 4 hours on 3 workers. Memory grows with the arrivals, so the largest file, 59,000, should take 4.5 to 5 GB (not measured) |
| Limit | 8 hours |
| Route | `kaggle kernels push` and not `scripts/kaggle_run.py`, whose kernel has no Python 3.14 with PINT; the outputs are kept with their sha256 |
| Output | read.json, fresh.json, one file per pulsar as it ends, versions.txt and the log |

## Runs

| Run | Commit of the code | Outcome |
|---|---|---|
| version 1 | 36cc222cd | replaced: error in the cuts; output unread |
| version 2 | 3b770882c | stopped at the control, no fresh pulsar scanned |
| version 3 | 402b53cc9 | the predictions P1 to P6 |
| kernel `nanograv-period-gaps` | the commit in [run.py](run.py) | repeats version 3 and adds the first 3.5 years of each long pulsar, for P8 and P9 |
