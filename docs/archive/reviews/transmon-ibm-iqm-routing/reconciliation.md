# Review: transmon hardware routes to IBM or IQM only

Branch `routing/transmon-iqm-ibm`, pull request 1387. Tier T3: an instruction file changes and the change alters what a rule requires.
Readers of the first head (d4d1b7a15): agy on gemini-4-neon-low and opencode-go/subq-savant-1.4-free at high, on one brief. The
second reader had no shell and read files only. The Advisor read 0870313d8. "Fixed" names the second commit (0870313d8) or the
commit that files this record.

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy | `AGENTS.md` grew past the 32 KiB chain limit of `ci/check_agents_chain_size.sh` | Fixed in 0870313d8: the `ci/` chain reads 32,727 bytes, also after the merge of main |
| 2 | agy, savant | live guides still send work to Tuna-17: `qpu-submission.md`, the Quantum Inspire README, `tuna-17.md`, three runbooks | Fixed in 0870313d8 and with this record. `hypercomplex-operator-cases.md` keeps its bytes, since its -v2 successor carries the notice |
| 3 | agy, savant | the zero-credit and raw-shot-order classes left the table without a word | Fixed in 0870313d8: the note under the table states both |
| 4 | agy, savant | the 15-qubit substrates differ between `AGENTS.md` and the routing table | Fixed in 0870313d8: both name Aer on the build host, a Kaggle T4 x2 and IQM Garnet |
| 5 | agy, savant | "Quantum Inspire hardware takes no new job" also bars the neutral-atom emulator | Fixed in 0870313d8: the rule names the Tuna devices and other vendors' transmon devices |
| 6 | savant | the 15-qubit row names Garnet, the row below names Garnet or Emerald | Boundary: the first row names one substrate for one width, the second names the devices of a question class |
| 7 | savant | "three procedures" is unverified against the skill | Refuted: the skill's branch holds three procedure directories |
| 8 | savant | open plans still name Tuna steps | Boundary: sixteen plans and two unsubmitted designs are listed in the private work ledger, each to be retargeted or cancelled |
| 9 | Advisor | `tuna-17.md` states submission policy in the present tense | Fixed with this record |
| 10 | Advisor | `docs/README.md` lists two unsubmitted Tuna designs as prospective | Fixed with this record: both entries say that a run needs a design for IQM or IBM |
| 11 | Advisor | the digest search had no positive control | Checked: the search finds seven files that hold the sha256 quoted in the -v2 runbook, and none that holds the sha256 of an edited file at the base commit; the tier tool with two sibling checkouts reports no pin |
| 12 | Advisor | the branch trailed main | Fixed: main is merged and the limits, links and lint pass |
