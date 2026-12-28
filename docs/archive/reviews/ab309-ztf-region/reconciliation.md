# Review reconciliation: whole-region ZTF search of the AB309 box

First reader: agy, gemini-4-neon-high, on the host in a detached worktree, on the brief beside this file, at commit
76ae8e272 (fourteen findings; the run ended with exit 5 because a concurrent worktree creation wrote branch tracking
entries to the repository configuration, and the report was complete). Second reader: OpenCode Zen, iceman-free, on a
second-pass brief that carried the dispositions below and asked for the derivation, the weakest prediction and what is
missing, at commit 9edc2da48 (exit 0, five findings). Raw reports are in the ignored local review directory of the
primary checkout.

## First reader

| Finding | Disposition | Evidence and fix |
|---|---|---|
| A1. An archive field or a cutout name can leave the fetch directory | survives, fixed | `Fetcher.get` refuses a name whose resolved path leaves the fetch directory before any open; every archive field passes an allow-list pattern in the name, the URL and the plan; tests with a traversal name and a hostile field |
| A2. `replay` reads the region without the arming flag, and `veto_scores` lacks the translate 0 guard | survives, fixed | `replay` takes `--arm-region` and refuses without it; `veto_scores` takes the armed flag; a test for each |
| A3, A4. Nine mutations leave the tests green | survives, fixed | Tests for the response-size limit, the seed of the night permutations, the bilinear weights in y and in the weight map, the 5 sigma clip in both places, the 0.8 coverage gate, a failing vetting line, the veto drop mask and the masked-controls comparison; each mutation fails one of them |
| A5. Two workers can pass the byte cap together, and a body that fails its content check stays at the final path | survives, fixed | Bytes are reserved under the lock before the read; a body is written under a temporary name and renamed after its check |
| A6. `plan`, `family` and `fetch` fail on a clean directory in the documented order | survives, fixed | `family` no longer reads the plan; the usage text states the order |
| A7. mypy fails where numba is installed | survives, fixed | The optional import type-checks under both interpreters |
| A8. Four numbers of the results note disagree with the retained files or have no retained source | survives, fixed | The q99 of 0.2542, the two coverage values with what each measures, the r 23.62 recovery against both bars, and a retained source for each remaining number |
| A9. "Odd" and "even" translates are not the parity of k | survives, fixed in the text | The note and the docstring list the fourteen k of each half |
| A10. The note does not say what `replay --check` compares | survives, fixed in the text | The Replay section lists the compared files and the retained copies that no command recomputes |
| A11. The 1 in 15 level assumes exchangeable translates | survives, fixed in the text | Limits name the coverage of translate 0 against the odd translates and the background boxes and reference stacks that neighbors share |
| A12. `largest_left` is read before the last listed place | survives, fixed | Recomputed after the last place, with a test of more sources than the limit |
| A13. The key `flux_over_catalogue` uses British spelling | boundary | The retained `clean.json` holds that key; a rename breaks equality with the retained file |
| A14. The night permutations reuse the seed of another search | survives, fixed in the text | Limits say that the retained read and its rules fix that value and that a new search takes a fresh draw |

The full read was rerun on the head after these fixes: `replay --arm-region --check` reproduces the retained read, and
`inject` and `rehearse` agree with the retained files to 0.001.

## Second reader

| Finding | Disposition | Evidence and fix |
|---|---|---|
| B1. `threshold_of` and `distinct` have no test: the largest control maximum can become the smallest, and the 10 arcsec separation can go, with the tests green | survives, fixed | A test of the largest maximum of the odd translates and a test of the separation; both mutations fail |
| B2. The order of a night's frames under the night permutation is unpinned | survives, fixed | A test holds that the frames of a night take the source night in order; the mutation that maps every frame to the first fails |
| B3. `threshold_of` drops an odd translate under 0.9 coverage silently while the note states fourteen controls and 1 in 15 | survives, fixed | The function raises unless all fourteen odd translates are admitted. The three retained passes admit fourteen each (smallest share 0.949), so no retained value moves. The rules file of the read speaks of the admitted odd translates, so the code is now stricter than the rule written before the read: a pass the rule would bar at a lower level is refused |
| B4. `inject` measures with the region mask on while the read runs unmasked | survives, fixed in the text | Limits state the difference in mask state and translate and name an injection inside the unmasked region as the missing control |
| B5. The host allow-list is a string-prefix test | refuted, pinned | Each named prefix ends in a slash after the host, so a host suffix, a userinfo form, plain http and a port all fail the test; a test now holds the four forms for requests and redirects, and removing one closing slash fails it |

The reader recomputed five numbers of the note from the retained files and confirmed each, and found no local path,
host name or session wording in the added text.

## Last reviewer

The Advisor read both tables against the code and the retained files. It confirmed the nineteen dispositions, among
them the refutation of B5, and asked that the row of B3 record the difference between the guard and the rules file,
which it now does.
