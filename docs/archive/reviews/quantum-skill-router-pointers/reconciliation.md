# Review: pointers to the program-quantum-hardware skill (2026-12-09)

Read at branch quantum-skill-router-pointers. Tier: T2, from `workspace/review_tier.py`: scripts glob the edited notes' directories.

gororoba-infrastructure pull request 101 (merge fc6c2baf) merged the four machine skills into one router skill, `program-quantum-hardware`, with one procedure directory per provider. These edits make six lines in this repository name the router skill and its procedures.

Readers, on one brief over a copy that held the diff and the router's tree:
- codex on gpt-6.2-sol at medium;
- agy on gemini-4-neon-medium, which read the repaired diff;
- the Advisor.

| Finding | Source | Resolution |
|---|---|---|
| README said "one procedure per machine", but `ibm-heron` covers three machines and `quandela-belenos` covers two | codex | Fixed: "four procedures, one per provider" |
| The device-reference and tool-coverage claims around two edited lines lay outside the copy | codex | Boundary, checked: `ibm-heron/references/devices.md` holds one section per machine (ibm_fez, ibm_kingston, ibm_marrakesh). The "does not yet name these tools" sentence predates this change and keeps its meaning |
| Every name and path matches the router tree, and the text is public-safe | codex, agy | Survives |
