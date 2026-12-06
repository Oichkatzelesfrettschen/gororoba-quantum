# Branch sheet of the Cataldo root count (PR 1180): local review

The standing reviewer pair (codex `gpt-daybreak-blue-latest` at medium, agy `gemini-4-neon-medium` as red team) read one
brief that covered PRs 1179 and 1180, at head 14b63cc93. Both changed no file; each ran exact-arithmetic `python3 -I -c` checks under a second. Both confirmed the values from
`continuation.json`: the last accepted step and both rejected C = 82/25 steps have principal roots within 1e-8 of
Re(s) = 0 (codex proved it from (Re sqrt(-a + ib))^2 < b^2 / (4a)). The Advisor read last.

| Finding | Reviewer | Disposition |
|---|---|---|
| "Every contour enclosing the root and its conjugate crosses the cut" is false for a non-convex contour that winds around the branch point | codex, agy | fixed: the claim names convex contours, as the rectangles of the continuation script are |
| The cut of the outer root is the ray s^2 < (beta - gamma^2 / 4) / alpha from the principal square root in `_starts`, not the negative real axis by construction | codex | fixed: the section states the ray and its source |
| The contour claim then rests on the endpoint (beta - gamma^2 / 4) / alpha, which no record holds; "leaving the region the continuation tracked" misnamed the Re(s) > 0 route | Advisor | fixed: the endpoint was computed (-2.38e-6 at l_out = 2000, -2.40e-4 at l_out = 200, right of both roots), so the crossing holds at both steps; the misnaming is removed |
