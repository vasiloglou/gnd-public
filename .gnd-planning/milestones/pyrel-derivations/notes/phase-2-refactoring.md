# Phase 2 refactoring review

Keep the preflight shape check separate from typed admission. The former rejects nonlinear recursion without starting the worker. The latter identifies the asserted edge and recursive atom by fact type, then proves binding direction, active domain and work bounds. Reversing the order of equivalent body atoms had incorrectly changed admission. A regression now checks this distinction.

Keep the isolated runtime limited to one batch. The one-shot process transports allowlisted failures. Preserve the shared API request limit of 64 by reading the 200 Python answers in four groups under one preparation. The benchmark labels structural process and copy counts separately from observed public calls. Keep the test oracle independent. The dynamic query successor records changed reads with no new layer allowance.
