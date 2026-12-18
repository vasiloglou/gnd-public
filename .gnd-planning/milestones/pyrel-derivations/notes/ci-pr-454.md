# PR 454 · default test lane follow-up

The first Ubuntu and macOS regression jobs (run 50228765989) failed twelve tests with missing-runtime. The two affected test functions require a refusal before native execution. They had selected the optional interpreter even though the default lane does not install it. Use the current Python interpreter as in the existing static-refusal tests and retain the refusal and no-launch assertions. Native tests still require the pinned runtime.

On beast-3, an isolated checkout without the optional PyRel interpreter reproduced all twelve failures. After the test-only fix, the default PyRel module reported 102 passed and 24 native tests deselected. The affected selection reported 620 passed and 25 deselected. Ruff matched the approved 116-finding baseline byte for byte. The qualified adapter and the benchmark inputs and outputs at f1dcbff8 are unchanged. The five valid close opinions apply to that application candidate.

The GitHub draft remains tied to milestone 29. #443 remains open.
