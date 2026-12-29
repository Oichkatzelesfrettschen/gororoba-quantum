# Reconciliation: handbook sources for the sector 59 column band

Change: prose in [post-gap-carrier-results.md](../../../evidence/tess-tglc-star-model/post-gap-carrier-results.md)
and one pointer sentence in two records beside it. The earlier passes on the results are in
[the post-gap-carrier record](../post-gap-carrier/reconciliation.md).

Three recomputations of every number in the merged results against the JSON files (Haiku agents, one per part)
found two misstatements, both corrected: the column variances of the weighted profile, and a median printed as
-9.83 for -9.835. One reported mismatch was refuted: the earlier sample gain of PG-1 is (27.5 - 27.5) + (32 - 28) =
4.0, as the results say.

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy (gemini-helium-medium) on e99ec1e41, "proceed" | The handbook gives no share for layer M1 | Fixed in ada455a91 |
| 2 | agy | "A seventh to a third" is nearer an eighth to a third | Fixed in ada455a91 |
| 3 | agy | The TESSreduce quotes were not supplied as local sources | Fixed: the paper's HTML, `cat_mask.py` and the list were downloaded and the quoted strings found; sections corrected to 3, 3.1 and 3.3 |
| 4 | The Advisor | Sector 19's track ends 8.5 columns from a strap, inside the radius used for sector 73 | Fixed: the distances are stated and the orbit-start columns named as not computed |
| 5 | The Advisor | The handbook's 8 to 10 percent holds at 1 micron | Fixed: "comparable to", with the bandpass named |
| 6 | opencode (iceman-free) on ada455a91, "proceed" | "Sector 19 has no offset bias" has no source in the change | Fixed: the after-gap common parts of sectors 19 and 73 are cited from bin-order-results.md, and the small part of sector 73 is stated against the hypothesis |
| 7 | opencode | The handbook gives shares by strap type, not by layer | Kept: the sentence says the handbook gives no separate share for layer M1 |
| 8 | A sweep for stale text | Three records still call the cause of the sector 59 bias open | Fixed in two with one pointer sentence each; the annulus record is closed in the work ledger and keeps its text |

| 9 | Codex hosted round on 889b546a8, one thread | The pointer in detector-falsification.md says the tables refute a field-wide surface; PG-5 fits a quadratic only | Fixed: narrowed to the quadratic surface, with higher orders named as untested; thread resolved |
| 10 | A Haiku check of the handbook quotes | "Reads as 974" stands inside a bullet marked documented | Fixed: labeled as an inference |
| 11 | The Advisor, closing pass | 12.71 over 0.19 is 67, where the text said 60 | Fixed |
| 12 | The Advisor, closing pass | The section numbers of the TESSreduce quotes were unconfirmed | Confirmed against the HTML: the multiplicative sentence lies in section 3 before 3.1, the mask in 3.1, the percentages in 3.3 |
| 13 | The Advisor, closing pass | The link check was claimed for the hosted lint job | Fixed: `scripts/check_markdown_links.py` run on the full checkout of the head |
| 14 | The Advisor, closing pass | The follow-up edited two closed notes | Fixed: this record is its own file, and the annulus record and the earlier review record keep their merged text |

The free pair returned one report: the first seat's variant had no route and its fallback ran.

Checks on the head: `python3 scripts/check_markdown_links.py` exit 0 (2815 files); `python3 ci/check_us_spelling.py origin/main`
passed; hosted lint, types and spelling green.
