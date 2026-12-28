# Campaign registration findings

Every local pass reads b11762ca238c51a0d9e1f5b7e901329e99b1f627.
The acting review checks scope, name validation and teardown. Neon high
reads first. Its state monitor flags an unrelated branch tracking update.
The detached commit and clean files agree before and after the read.
Iceman reads the second pass at its available effort. Big Pickle exhausts
its free quota and Sonnet high through agy fills that seat.

| Reader | Challenge | Acting Advisor ruling |
|---|---|---|
| Acting review | Reuse might suppress the name guard or leak into another case. | Refuted. Both walks resolve the module attribute. The first call per key runs the guard at experiments.py lines 561 to 573. The probe verifies the original function identity after teardown. |
| Neon, Iceman, Sonnet | A second construction could return a different name. | Boundary. The test checks membership and uniqueness. It loses incidental repeated construction. Injecting a duplicate into either walk separately still fails its assertion. |
| Iceman | Four default entries plus 37 campaigns would give 41 keys. | Refuted. The comprehension at experiments.py line 511 adds three entries from designs.py line 38. The trace counts 44 distinct names in both versions. |
| Neon, Iceman, Sonnet | Call count cannot predict runner headroom. | Confirmed. One instrumented CPython 3.14.7 pair takes 10.33 and 5.92 seconds for 81 and 44 builds. The full workflow measures the shared runner. |

The acting Advisor accepts the test-scoped change. All 26 adjacent cases
pass with warnings fatal. The production registry and time limit retain
their original behavior.
