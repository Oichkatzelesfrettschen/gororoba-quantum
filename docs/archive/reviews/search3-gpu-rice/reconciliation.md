# search3 GPU medians, Triton partial sums and core prefetch: review reconciliation

Readers: agy on gemini-4-neon-low (4 findings) and opencode-go/subq-savant-1.4-free#high (11 findings), both on head
6d55be650 with brief.md beside this file (the readers' copy, with local paths replaced by repository-relative ones). Three findings overlap, so 12 are distinct. Each disposition is checked against
the source.

| # | Reader | Finding | Disposition |
|---|---|---|---|
| A1, S6 | both | The prefetch worker issues CUDA work from a second host thread without a stream or sync guard | survives as a documentation gap; no race. A preparation's CUDA work (window and box medians) and the scoring kernels share the device default stream, which PyTorch keeps one per device for every host thread, so kernels run in issue order. A preparation hands over host arrays only, each read back by a synchronizing copy. A comment in search_cores states the rule. |
| A2, S4 | both | assert_same_files compares maps and float cells within 1e-6, not bit for bit | survives; fixed. Each npz array is compared by dtype, shape and bytes, and each table cell as text. |
| A3, S8 | both | A repeated core under prefetch is prepared twice: preparation_units checks for the core file before the earlier unit writes it | survives; fixed. preparation_units walks dict.fromkeys(cores). test_a_repeated_core_is_prepared_and_written_once_with_prefetch fails before the fix (3 != 2 preparations) and passes after. |
| A4 | agy | assert_array_equal on the search maps equates -0.0 and +0.0 | survives; fixed. The maps are compared by dtype, shape and bytes. |
| S1 | Savant | torch is absent from requirements.txt and ci/requirements-ci.txt, so the new tests error at collection in the hosted tests lane | survives; fixed. The batched and prefetch classes skip without torch, and PartialLogicTests skips without it. Under an import blocker for torch and triton the three files report 23 passed, 23 skipped. Their coverage runs on a torch host only. |
| S2a | Savant | _gpu_nanmedian averages the two middle samples for an odd count too, which overflows above 2**1023 where numpy takes the middle sample | refuted. numpy 2.5.5 nanmedian along an axis shorter than 600 takes the masked-median path, which sums the two middle samples for an odd count as well: on columns [1e308, 3e307, 1e308] it returns inf, the GPU route's value. Only at 600 or more samples does it take the middle sample (601 copies of 1e308 give 1e308). A stage 3 window holds fewer than 600 bins, so the GPU formula equals numpy there bit for bit. An odd-count change was tried and reverted: its test failed on numpy's own overflow warning. |
| S2b | Savant | V4 and the stage 2 background now need CUDA, since gpu_clean_cube sends the cube to the device | survives; fixed. window_clean() returns gpu_clean_cube with a CUDA device and clean_cube otherwise; the two return equal arrays (WindowMedianTests). test_window_medians_take_the_gpu_route_only_with_a_cuda_device covers both routes and an absent torch. |
| S3 | Savant | The partial-sum tests never show that the Triton route ran | survives; fixed. Both tests wrap build_partials and assert zero launches on the loop route and at least one per chunk (or per search) on the kernel routes. |
| S5 | Savant | Every moved-stage equality test is CUDA-gated, and the V4 CPU test patches gpu_clean_cube | boundary for the gating, since a GPU equality test needs a device; fixed for the patch, which now replaces window_clean, so the CPU route is the one stage3_background calls. |
| S7 | Savant | _print_progress labels a single-member group "shared preparation" and double-counts preparation time under prefetch | survives in part; fixed. The shared line prints only when the preparation serves more than one member. The seconds are each stage's own time, by design; the docstring states that under prefetch they overlap and their sum exceeds the wall time. |
| S9 | Savant | matched_filter uses a bare ThreadPoolExecutor and bypasses parallel.py | survives in part; fixed. The thread count is bounded by parallel.workers(). Threads stay, not parallel.ordered_map processes: scipy.ndimage.correlate releases the GIL and each bin writes its own slice of one output array, which a process pool would copy. The docstring records the reason. The gate runs each test in one slot (GOROROBA_WORKERS=1), so the thread-route tests pin parallel.workers at 16, and test_the_process_budget_bounds_the_thread_count checks the single-call route under a budget of 1. |
| S10 | Savant | The bounded-queue test relies on a 0.5 s sleep | survives; fixed. The test waits up to 2 s on the third core's start event and requires that it stays unset. A worker free to run ahead sets it within that wait. |
| S11 | Savant | The test counter's += is not atomic across the worker and scoring threads | survives; fixed. One lock guards every count. |

Dispositions: 12 distinct findings in 13 rows, since S2 holds two claims. Eight rows are fixed in full (A2, A3, A4, S1,
S2b, S3, S10, S11); S7 and S9 are fixed in part with the remainder stated; S5 is a boundary for its gating and fixed for
its patch; A1 is a documentation fix with no race; S2a is refuted.

Validation on the resolved tree, build-host RTX 4070 Ti behind the shared GPU lock: tests/test_tess_blind_search.py,
tests/test_tess_blind_search_ccd.py, tests/test_tess_search3_batched_modes.py and tests/test_tess_search3_prefetch.py,
66 passed, 0 skipped. With torch and triton imports blocked, the last three files report 23 passed, 23 skipped. ruff
format, ruff check and mypy (ci/pinned_tool.py) pass on the six changed files.
