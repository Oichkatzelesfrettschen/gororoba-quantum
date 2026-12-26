# Review record: the folder of open plans and its checks

PR 1505 moved the plans that are not closed to `docs/state/plans/open/`. PR 1513 repairs what a review after that merge found. Both are tier T3.

## PR 1505

agy Helium, a free opencode reader and the hosted Codex round read 786857998. agy Neon, the reader the T3 tier names, read the merge 44077e167 afterwards.

| Finding | Reader | Disposition |
|---|---|---|
| the link check hides links that no longer open | hosted Codex | Fixed in c85282b97 |
| a plan that moves during a reading can be missed | hosted Codex | Fixed in c85282b97: the files are listed again |
| the link check accepts a digest that stands anywhere in a plan | agy Neon | Fixed in 05081159a |
| a plan deleted in the working tree stops the link check | agy Neon | Fixed in 05081159a |
| `load` ignores a plan in a third folder | agy Neon | Fixed in 05081159a |
| `tree_records` keeps one of two files of a plan | both agy readers | Fixed in 05081159a |
| a power loss during a move can lose the plan | both agy readers | Fixed in 05081159a: the file and its folder are synced |
| a reading during a live move refuses a healthy plan, or misses one that moves twice | agy Neon | Boundary: run the reading again |

## PR 1513

agy Neon, a free opencode reader and the hosted Codex round read 05081159a. The hosted round has no findings. The Advisor read the same head.

| Finding | Reader | Disposition |
|---|---|---|
| `pins` accepts any object with `ref` and `sha256` | agy Neon, opencode | Boundary: the plan schema allows such an object only as evidence, and `plan_tracker.py check` reads every plan |
| a file that holds no object passes `load` in any folder | agy Neon, opencode | Boundary: `check` refuses it, tried with such a file |
| two files with different names and one id pass `tree_records` | agy Neon | Boundary: `check` refuses an id that differs from the file name |
| symbolic links and quoted names escape the listing | agy Neon | Boundary: the tracker writes neither |
| a new `open/` folder is not synced in its parent | agy Neon | Boundary: git holds the closed file |
| the tests run were too few, and the text overstated the pin rule | Advisor | Fixed: 133 tests of six files pass, and the text is narrowed |
