# Case: period sets of the unread pulsars on a Kaggle CPU session

| Item | Value |
|---|---|
| Question | P1 to P6 of [PREDICTIONS-period-sets.md](../PREDICTIONS-period-sets.md) |
| Falsifier | any limit of that table |
| Machine | Kaggle CPU session, 4 cores, 30 GB, private, internet on; free of charge |
| Input | this public repository at the commit in [run.py](run.py); the release from Zenodo 16051178, checked by sha256 |
| Work | `period_sets.py --set fresh`, then `--set read` |
| Control | the `read` set ran on another machine with the same seed: names and right names agree to one trial in 200 per pulsar |
| Estimate | 355 s on two threads and 2.5 GB for a file of 33,000 arrivals, so about 4 core hours for the fresh set: 1 to 2 hours |
| Limit | 5 hours |
| Output | fresh.json, read.json, run.log, versions.txt |
