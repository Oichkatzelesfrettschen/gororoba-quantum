# PR 1364 review record: narrow cross-sector result for the CCD 3 core 5,7 peak

Readers: agy Neon low and opencode Savant; the Advisor last; one hosted Codex round on bd05e1231.

| Finding | Disposition | Evidence |
|---|---|---|
| Neon 1: point_like false is a default, not a measurement | survives, fixed | shape_interval needs two recovered power injections; none recovered. The table states the shape rule as undefined. |
| Neon 2: local injected J compared with the whole-family observed J | survives, fixed | Sentence removed; the low-power explanation now names the local-versus-whole-family comparison. |
| Neon 3: near and far offset diagnostic missing | survives, fixed | Computed from offsets.npy and maxima.npz: 15 near and 372 far (Chebyshev, both sectors), medians 4.898 and 5.156, KS p 0.009; offsets retained as null-offsets.tsv. |
| Neon 4: "half recovery" is post-hoc | survives, fixed | Bound sentence now uses the record's own term (recovery at p 0.01). |
| Savant 1: covering radius not reported | survives, fixed | family.json covering: 0.133/0.229/0.405 px (S59), 0.178/0.308/0.542 px (S73), meets true |
| Savant 2: rule_failing 9 unreported | survives, fixed | 9 of 79,629,356 members fail the bounded 8-neighbor scan (4-parameter lattice); stated |
| Savant 3: merged meta shard [0, 1] | survives as documentation | null_merge_cmd writes shard [0, 1] for one whole pass; noted in Retained files |
| Savant 4: "three chunks both shards wrote" contradicts the disjoint split | survives, fixed | The sentence had no traceable check. Measured: merged dir 1,216 even + 1,215 odd chunks; all 1,216 shard-0 chunks cmp-identical to shard 0's copy |
| Savant 5: README cites p 0.01 counts for J-3 | survives, fixed | README gives J-1 (p 0.01) and J-3 (p 0.001, 0 of 16) separately |
| Savant 6: exclusion fraction is a lower bound | survives, fixed | qualifier added |
| Savant 7: "none were recovered" contradicts 1 of 16 | survives, fixed | stated per the shape rule's thresholds; orbit 2717 p = 0.002997 |
| Savant 8: third injection timing missing | survives, fixed | 239, 242, 211 s from narrow-inject.log |

## Advisor (last reviewer)

| Item | Disposition | Evidence |
|---|---|---|
| PR body still says 3 of 3 identical | survives, fixed | body rewritten from parity and cmp checks |
| Runtime seed row for #514 missing | survives; first documented as a gap, then closed after Codex 1 | see Codex 1: both indices are reserved rows |
| Retained JSON not read | checked | rg for local paths, scratch, user and host names: no match |
| T3 reader offer before the last pass | asked | question to the owner |
| meta.json parenthesis misplaced | survives, fixed | moved to the meta.json clause |
| Owner reader offer | no extra reader (owner, 2026-12-22) | question tool |

## Hosted Codex round (bd05e1231)

| Finding | Disposition | Evidence |
|---|---|---|
| Codex 1 (P1): indices 514 and 515 have no seed-ledger row | survives, fixed in 125e8eb6f and 3dc52882f | reserved rows name the results record as consumer; the reserved check parsed every row's file as Python and failed on a Markdown record, so literal detection now applies to .py files, as the scan does; the self-test admits a reserved row on a Markdown and a JSON record; --self-test (42 mutations) and --check (1328 literals) pass |

## Advisor on the post-Codex head

Sound. The checker change also lets the 65 reserved rows on JSON records skip a literal scan that the main scan never ran on them; the uniqueness, token and citation checks are unchanged. The owner's reader answer preceded the code change, so the offer is asked again for the new head.

## Delta readers (owner choice: grok and a free opencode reader), on 125e8eb6f..96146d6cf

| Finding | Disposition | Evidence |
|---|---|---|
| grok 1: "no file holds it in a seed position" is false | survives, fixed | narrow/meta.json holds `seed_value` 9792 and text_literals detects it there; the sentence names the file and the reason the scan omits it |
| grok 2: the reserved_values docstring says a JSON record holds no detectable literal | survives, fixed | the docstring states that scan() counts .py files alone; --self-test (42 mutations) and --check (1329 literals, after the merge of main) pass |
| grok 3 and Nemotron 1: a parseable file of another suffix (.pyi, .ipynb) passes the reserved check | boundary | scan() counts no such file before or after this change; the scanned directories hold no .pyi, .pyw or .pyx file, and the 18 notebooks hold no seed key; a wider scan is a separate change |
| Nemotron 2: a reserved row on .md or .json is admitted although scan() never counts it | refuted | the reserved section exists for consumers the scan cannot key, and the uniqueness, token and citation checks run on every row |
| grok 4 and Nemotron 3: --check was not run | answered | grok's copy held no git metadata; both commands pass in the git worktree |

Recomputed from the retained tables on the merged head: the null p, median, 95th percentile and range, the recovery counts, medians and ranges of the three injection tables, and the near and far offset medians.
