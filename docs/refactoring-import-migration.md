# Migrating imports after the GND refactor

For GND 0.7.0 and later, the [migration table](assets/refactoring-import-migration-0.7.0.tsv) lists each historical spelling alongside its migration target and observed first-party uses. Look up the complete import path. Each historical spelling has one migration target. The historical move column records the intermediate names. A row marked “keep current import” identifies a defining home that requires no migration. Two validation wrappers bind different rule IDs. Keep the corresponding SPEC or CONCLUSIONS rule ID when calling their common target directly.

<a id="checker-imports-in-070"></a>

## Retired checker imports

GND 0.7.0 removes the following 17 names from `gnd.checker`. Applications using GND 0.6.0 or later can use the standard-library imports below, so you can update the imports before upgrading.

| Names previously imported from `gnd.checker` | Replacement |
| --- | --- |
| `Any`, `Literal`, `NamedTuple`, `Protocol` | Import from `typing` |
| `Iterable`, `Mapping`, `Sequence` | Import from `collections.abc` |
| `dataclass`, `replace` | Import from `dataclasses` |
| `UTC`, `date`, `datetime` | Import from `datetime` |
| `CycleError`, `TopologicalSorter` | Import from `graphlib` |
| `MappingProxyType` | Import from `types` |
| `math` | Use `import math` |
| `annotations` | For the feature object, use `import __future__` and read `__future__.annotations` |

For example, replace `from gnd.checker import Mapping` with `from collections.abc import Mapping`.
The other 1,232 live historical spellings stay available, including the two validation wrappers.
The three checker cycle helpers retired under FU5 still have no replacement.
[Migration table from the advance notice](assets/refactoring-import-migration.tsv) · [Retirement decision](https://github.com/vasiloglou/gnd-public/issues/297).

## Finding a patch target

For an ordinary import, use the migration target. For a test patch, locate the module that looks up the object at call time. A function imported into a module retains that module's binding when a different namespace is patched. For example, the conformance test patches `gnd.conformance.service.model_file_sha256`, where the consumer reads it. Session publisher patches target `gnd.exp.session_runtime`. Keep façade patches for callers that intentionally look up the façade dynamically. The patch columns list possible sites to inspect before changing a test.

The table covers the 847 literal inventory rows, the 479 RF4 named moves, and the 47 RF8 predecessor imports. A symbol may appear more than once. Each row shows the release disposition. Import/use and patch columns report static observations in the package and tests. This scan includes aliases, literal patch paths and common module/attribute patches. Dynamic lookup, local shadowing, platform-specific behavior and external users require separate inspection before retirement. A dash means the scan found no site. Third-party users may still depend on that name.

Reproduce the table from the repository root with `uv run python .gnd-planning/milestones/public-import-retirement/evidence/RI2/migration.py`. The [previous PyPI release commit](https://github.com/vasiloglou/gnd-public/blob/4fa91552/docs/assets/refactoring-import-migration.tsv) retains the exact table distributed with the notice. For the compatibility history, see the [original inventory](https://github.com/vasiloglou/gnd-public/blob/83777050/.gnd-planning/milestones/code-refactoring/notes/shim-inventory.md).
