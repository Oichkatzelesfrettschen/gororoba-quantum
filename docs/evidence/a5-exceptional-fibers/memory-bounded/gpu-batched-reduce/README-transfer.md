# uint16 transfers in engine v18: outcome

Scored against [PREDICTION-transfer.md](PREDICTION-transfer.md), recorded before the runs. Records: `tx-tests.txt`,
`tx-n12-cpu`, `tx-n12-gpu` and `tx-n16-gpu` (`.json` and `.err`), run at gororoba-quantum 93d50d3bd on the
workstation under the workstation lease, each on an idle GPU (rows in `a5-run-ledger.jsonl`). The device suite passed
first (30 passed).

| Item | Prediction | Measured | Verdict |
|---|---|---|---|
| T1 | ranks equal the retained records | r_12 = 1644, r_16 = 4116; every per-block rank equal | held |
| T2 | upload halves | 5,363,125,786 and 141,412,504,154 B, exactly half | held |
| T3 | N = 16 reduce + rebuild at most 200 s; closure at most 720 s | 150.0 + 77.0 = 227.0 s; closure 768.0 s | failed |
| T4 | N = 12 gpu closure at most 53.6 s | 53.6 s | held at the record's 0.1 s resolution |
| T5 | N = 12 closure-end RssFile difference at least 0.3e9 B | 299,556,864 - 32,112,640 = 267,444,224 B | failed |

T3. The closure of 768.0 s lies above 749.1 s, the line the prediction wrote as a refutation of the transfer mechanism.
The run carries a confound the prediction did not anticipate: stages the change does not touch slowed in the same run
against both retained N = 16 gpu records (`n16-gpu`, `mem-n16-gpu`): singular 470.2 s against 433.3 and 427.7,
products 760.6 s against 603.3 and 601.6, and the host residual echelon (rref) 336.2 s against 313.2 and 316.1. The
two stages the change does touch fell: reduce 150.0 s against 161.9 and 163.6, rebuild 77.0 s against 85.6 and 89.3.
The workstation ledger holds six runs of other subjects that started between 17:41:55Z and 18:00:21Z, inside this
run's window (17:36Z to 18:09Z; the first overlaps the singular stage), and a process of another job held one core at
99.9 percent from about 17:53Z. That load is the leading hypothesis for the slowdown, not an established cause. The
verdict stands as written; whether the transfer change shortens the closure on an unloaded host is undetermined by
these records, and the paired test of [PREDICTION-paired.md](PREDICTION-paired.md) is the next discriminating check.

N = 12 shows the same pattern at small scale: reduce 12.8 s against 13.7 and 14.0, rebuild 2.8 s against 3.5 and 3.6,
while products rose to 52.1 s from 48.5 and 47.9. No ledger row of another subject overlaps the N = 12 runs (17:31Z to
17:36Z), so the cause of that 7 to 9 percent slowdown is unidentified.

T5. The RssFile difference falls 32.6e6 B short of the threshold, so T5 is refuted. The prediction's alternative, an
excess left in anonymous memory, does not follow either: at the closure end the gpu run exceeds the cpu run by
163,876,864 B RssAnon, 267,444,224 B RssFile and 85,983,232 B RssShmem, and in both runs the three fields sum to 227e6
to 277e6 B below the closure VmHWM (1,131,319,296 against 1,408,724,992 for gpu; 614,014,976 against 840,691,712 for
cpu), so the split is sampled after the peak and does not place the 0.59e9 B VmHWM excess. A split sampled at the peak
is the check that would.

Memory at N = 16 stays within the corrected term of [README-memory.md](README-memory.md): closure VmHWM 3,950,714,880 B
and product-stage VmHWM 5,080,391,680 B, against 3,978,362,880 and 5,080,375,296 in `mem-n16-gpu`.
