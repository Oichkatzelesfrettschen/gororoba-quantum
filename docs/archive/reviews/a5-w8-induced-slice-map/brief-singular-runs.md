# Brief: red-team the need for two long Singular runs on W8, and decompose them

Read first: the workspace `AGENTS.md` (the directory above the primary checkout), then this worktree's `AGENTS.md`, `docs/runbooks/computer-algebra.md` and `docs/runbooks/compute-flags.md`. You are a red-teamer and a planner: argue whether each run is needed, and if one is, decompose it into fast pieces. Work read-only: change no file (print your report as your answer); run no Singular, Sage or Python job longer than 2 minutes, and none on this host beyond a quick read (this is the owner's interactive build host); never commit, push, submit to a provider or start a cloud resource; spawn no subagents.

Material: this worktree (branch a5-w8-induced-slice-map, PR 1091) on origin/main. The ledger is docs/evidence/a5-exceptional-fibers/ledger.tsv.

## Run 1: the W8 -> N+ header degree-2 relations

The header-slice inputs are docs/evidence/a5-exceptional-fibers/working/build/inputs/p32009-r10754/w8-np.sing and p32029-r9115/w8-np.sing. No W8 -> N+ header relation file is retained. PR 1091 checks the weight-slice-to-header map at N+ against the image of the N- header ideal under the sign vector of witnesses.jsonl, and finds G_wp = diag(r) G_wm diag(c) over Q(i), so the N+ check is the sign image of the N- check (docs/evidence/a5-exceptional-fibers/working/runs/w8-induced-slice-map/README.md, "Scope"). A5-560 measured the W8 -> N- degree-2 relation run at p = 32057 at 1 h 52 min, 6.8 GiB.

Claims to justify or falsify:
1. The run adds evidence beyond the theorem A5-013/A5-025 (the automorphism phi exchanges N+ and N- and preserves W8). Falsifier: an argument that the N+ header ideal equals the sign image as a consequence of A5-013 plus the header construction (nullity16_basepoints), making the run a determinism check only.
2. If it is worth running, the degree-2 relation computation decomposes: the relations of degree 2 are the kernel of a linear map on the 300 products G_a G_b modulo J + m I^2, and the torus or sign grading of the basepoint stabilizer splits that system into independent blocks. Falsifier: a coupling between blocks. Name the grading from the files (generator weights, A5-254, the weight-slice producer docs/evidence/a5-kernel-attachments/weight_slice_fiber_relations.py), the block sizes, and the expected cost per block.

## Run 2: the stalled unit-replacement Rees cells (A5-713)

docs/evidence/a5-weight-slice-unit-cells/w8-12h/ (README and .sing files): satstd reaches 1,524 generators in about 5.4 h, then the colon iteration by u does not stabilize in 6.6 h. The four cells are two computations (README of that directory). A5-066 and A5-475 already prove F(I) = k[y]/K for W8 by other routes.

Claims to justify or falsify:
3. The run is not needed to decide the W8 fiber cone. Falsifier: a statement in the ledger or status note (docs/notes/topics/a5-exceptional-fiber-status.md) that only this route decides.
4. If it serves another purpose (an independent route, a test of the unit-replacement method), it decomposes: by the weight grading (wp ordering), by modular or multi-modular runs, or with another engine (msolve, passagemath-singular, Sage, Macaulay2). Name the cheapest decomposition and its falsifier.

## Hosts

Run plans only on: ALIENWARE WSL (owned; 47 GiB visible), the free OCI mesh hosts, Kaggle CPU sessions (free, under 12 h), and the cheapest Azure/AWS/GCP machines (any paid machine needs the owner's approval of a written case, so name instance type and expected cost). The host chart is gororoba-infrastructure hosts/README.md if readable; otherwise name hosts by class.

Report ranked by consequence, every claim tied to a file:line, a ledger row, or a command with its output, marked proved, computed, measured or hypothesis. For each run give a verdict (needed, not needed, needed only as X), and for each needed run a decomposition with block count, per-block cost estimate and its evidence, host, and falsifier. Print it as your answer, under 150 lines.
