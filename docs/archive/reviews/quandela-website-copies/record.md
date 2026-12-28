# Review record: two copied pages of www.quandela.com leave the repository

Tier T3. Pull request 1476, readers on 2026-12-25.

## agy on gemini-4-neon-high, the first commit

| Finding | Disposition |
|---|---|
| the digest that `docs/SOURCES.json` cites is that of the fetched page, and `removed-copies.json` holds only that of the copy | Fixed: the two rows carry `html_sha256` |
| the summaries of section 7 leave out "or required by an applicable legal exception" and say "prior", a word of the French text | Fixed in the script, the README, the roadmap note and both fields of `docs/SOURCES.json` |
| one removal date at the top of `removed-copies.json` beside dates in two rows | Fixed: each row carries its date |

Tried without success: another copy of a page of the website or the portal in 48,163 tracked files; a digest, date or address that differs from the deleted manifest; a script or test that needs the folder.

## opencode-go/iceman-contributor-free, the same commit

It fills the seat of the paid DeepSeek row, whose weekly allowance was spent.

| Finding | Disposition |
|---|---|
| the table of `docs-audit.md` still lists the folder | Boundary: the audit is an inventory of the tree on its own date and also lists `guide/`, which left on 2026-12-24 |
| the summaries of section 7 leave out the legal exception | Fixed, as above |

## The Advisor

| Point | Disposition |
|---|---|
| two fields of `docs/SOURCES.json` keep the old wording | Fixed |
| `docs/evidence/quandela/explorer-offer-2026-12-22.json` quotes a script file of the account page | Boundary: four short quotes with source and digest, which pull request 1420 keeps; no page is copied |
