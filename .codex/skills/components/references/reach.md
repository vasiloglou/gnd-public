# Python reachability

Use Python 3.11+ for the command and an interpreter with the GND Python API for inference. The tested GND revision is a3d23770ee9cff395b18614345e26040d0ffb7bf. The worker parses checkout source without importing it. A catalog is optional.

```sh
.devtools/bin/dvt-python scripts/components_index.py --root . reach forward --entry package.worker:main --gnd-python /path/to/gnd-env/bin/python
.devtools/bin/dvt-python scripts/components_index.py --root . reach reverse --console my-command --target file:src/package/template.py --gnd-python /path/to/gnd-env/bin/python
.devtools/bin/dvt-python scripts/components_index.py --root . reach candidates --profile production --gnd-python /path/to/gnd-env/bin/python
```

By default the worker reads Python under src/ if present, otherwise the checkout root. Repeat --source-dir to choose disjoint import roots. Use --entry module:function, --console NAME, or --script checkout/relative.py. The default entries come from project.scripts. Each root has its own GND population. A script query includes its main guard. Forward and reverse support --target, which is required for reverse. Use module:<module> for a module initializer. Sites use checkout-relative paths, one-based lines and zero-based UTF-8 byte columns.

A path describes a possible invocation or file dependency under the bounded source model. Inspect the sites and the reachable gaps together. A path through a positional dataclass callback includes its construction, field declaration and invocation. The supported constructor has ordinary positional fields and the standard dataclass initializer. Dynamic attribute access can invoke a property and contributes a gap. Conditional retention of a registry handler preserves the distinction between obtaining a callable and running it.

Candidate reports include `"advisory": true`. Review the source and the reported gaps before removing a definition. The inventory covers module-level Python functions and indexed source files. Results distinguish selected paths, other profiles, observed execution, conditional retention, and qualified absence. An absent path alone gives insufficient evidence for deleting a definition. Exit 0 means GND completed the requested inference. Exit 2 returns an incomplete report for a missing input, unsupported evidence or incomplete inference.

Supply --context FILE for project-specific declarations. The JSON object has version 1 and optional arrays. A profile has name and entries (module:function identifiers). An observation has definition and snapshot (the exact source digest from a report). Each declaration identifies a callable and site inside it in the report's source-span format. Register and read declarations have operation and registry, and register also names handler. A loader declaration has operation equal to loader, a zero-based integer path_parameter and a boolean executes_python.

## Observe a console invocation

From the project’s Git root, use its Python 3.11+ interpreter and the script from a trusted dev-tools installation. The trusted policy revision must commit `.devtools/reachability.json` with `runtime: true`, a configured root that matches the console entry, and the source directories and runtime inputs that the project authorizes.

```sh
/path/to/project-env/bin/python /path/to/reach_evidence.py --observe-console \
  --trusted-base BASE --revision REV --scenario scenario.json
```

```json
{
  "version": 1,
  "console": "paper",
  "argv": ["render", "inputs/sample.txt"],
  "targets": ["paper.render:run", "paper.scan:run"],
  "expect_exit": 0,
  "expect_stdout": "rendered one two\n"
}
```

The command resolves the entry from `[project.scripts]` in both revisions. It runs once in a disposable copy of the selected revision, with the declared inputs and the invocation interpreter’s installed dependencies. The command name is `sys.argv[0]`. The remaining arguments preserve their order, including an empty vector. Targets identify synchronous module-level Python function bodies. The report records source and runtime snapshot digests, the resolved commits, scenario and policy digests, the interpreter, and the actual exit and stdout of a completed run. UTF-8 output is stored in `stdout`. Other output uses `stdout_base64` with `stdout` set to null.

The report’s `trace_window` identifies project import, the command and its registered shutdown callbacks. `entered` records an exact body entry on the main thread in that window. `unseen` is scoped to that window. The process stdout can also contain output after the trace window closes, including interpreter teardown. Imports can run without entering a requested handler. An incomplete observation leaves the target verdicts `unknown`. Exit 0 means the measured exit and any specified stdout match. Exit 1 retains a complete observation with a different outcome. Exit 2 means the observation could not complete. GND is optional for runtime observation. Keep the policy revision, candidate and selected Python environment within the project’s trust boundary.

## Select a console route with explicit arguments

Static queries can use the console’s known argument vector while continuing to read source without executing the project. The first element of the modeled `sys.argv` is the command name. Omitting `--argv-json` leaves arguments unknown. Pass `[]` to model an invocation without command arguments.

```sh
python scripts/components_index.py reach forward --console paper --argv-json '["render", "inputs/sample.txt"]' --gnd-python /path/to/gnd-env/bin/python
python scripts/components_index.py reach forward --revision REV --scenario scenario.json --gnd-python /path/to/gnd-env/bin/python
```

The revision-named form reads regular source files, package metadata and any relative context file from the named commit. A symlink is outside that regular-file view. Specify a committed source directory directly when comparing against a working tree that uses a source-directory symlink. Use the same ordered source directories as in the runtime report. The static scenario supplies the console, ordered arguments and target definition identities. Runtime outcome expectations do not change source analysis.

A direct equality or inequality test on a known `sys.argv` index or integer slice can select a branch before the worker schedules its calls. A write or escape that makes the argument vector uncertain preserves alternative paths. The worker follows an unambiguous, bound `importlib.import_module` call with a literal absolute module name. A named call on that value cites the import and call spans. An import without a call establishes only initialization. Computed names and shadowed or ambiguous bindings preserve gaps.

## Follow a source-visible forwarding wrapper

The query recognizes a small synchronous decorator shape. A module-local factory accepts a function, defines a variadic wrapper and returns it. A supported wrapper forwards its positional and keyword arguments to the unchanged captured function. The witness identifies the decorator application, the call of the wrapper and the call of the captured function. If forwarding is guarded, the guard span stays in the witness. An ordinary argument mismatch remains unresolved.

The standard-library `functools.wraps` pattern can preserve metadata on a supported wrapper. The call witness comes from the forwarding statement. A wrapper can return early without a handler witness. Rebinding, wildcard imports, unsupported effects and decorator stacks retain a dispatch gap. A selected console root with an unsupported wrapper retains its legacy body query and that gap. When the console entry itself is wrapped, the selected invocation supplies no Python call arguments.

## Explain a limit and join runtime with static evidence

Add `--explain-limits` to request structured details on a bounded query. The context limit reports the ceiling, the admitted context count, the ten highest contributors in deterministic order, and the next attempted owner and source site when available. The GND output limit reports the limited relation, the shared output bound and measured row counts the engine returned. Engine startup failures use `infrastructure`. Conflicting options, an unresolved revision, and malformed scenario or argument inputs rejected before analysis use `invalid_input`. An incomplete source query exits 2.

Join the observation with an unfiltered forward analysis from the same pinned scenario:

```sh
python /path/to/reach_evidence.py --join-console --observed observed.json --analyzed analyzed.json
```

The join compares the resolved revision, source digest and directories, scenario digest, command, ordered arguments and each target’s source identity. Every row keeps its runtime and static verdicts. A source witness can make a call possible, while an observed entry can still have an unresolved source path. A matched incomplete source report retains the measured runtime targets and exits 2. An identity mismatch also exits 2. When a lane cannot establish its invocation identity, the join returns the lane diagnostics and any usable separate evidence. The runtime report supplies a boolean outcome verdict. A completed runtime outcome mismatch exits 1 after a successful join.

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
