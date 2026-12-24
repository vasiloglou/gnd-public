# Close gates at 73b1253a, December 23, 2026

| Command | Exit | Output |
|---|---|---|
| `uv run pytest -q --tb=short tests/test_trace_tool_compatibility.py tests/test_trace_vectors.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py tests/test_exp_session_e2e.py` | 0 | 342 passed in 44.09s |
| `uv run pytest -q --tb=short tests/test_documentation_tutorials.py tests/test_release_docs.py` | 0 | 114 passed in 121.57s (0:02:01) |
| `uv run --group docs zensical build --strict && uv run python tools/check_docs.py site` | 0 | 21883 local links/assets/anchors checked |
| `uv run pytest -q --tb=short tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py` | 0 | 416 passed, 1 deselected in 75.81s (0:01:15) |
| `uv run pytest -q --tb=short tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_gate_guard_list.py` | 0 | 527 passed, 1 deselected in 233.88s (0:03:53) |
| `uv run python scripts/test_affected.py --base e01a5120` | 0 | 472 passed in 272.08s (0:04:32) |
| `uv run ruff check` | 1 | Found 116 errors. None names a file this milestone added or changed. |
