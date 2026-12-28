# Brief: TESS outer grid, radial sheets, bin widths and trailed kernel (gororoba-quantum, branch tess/radial-sheets-and-slab6)

Read first: the workspace/AGENTS.md, then the worktree/AGENTS.md. Work read-only: edit no tracked file and add no file to the worktree; never commit, push or stash; start no cloud resource, send no provider job, read no provider account, and spawn no subagents. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.netrc, any auth.json or .env) and nothing of the private documents repositories. Your own checks use one process, under 4 GB and under 2 minutes, with scratch files under TMPDIR; run Python with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096.

Material: the git worktree the worktree at commit eaa0be460bfd1d4424f2afa55848eb28eff0298c. Read git diff origin/main...HEAD.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. demodulated_track_bank_px builds the integer shifts of tangential and radial velocities inside the escape ball with solar gravity to second order. Falsifier: a sign, frame, projection or unit error, or an admissible velocity the lattice omits.
2. dyadic_blind_search_stack equals shift_sum of both images on the core pixels, and evaluate_dyadic_track_tree is unchanged from origin/main. Falsifier: a difference above 1e-12, or a diff in that function.
3. trailed_psf_kernel and analytic_trail_snr_fractions are right, and the explanation of their 3.8e-3 difference in roadmap-r01-r05-results.md (sampling at whole pixels, 2 exp(-pi^2 0.8^2)) is right. Falsifier: your own derivation or a finer grid that keeps the difference.
4. The defaults keep every earlier result: 180 minute bins are bit-identical in field_reader and ffi_field, and no caller on origin/main changes behavior. Falsifier: a caller or a default that does.
5. The criteria in the record follow the registered text of PREDICTIONS-roadmap-r01-r05.md, the two failed predictions are stated as failed, and both departures from the registered text are named. Falsifier: a softened, missing or moved threshold, or an unnamed departure.
6. _core_peak_snr reads the same sums as shift_sum on the 7 x 7 core. Falsifier: a track or pixel it leaves out.

Report each finding with file and line, a severity, and the command and output behind it. Name also the weakest prediction and what is missing. Close with the last line VERDICT: proceed or VERDICT: fix first.
