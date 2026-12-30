# Review: quasar and line errors, disagreeing disks, the PO175 map rule

Two local readers read the change in turn, the second on the head that resolved the first. Each ran the tests and replays. Tier T3.

| Reader | Commit read | Verdict |
|---|---|---|
| agy, Gemini 4 Neon high | `be59ad09a` | fix first |
| opencode, DeepSeek 4.1 Flash high | `be2e6fcd9` | fix first |

## First reader

| Finding | Disposition |
|---|---|
| The effective number of maps is held at the map count | Boundary: that widens the interval of the pass rate; stated in the results |
| The rejected chance maximum counts neighboring maps as independent | Fixed in `be2e6fcd9`: the record keeps the rule's verdict and the text reads the cause as open |
| Live bins come from the strip and not from each crop | Refuted: no bin is live on the strip and empty in the crop, over 54 centers of 59-1-4 and 97 of 73-1-3 |
| Nineteen sources share one filtered strip | Refuted: one source planted alone reads z 3.2812 against 3.2814 |
| Static structure is rejected on one flag of three | Fixed in `be2e6fcd9`, in the text; the rule is the registered one |
| The moving plant fires the light flags | Boundary: a quiet flag still rejects; the text says that a firing one would not assign |
| The reason given for the missed jitter plant is wrong | Fixed in `be2e6fcd9` |
| The count-file reader accepts bad channels, net spectra, correction files, skipped channels and other cases | Fixed in `8500c3659` |
| The adoption rule leaves out item Y | Fixed in `8500c3659`; the outcome is unchanged |
| `calibration.json` holds the pair statistics of the earlier error | Fixed in `8500c3659` |
| Energy errors are 7 to 8 percent off in the outer quarters | Fixed in `be2e6fcd9` |
| A straight gradient passes as rotation; warps are called D by agreement | Fixed in `be2e6fcd9`: stated as limits |
| The moved center drops most of the field, and one quoted move was another | Fixed in `be2e6fcd9` |
| The code of the adoption rule was written after the pairs were read | Fixed in `8500c3659`: stated; the rule itself came before |
| The off-edge share leaves out the crop value | Fixed in `be2e6fcd9` |
| The addendum counts four missed controls, the results five | Boundary: the committed prediction keeps its bytes; the fifth is the moving plant |
| An empty template returns zeros | Fixed in `8500c3659` |
| The runbook miscounts FFT lengths and repeats two rules | Fixed in `be2e6fcd9` |

## Second reader

| Finding | Disposition |
|---|---|
| Five mutants pass the tests: the clamp, the order checks, item Y on one model, the sign of the drop, and the byte equality of the scan | Fixed: a test for each |
| The quarter values and the neighbor correlation are in no record | Fixed: the quarters are in `energy-scatter.json`; the correlation is out of the text |
| The single-source and moved-center readings are in no record | Boundary: both are marked exploratory where they stand, and no verdict rests on them |
| Two general statements of the runbook are false (inputs of one value; median against root mean square) | Fixed |
| The profile error has a tail that S4 does not test | Fixed: stated |
| All intervals draw from one seed | Boundary: each interval is valid alone; the shared draws are stated in the limits |
| `POISSERR = 0` passes; header QUALITY and background files are untested | Fixed |
| The record rejects a chance maximum, and the text reads it as open | Boundary: intended; the text gives the reason |
| "On that failure" in the disk prediction can be misread | Boundary: the committed prediction keeps its bytes; the README states the 6 of 40 through its limits |

A check that followed the second reader found one more error of ours: the disk record named [O III] in the MaNGA files as a second tracer.
Those files give all lines of a spaxel one velocity (largest difference 0.0 km/s over 376 spaxels). The sentence is corrected.

## Last reader

The Advisor read the head that resolved the second reader.

| Finding | Disposition |
|---|---|
| The measured rule was not shown to equal the registered one at the target | Refuted by replay: at offset zero it reads 4.483384 at (1.0, 4.0) with 0 of 64 controls reached in sector 59, and 3.184364 at (0.5, 0.0) with 24 reached in sector 73, as published |
| The fresh fits came from the scan before the transforms were reused | Refuted by replay: a new scan of all fresh files gives the same bytes, and so does the held-out evaluation |
| With item Y failed, the rule would ship a model that no run tested | Fixed: it stops |
| The flux explanation of the quarters is in no record | Fixed: removed |
| The disjoint control sets stand only in the record | Fixed: 1 of 19 and 1 of 17 stand beside the rate |
| "Vector lanes" is an inference; the FFT functions were not imported by name | Fixed |
| The planted runs of the filter drop span a merge of main | Boundary: the merge touched `tess/blind_search.py`; after it, one source planted alone reads z 3.2812 against the recorded 3.2814 of all 19, and the target replays exactly |

After the hosted request, ten Haiku agents checked the new text against the records and ran follow-up computations. Four statements changed: the wording of
the H-alpha cut, the file that holds the quasar error, the FFT length counts (now all 182 lengths), and the chance maximum, whose
independent count is now measured. Findings that misread a source were refuted against it.

## Hosted round

Codex read `2258c5040` and made one finding.

| Finding | Disposition |
|---|---|
| `develop` validates its seven independent candidate models in series, against the rule for CPU-bound items | Fixed in `be1b38b67`: they map through `parallel.ordered_map`; 8.6 s on six workers against 17.9 s in series, and the record keeps its bytes |

The first reader's wrapper reported a changed tree. The change was a branch entry that another session wrote to the shared git configuration;
the reviewed files were unchanged.
