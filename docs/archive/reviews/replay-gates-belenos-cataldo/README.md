# Review of the replay gates for the Belenos mode-swap analysis and the Cataldo scripts

The change adds seven gates, two retained records under
[docs/evidence/cataldo-wormhole](../../../evidence/cataldo-wormhole/README.md) and the matching lines of
[the derivation index](../../../notes/topics/flagship-derivations.md) (pull request 1163). The owner chose no local
reviewer; the Advisor reviewed head 0e0cae401.

## Findings and dispositions

| Finding | Disposition |
|---|---|
| The analysis gate declares no replayed record and might be unable to fail | refuted by a probe. `--analyze` requires each retained `analysis.json` to equal the fresh analysis, floats to a relative 1e-12; with one float of one retained file moved by 1e-3 the command raises "holds a different analysis" and exits nonzero, and exits 0 after the file is restored. The comparison is not a byte replay, so no `replays` entry applies |
| Dropping the stability record departs from the request for a replay gate against a retained record | boundary. The record differs between two OpenBLAS cores on one CPU, the build host that selects the Haswell core natively runs no Python batch, and no other Haswell-core host was used; the choice is put to the owner. The self-test gate stands meanwhile |
| "Replays on the Haswell path" overstated a probe that sets the OpenBLAS core on a Zen 4 CPU | accepted. The evidence README names the CPU, states that numpy dispatch is unchanged by the probe and that no Zen 3 replay is run |
| The 70 s self-test gate was not read against the gate budget rules | checked. `seconds` is the estimate that `ci/run_gates.py --max-seconds` and `ci/premerge_gates.py` filter by ([ci/AGENTS.md](../../../../ci/AGENTS.md)); the gate ran the search twice then, 58 to 65 s, and 136 gates of the manifest exceed 60 s |

The hosted Codex round on head 1876b0014 found that the three self-test gates ran their command in normal and `-O`
modes against the single-execution rule of [ci/AGENTS.md](../../../../ci/AGENTS.md); each runs once now, and the
stability estimate is 35 s.
