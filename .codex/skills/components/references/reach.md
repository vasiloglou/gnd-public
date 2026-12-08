# Python reachability

Use Python 3.11+ for the command and an interpreter with the GND Python API for inference. The tested GND revision is 391db8dea8f0fd488d1e07fce7fae34d3579bb52. The worker parses checkout source without importing it. A catalog is optional.

```sh
.devtools/bin/dvt-python scripts/components_index.py --root . reach forward --entry package.worker:main --gnd-python /path/to/gnd-env/bin/python
.devtools/bin/dvt-python scripts/components_index.py --root . reach reverse --console my-command --target file:src/package/template.py --gnd-python /path/to/gnd-env/bin/python
.devtools/bin/dvt-python scripts/components_index.py --root . reach candidates --profile production --gnd-python /path/to/gnd-env/bin/python
```

By default the worker reads Python under src/ if present, otherwise the checkout root. Repeat --source-dir to choose disjoint import roots. Use --entry module:function, --console NAME, or --script checkout/relative.py. The default entries come from project.scripts. Each root has its own GND population. A script query includes its main guard. Forward and reverse support --target, which is required for reverse. Use module:<module> for a module initializer. Sites use checkout-relative paths, one-based lines and zero-based UTF-8 byte columns.

A path describes a possible invocation or file dependency under the bounded source model. Inspect the sites and the reachable gaps together. A path through a positional dataclass callback includes its construction, field declaration and invocation. The supported constructor has ordinary positional fields and the standard dataclass initializer. Dynamic attribute access can invoke a property and contributes a gap. Conditional retention of a registry handler preserves the distinction between obtaining a callable and running it.

Candidate reports include `"advisory": true`. Review the source and the reported gaps before removing a definition. The inventory covers module-level Python functions and indexed source files. Results distinguish selected paths, other profiles, observed execution, conditional retention, and qualified absence. An absent path alone gives insufficient evidence for deleting a definition. Exit 0 means GND completed the requested inference. Exit 2 returns an incomplete report for a missing input, unsupported evidence or incomplete inference.

Supply --context FILE for project-specific declarations. The JSON object has version 1 and optional arrays. A profile has name and entries (module:function identifiers). An observation has definition and snapshot (the exact source digest from a report). Each declaration identifies a callable and site inside it in the report's source-span format. Register and read declarations have operation and registry, and register also names handler. A loader declaration has operation equal to loader, a zero-based integer path_parameter and a boolean executes_python.

## Dispatch context suggestions

Add `--suggest-context` to a reach query to group unique gap rows by kind and frequency. Each
row is distinguished by its root, owner, site and reason. Two reasons at the same span stay
visible. In a committed project, `reach_upgrade.py inspect --project . --target REF` lists
selectable commands. Add `--dispatch-root COMMAND` to analyze that root in the inspected
commit. Use `--gnd-python` to select the Python environment with GND.

Suggestions identify a literal module table entry or a recognized decorator application and a
matching direct lookup call. The context contains register and read declarations with exact
source spans. A register declaration may use `module:<module>` for module initialization.
Use the proposed object as a `--context` file to run the same query. When the initializer
and lookup are reached, the analysis can show `conditionally-retained`. Duplicate keys, unmodeled writes and visible table or factory escapes leave the lookup unresolved. Dynamic `getattr` and other unresolved calls
remain in the gap report. See the repository’s `examples/dispatch-context` for both forms.


Console entry points may include packaging extras. This inventory covers module-level callables. Selecting a class-method entry reports incomplete. A package initialization implied by a selected entry cites the entry location. Conditional call paths cite the controlling test. Registry declarations require a source site referring to the named handler.

The extractor follows explicit calls in synchronous and asynchronous `with` items in source order. Implicit context manager entry and exit contribute a gap, and the value bound by `as` is unknown.

A path through a function wrapped solely by the standard-library functools.cache can enter the body on a cache miss. The cache_miss_sites field cites the corresponding decorator spans. Match guards and case bodies contribute possible paths with pattern and guard spans; captured values and implicit pattern operations can remain unresolved.

The worker tracks a function separately for each distinct tuple of modeled argument values. Public results identify the function and cite the call sites for one consistent path. Equivalent bindings share work, including recursive calls. Reaching the 1,000-context bound makes the report incomplete.

Ordinary try statements carry agreed local bindings from the successful body and else suite and from handlers that can continue. Explicit transfers and direct calls to a plain synchronous helper ending in an unconditional raise with no return or yield can exclude an exit. Conflicting bindings, interrupted assignments and exception aliases can remain unknown. Cleanup runs with conservative inputs. Exception selection and exception groups remain gaps.

Reverse queries request witnesses for the selected target, including a separate load witness for file targets and the premises of any matching registry declaration. They list gaps from reachable invocation owners directly, so the number of distinct gap sites can exceed the GND extension output limit. Other incomplete required relations or witness failures still give exit 2.

A complete reverse report includes one entry in `unproved` for each selected root with no result for the requested target. A `target-linked gap` cites a call that resolves to that target but whose decorated or deferred body the extractor cannot follow. With `only general gaps`, the root has unresolved operations and the extractor found no specific link to the target. With `no modeled path`, the root has no reported gaps. The gap count covers all reported gaps for that root. These explanations describe the selected roots and modeled behavior. Candidate findings remain advisory.

A function that reads a global reassigned inside module-level control flow can report an unresolved call. Literal loops track separate break, continue and exhaustion paths. Unpacking an unknown iterable contributes a gap. Calls after a modeled unconditional exit do not contribute witnesses.

Calls made while a script or module initializes carry the modeled global bindings at that call site into the called functions. Calls made before and after a reassignment can therefore have different witnesses.

A call in a class body looks up its callee in the class scope. The called function reads its own module globals. Imports carry the suspended namespaces along the active import chain. Completed imports are reused across later imports and function calls on the same modeled path. When conditional paths can initialize a cycle in different orders, its initializer contributes a gap.
