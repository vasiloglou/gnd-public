#!/usr/bin/env python3
"""Generate and search the component catalog using source ASTs, never package imports.

    components_index.py init                 write a starter catalog (never overwrites one)
    components_index.py write                regenerate the index from the catalog and the source
                                             (the first run writes the starter catalog too)
    components_index.py --check              fail if the index is stale
    components_index.py --check --strict     also fail if a module has no component
    components_index.py search <words>       find components, modules, their symbols and external names by capability
    components_index.py stats [--write-baseline]
    components_index.py draft [--only PATH] [--by-importers]
                                             stub entries for the modules no component covers
    components_index.py list [AREA]          the component ids by area, each with its one-line description
    components_index.py changed --base REF [--strict]
                                             check the index against the files changed since REF
    components_index.py facts [--base REF] [--modules] [--out FILE]
                                             the catalog and the import graph as JSON rows, for a rule checker
    components_index.py review [AREA ...]    list leads for a review of the index (all of it, or ids starting with AREA)
    components_index.py show ID              one component: its entry, its modules, what they import and what imports them

The catalog is ``<docs_dir>/COMPONENTS.md``, written by hand: one entry per component,

    ### area.name
    - does: one sentence
    - verbs: comma-separated capability phrases people search for
    - status: canonical | experimental | deprecated | external | duplicate-of <id>
    - modules: comma-separated source files, or directories ending in /
    - tests: comma-separated test paths (optional)

``write`` adds the ``uses`` / ``used_by`` lines and the verbs list. ``<docs_dir>/external.toml``
is optional; it lists installed libraries to index (``[name]`` with ``modules = [...]``).
``<docs_dir>/layers.toml`` is optional too; ``facts`` reads the area ranks and forbidden pairs in it.
Modules listed in ``<docs_dir>/unassigned-baseline.txt`` (``stats --write-baseline``) are
tolerated by ``--check --strict``; the baseline can only shrink. ``changed`` and ``review``
read the git history of the checkout. Needs Python 3.11 or newer.

A source file is parsed once for each content it has had: what was read from it is kept
outside the checkout (``$XDG_CACHE_HOME/components-index/``, by default under ``~/.cache``)
and found again by a digest of the content. ``--no-cache`` before the command ignores it.
"""
from __future__ import annotations

import sys
import shlex

if sys.version_info < (3, 11):  # toolchain minimum
    sys.stderr.write(f"{sys.argv[0]} needs Python 3.11 or newer (this is {sys.version_info[0]}.{sys.version_info[1]})\n")
    raise SystemExit(2)


import argparse
import datetime
import ast
from concurrent.futures import ThreadPoolExecutor
import functools
import hashlib
import io
import json
import os
from importlib import metadata, util
import posixpath
import re
import runpy
import stat
import subprocess
import time
import tempfile
from contextlib import nullcontext, redirect_stderr
import tokenize
import uuid
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python older than 3.11
    sys.exit('components_index.py needs Python 3.11 or newer (this is %d.%d)' % sys.version_info[:2])

# Project settings live beside this script, in components_index.settings.json (in a plugin
# install, in the project's .devtools/components_index.settings.json).
DEFAULT_SETTINGS = {
    'package_dir': 'src',
    'import_prefix': '',
    'extra_source_dirs': [],
    # Whether coverage, --check --strict, draft, changed and review count the modules of extra_source_dirs too.
    'count_extra_dirs': False,
    # Whether <docs_dir>/unassigned-baseline.txt may excuse modules from --check --strict. False: a project
    # that keeps no baseline; the strict check then fails while the file exists, and stats refuses to write it.
    'allow_baseline': True,
    'require_search': False,
    'growth_lines': 50,
    'docs_dir': 'docs/components',
    'script_path': 'scripts/components_index.py',
    # Which verbs the generated list at the top of the catalog holds: 'all', 'shared'
    # (only those two or more entries use) or 'none'. A large catalog wants 'shared'.
    'verb_list': 'all',
}


def settings_error(message: str):
    """A settings file this script cannot use: say why on standard error and exit 2, the code for a command
    that could not run."""
    print(message, file=sys.stderr)
    raise SystemExit(2)


def read_settings_file(path: Path) -> dict:
    """The settings a file holds, or `settings_error` when it is not a JSON object."""
    try:
        loaded = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        settings_error(f'{path}: not valid JSON: {exc}')
    if not isinstance(loaded, dict):
        settings_error(f'{path}: the settings must be a JSON object')
    return loaded


def load_settings(path: Path) -> dict:
    loaded = read_settings_file(path) if path.is_file() else {}
    return validated_settings(path, loaded)


def validated_settings(path: Path, loaded: dict) -> dict:
    if not isinstance(loaded, dict):
        settings_error(f'{path}: the settings must be a JSON object')
    unknown = sorted(set(loaded) - set(DEFAULT_SETTINGS))
    if unknown:
        settings_error(f'{path}: unknown setting(s): {", ".join(unknown)}')
    for key, value in loaded.items():  # each value has its default's type; a list holds strings
        kind = type(DEFAULT_SETTINGS[key])
        if type(value) is not kind or (kind is list and not all(isinstance(item, str) for item in value)):
            settings_error(f'{path}: {key} must be ' + {str: 'a string', bool: 'true or false',
                                                        int: 'a whole number', list: 'a list of strings'}[kind])
    settings = {**DEFAULT_SETTINGS, **loaded}
    if settings['growth_lines'] < 0:
        settings_error(f'{path}: growth_lines must be nonnegative')
    if settings['verb_list'] not in {'all', 'shared', 'none'}:
        settings_error(f'{path}: verb_list must be all, shared or none')
    for key in ('count_extra_dirs', 'allow_baseline'):
        if not isinstance(settings[key], bool):
            settings_error(f'{path}: {key} must be true or false')
    return settings


def plugin_root(script: Path):
    '''The plugin install that holds this script, or None. A plugin keeps it in
    <plugin>/skills/<skill>/scripts/, beside <plugin>/.claude-plugin/plugin.json; a synced copy is
    in a project, under .claude/skills/ or scripts/.'''
    folder = script.parents[3] if len(script.parents) > 3 else None
    return folder if folder and script.parent.parent.parent.name == 'skills' \
        and (folder / '.claude-plugin' / 'plugin.json').is_file() else None


def checkout_root() -> Path:
    '''The git checkout that holds the working directory, or the working directory.'''
    here = Path.cwd().resolve()
    return next((folder for folder in (here, *here.parents) if (folder / '.git').exists()), here)


# A plugin install is shared by every project: its settings are the project's own, in
# .devtools/, and the project is the checkout that holds the working directory.
PLUGIN = plugin_root(Path(__file__).resolve())
SETTINGS_FILE = (checkout_root() / '.devtools' / 'components_index.settings.json' if PLUGIN
                 else Path(__file__).resolve().with_suffix('.settings.json'))


def configure_index(settings: dict) -> None:
    global SETTINGS, PACKAGE_DIR, PACKAGE, SOURCE_ROOT, EXTRA_DIRS, LABEL, ROOT, BASE
    SETTINGS = settings
    PACKAGE_DIR = settings['package_dir'].strip('/')
    PACKAGE = settings['import_prefix'] or PACKAGE_DIR.rsplit('/', 1)[-1]
    SOURCE_ROOT = PACKAGE_DIR[:len(PACKAGE_DIR) - len(PACKAGE)]
    EXTRA_DIRS = tuple(settings['extra_source_dirs'])
    LABEL = settings['script_path']
    ROOT = checkout_root() if PLUGIN else Path(__file__).resolve().parents[len(Path(LABEL).parts) - 1]
    BASE = settings['docs_dir'].strip('/') + '/'


def working_settings():
    settings = load_settings(SETTINGS_FILE)
    if PLUGIN and not (SETTINGS_FILE.is_file() and 'script_path' in read_settings_file(SETTINGS_FILE)):
        settings['script_path'] = '${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py'
    return settings


# Imported users expect the project's configuration immediately. The CLI first
# parses its view so a staged or historical check never opens mutable settings.
configure_index(DEFAULT_SETTINGS if __name__ == '__main__' else working_settings())
VERBS = re.compile(r'<!-- verbs:begin -->.*?<!-- verbs:end -->', re.S)
GENERATED = frozenset({'uses', 'used_by', 'runs', 'run_by', 'part_of', 'members_uses'})
# The fields that say an entry was read against its code: `review` dates an entry from the newest of
# them, and `changed` asks for no reread of an entry when one of them holds words it did not hold at the
# base (`answered`).
DATING = frozenset({'does', 'verbs', 'flow', 'reread'})
FIELD = r'^- ([a-z_]+):[ \t]*(.*)$'  # a field line of an entry: a key of lower-case letters and underscores
# An entry: its heading, then its lines up to the next heading of any level or the generated verbs block.
# A comment, or a line that starts with # and is no heading, is a line of the entry.
ENTRY_END = r'#{1,6}[ \t]|<!-- verbs:begin -->'
ENTRY = re.compile(rf'^### ([^\n]+)\n(.*?)(?=^(?:{ENTRY_END})|\Z)', re.M | re.S)
# What `parse_components` adds to an entry's fields. No field can have the last two names (FIELD); a field
# named `id` gives way to the heading.
REPEATED, REST = '*repeated', '*rest'
NOT_FIELDS = frozenset({'id', REPEATED, REST})
# Fields the script reads. One of these written twice in an entry is an error (the first would be lost).
CHECKED = frozenset({'does', 'verbs', 'status', 'modules', 'tests', 'components', 'flow',
                     'duplicates', 'external', 'distinct_from', 'reread', 'also_runs'})
LARGE = 12  # `review` names a component that covers more modules than this
SYMBOLS_SHOWN = 5  # how many matching symbols `search` lists under one module hit
STOPWORDS = frozenset('a an the to of for and or in on from with into by is it its end'.split())


STARTER = """# Components

What this project can already do, by capability. Search it before writing new code:

```bash
python3 {label} search <what you need, in plain words>
```

Each entry is written by hand (`does`, `verbs`, `status`, `modules`, `tests`). The
`uses` / `used_by` lines and the verbs list are generated by `python3 {label} write`.

Add one entry per component below this line, in this form (without the indentation):

    ### area.name
    - does: One sentence saying what it is for
    - verbs: phrase people would search for, another phrase
    - status: canonical
    - modules: {package_dir}/<file>.py
    - tests: tests/<test file>.py
"""


def catalog(root: Path) -> Path:
    path = root / BASE / 'COMPONENTS.md'
    if not path.is_file():
        raise ValueError(f'{BASE}COMPONENTS.md is missing: run `{shlex.quote(sys.executable)} {LABEL} init` to create a starter catalog')
    return path


def external_config(root: Path) -> dict:
    """Libraries to index, from the optional external.toml."""
    path = root / BASE / 'external.toml'
    return tomllib.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}


def layers_config(root: Path, areas: set[str]) -> tuple[dict[str, int], list[tuple[str, str]]]:
    """Area ranks and forbidden (from, to) area pairs, from the optional layers.toml.

    An area is the first part of a component id; `areas` are the ones the catalog has.
    """
    path = root / BASE / 'layers.toml'
    if not path.is_file():
        return {}, []
    loaded = tomllib.loads(path.read_text(encoding='utf-8'))
    ranks, rows = loaded.get('rank', {}), loaded.get('forbid', [])
    problems = [f'unknown key: {key}' for key in sorted(set(loaded) - {'rank', 'forbid'})]
    if not isinstance(ranks, dict) or any(type(rank) is not int for rank in ranks.values()):
        problems.append('[rank] must give each area a whole number')
        ranks = {}
    if not isinstance(rows, list) or any(not isinstance(row, dict) or set(row) != {'from', 'to'} or
                                         not all(isinstance(v, str) for v in row.values()) for row in rows):
        problems.append('each [[forbid]] needs from = "<area>" and to = "<area>"')
        rows = []
    pairs = [(row['from'], row['to']) for row in rows]
    named = set(ranks) | {area for pair in pairs for area in pair}
    problems.extend(f'no component is in area {area}' for area in sorted(named - areas))
    if problems:
        raise ValueError(f'{BASE}layers.toml: ' + '; '.join(problems))
    return ranks, pairs


def read_components(root: Path) -> list[dict]:
    """Read component headings and single-line fields, retaining duplicate ids."""
    return parse_components(catalog(root).read_text(encoding='utf-8'))


def parse_components(text: str) -> list[dict]:
    """The entries of a catalog (ENTRY): each field line as a key, with the three keys of NOT_FIELDS."""
    entries = []
    for match in ENTRY.finditer(text):
        pairs = re.findall(FIELD, match[2], re.M)
        entry = dict(pairs)
        # What the entry holds beside its fields: a line whose key FIELD does not take (`- owner2: x`) is
        # prose, and `changed` still says the entry was edited.
        rest = re.sub(FIELD, '', match[2], flags=re.M).splitlines()
        entry[REST] = '\n'.join(line.rstrip() for line in rest if line.strip())
        keys = [key for key, _ in pairs]
        repeated = sorted({key for key in keys if keys.count(key) > 1} & CHECKED)
        if repeated:
            entry[REPEATED] = ', '.join(repeated)
        entry['id'] = match[1].strip()
        entries.append(entry)
    return entries


def values(entry: dict, key: str) -> list[str]:
    return [s.strip() for s in entry.get(key, '').split(',') if s.strip()]


def answered(old: dict, entry: dict) -> bool:
    """Whether an entry says it was read since `old`, the same entry at an earlier commit: one of its DATING
    fields holds words now that it did not hold there. A field deleted or left empty is no answer: it is no
    line `entry_commits` dates the entry from."""
    return any(entry.get(key, '').strip() not in ('', old.get(key, '').strip()) for key in DATING)


@functools.lru_cache(maxsize=None)
def module_paths(modules: str) -> tuple[frozenset, tuple]:
    """A `modules:` value as (the files it names, the folders it names), each path in one spelling:
    `./src/a.py` and `src//a.py` are `src/a.py`, as git and the file system read them."""
    names = [(posixpath.normpath(s.strip()), s.strip().endswith('/')) for s in modules.split(',') if s.strip()]
    return (frozenset(n for n, folder in names if not folder),
            tuple('' if n == '.' else n + '/' for n, folder in names if folder))


def covers(entry: dict, path: str) -> bool:
    files, folders = module_paths(entry.get('modules', ''))
    return not subsystem(entry) and (path in files or path.startswith(folders))


def counted_source(relative: Path) -> bool:
    return relative.name.endswith('.py') and all(
        part not in {'tests', 'fixtures', '__pycache__'} and not part.startswith('fake_')
        for part in relative.parts)


def sources(root: Path, directory: str):
    for path in sorted((root / directory).rglob('*.py')):
        if counted_source(path.relative_to(root / directory)):
            yield path


def counted_modules(root: Path) -> list[str]:
    """The repo-relative paths every module must have a component for: the package's, and
    with count_extra_dirs those of the extra source folders after them. Each path once."""
    paths = [p.relative_to(root).as_posix() for p in sources(root, PACKAGE_DIR)]
    if SETTINGS['count_extra_dirs']:
        for directory in EXTRA_DIRS:
            paths.extend(p.relative_to(root).as_posix() for p in sources(root, directory))
    return list(dict.fromkeys(paths))


def counted_dirs() -> str:
    return ', '.join(dict.fromkeys((PACKAGE_DIR, *EXTRA_DIRS))) if SETTINGS['count_extra_dirs'] else PACKAGE_DIR


def coverage(root: Path, entries: list[dict]) -> tuple[list[str], int]:
    paths = counted_modules(root)
    return [p for p in paths if not any(covers(e, p) for e in entries)], len(paths)


def validate(root: Path, entries: list[dict], external_names: set[str]) -> list[str]:
    errors, seen = [], set()
    ids = {e['id'] for e in entries}
    for entry in entries:
        name = entry['id']
        if name in seen:
            errors.append(f'{name}: duplicate id')
        seen.add(name)
        if not re.fullmatch(r'[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*', name):
            errors.append(f'{name}: invalid component id')
        required = ('does', 'verbs', 'status', 'components' if subsystem(entry) else 'modules')
        for key in required:
            if key not in entry or (not entry[key] and key != 'modules'):
                errors.append(f'{name}: missing {key}')
        for key in values(entry, REPEATED):
            errors.append(f'{name}: {key} appears twice')
        for key in ('does', 'verbs'):
            if 'TODO' in entry.get(key, ''):
                errors.append(f'{name}: {key} is still a draft (TODO)')
        status = entry.get('status', '')
        if status.startswith('duplicate-of '):
            if status.removeprefix('duplicate-of ') not in ids:
                errors.append(f'{name}: unknown duplicate-of id')
        elif status not in {'canonical', 'experimental', 'deprecated', 'external'}:
            errors.append(f'{name}: invalid status {status}')
        if subsystem(entry):
            errors.extend(validate_subsystem(entry, entries))
        elif not entry.get('modules') and status != 'external':
            errors.append(f'{name}: modules may be empty only for external status')
        if status == 'external' and not entry.get('external'):
            errors.append(f'{name}: external status needs external names')
        for key in ('modules', 'duplicates', 'tests'):
            for path in values(entry, key):
                target = root / path
                if (Path(path).is_absolute() or '..' in Path(path).parts
                        or not target.exists() or (path.endswith('/') and not target.is_dir())):
                    errors.append(f'{name}: {key} path missing or invalid: {path}')
        for other in values(entry, 'distinct_from'):
            if other not in ids:
                errors.append(f'{name}: unknown distinct_from id: {other}')
        for dotted in values(entry, 'external'):
            if dotted not in external_names:
                errors.append(f'{name}: external name missing: {dotted}')
    stating = [e for e in entries if 'also_runs' in e]
    if stating:  # a statement of a load the code does not show needs a place in the code that could make it true
        components = {e['id'] for e in entries if not subsystem(e)}
        owners, _, _, unread = module_graph(root, entries)
        open_to = set().union(*(owners[path] for path in unread)) if unread else set()
        for entry in stating:
            name = entry['id']
            if subsystem(entry):
                errors.append(f'{name}: also_runs not allowed on subsystem')
                continue
            for other in values(entry, 'also_runs'):
                if other == name:
                    errors.append(f'{name}: also_runs names the entry itself')
                elif other not in components:
                    errors.append(f'{name}: unknown also_runs id: {other}')
            if name not in open_to:
                errors.append(f'{name}: also_runs needs a run-time load the script cannot read in one of its '
                              f'modules, and there is none (`{shlex.quote(sys.executable)} {LABEL} review` lists the ones it finds)')
    return errors


def validate_subsystem(entry: dict, entries: list[dict]) -> list[str]:
    errors = []
    if 'modules' in entry:
        errors.append(f'{entry["id"]}: modules not allowed on subsystem')
    ids = {e['id'] for e in entries if not subsystem(e)}
    for key in ('components', 'flow'):
        members = values(entry, key) if key == 'components' else entry.get(key, '').split('->')
        for member in (m.strip() for m in members if m.strip()):
            if member not in ids:
                errors.append(f'{entry["id"]}: {key} requires existing component, not subsystem: {member}')
    return errors


def docstring(node: ast.AST) -> str:
    """The whole docstring, or '' when there is none; a docstring of spaces is none."""
    return (ast.get_docstring(node) or '').strip()


def summary(node: ast.AST) -> str:
    return shorten((docstring(node) or '(no docstring)').splitlines()[0], 120)


def shorten(text: str, length: int) -> str:
    return text if len(text) <= length else text[:length - 1] + '…'


def signature(node: ast.FunctionDef | ast.AsyncFunctionDef, name: str) -> str:
    args = node.args
    parts = [a.arg for a in args.posonlyargs]
    if parts:
        parts.append('/')
    parts.extend(a.arg for a in args.args)
    if args.vararg:
        parts.append('*' + args.vararg.arg)
    elif args.kwonlyargs:
        parts.append('*')
    parts.extend(a.arg for a in args.kwonlyargs)
    if args.kwarg:
        parts.append('**' + args.kwarg.arg)
    result = f'{name}({", ".join(parts)})'
    if node.returns:
        result += ' -> ' + getattr(node, '_return_source', ast.unparse(node.returns))
    return shorten(result, 100)


def tool_kind(node: ast.AST) -> str:
    for dec in node.decorator_list:
        if isinstance(dec, ast.Call) and ast.unparse(dec.func).split('.')[-1] == 'tool':
            for kw in dec.keywords:
                if kw.arg == 'id' and isinstance(kw.value, ast.Constant):
                    return f' @tool {kw.value.value}'
    return ''


def symbols(tree: ast.AST, prefix: str = '', methods: bool = True, private: bool = False,
            hidden: bool = False, *, shapes: bool = False):
    """Public definitions in source order; never descend into function bodies.

    With ``private``, also the definitions whose name starts with ``_`` and everything
    inside such a class, each marked ``'private': True``: the pages leave them out, the
    search reads them.
    """
    for node in tree.body:
        if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        own = hidden or node.name.startswith('_')
        if own and not private:
            continue
        name = prefix + node.name
        if isinstance(node, ast.ClassDef):
            bases = [ast.unparse(b) for b in node.bases if ast.unparse(b) != 'object']
            kind = 'class' + (f'({", ".join(bases)})' if bases else '')
            label = name
        else:
            kind = 'method' if prefix else ('async function' if isinstance(node, ast.AsyncFunctionDef) else 'function')
            label = signature(node, name)
        # `summary` (the first docstring line) is what the pages show; `doc` is what the search reads.
        row = {'id': name, 'label': label, 'kind': kind + tool_kind(node),
               'line': node.lineno, 'summary': summary(node), 'doc': docstring(node), 'private': own}
        if shapes and not isinstance(node, ast.ClassDef):
            row['shape'] = ast.dump(node)
        yield row
        if isinstance(node, ast.ClassDef) and methods:
            yield from symbols(node, name + '.', private=private, hidden=own, shapes=shapes)


def parse(path: Path) -> ast.Module:
    return parse_source(path.read_bytes(), str(path))


def public_names(data: bytes | None, name: str) -> set[str]:
    """The public top-level names Python source defines; none for no source."""
    return set() if data is None else {row['id'] for row in symbols(parse_source(data, name), methods=False)}


CAMEL_BREAK = re.compile(r'(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])')


def name_words(text: str) -> set[str]:
    """The words of an identifier, or of prose that may name one, as `tokens` reads them once the capital
    humps are apart: `run_guarded_cases`, `RunGuardedCases` and "run guarded cases" alike, and `HTTPServer`
    as "HTTP server"."""
    return tokens(CAMEL_BREAK.sub(' ', text))


def source_text(data: bytes) -> str:
    """Python source as text, in the encoding it declares; bytes that are in no such encoding are kept as
    marks, so a file that cannot be decoded is still a file with text."""
    try:
        encoding, _ = tokenize.detect_encoding(io.BytesIO(data).readline)
        return io.TextIOWrapper(io.BytesIO(data), encoding, errors='replace', line_buffering=True).read()
    except (SyntaxError, LookupError):
        return data.decode('utf-8', errors='replace')


def parse_source(data: bytes, name: str) -> ast.Module:
    encoding, _ = tokenize.detect_encoding(io.BytesIO(data).readline)
    source = io.TextIOWrapper(io.BytesIO(data), encoding, line_buffering=True).read()  # as tokenize.open reads it
    tree = ast.parse(source, filename=name)
    lines = source.encode('utf-8').splitlines(keepends=True)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.returns:
            annotation = node.returns
            span = lines[annotation.lineno - 1:annotation.end_lineno]
            span[-1] = span[-1][:annotation.end_col_offset]
            span[0] = span[0][annotation.col_offset:]
            node._return_source = b''.join(span).decode('utf-8')
    return tree


def cell(text: str) -> str:
    return text.replace('|', r'\|').replace('\n', ' ')


def table(rows: list[dict]) -> list[str]:
    lines = ['| Symbol | Kind | Line | Summary |', '| --- | --- | --- | --- |']
    for row in rows:
        lines.append(f'| `{cell(row["label"])}` | {cell(row["kind"])} | {row["line"]} | {cell(row["summary"])} |')
    return lines


def module_inventory(root: Path, entries: list[dict], cache: bool = False) -> tuple[dict, list[dict]]:
    """The generated module pages and one search hit per module.

    A hit's ``text`` holds the module's name, its whole docstring and every symbol's
    signature and whole docstring, private ones included; its ``symbols`` hold the same
    per symbol, so a search can name the symbol that matched. With ``cache`` (only `search` asks
    for it) a file whose size and time are unchanged is not read again, and the words
    of its hit are kept for the next search.
    """
    groups, hits = {}, []
    state = cache_state(root)
    for directory in (PACKAGE_DIR, *EXTRA_DIRS):
        for path in sources(root, directory):
            relative = path.relative_to(root).as_posix()
            parts = path.relative_to(root / directory).parts
            group = (parts[0] if len(parts) > 1 else '_root') if directory == PACKAGE_DIR else directory
            dotted = relative.removesuffix('.py').removeprefix(SOURCE_ROOT).replace('/', '.')
            about, _, rows, _, doc, hidden, _ = file_facts(root, relative, cache)
            owners = ', '.join(e['id'] for e in entries if covers(e, relative)) or 'unassigned'
            lines = groups.setdefault(group, [f'# {shown(group)} symbol inventory', '', f'Generated by `{LABEL}`.', ''])
            lines.extend([f'## {shown(dotted)} — `{shown(relative)}`', f'Components: {owners}', about, '', *table(rows), ''])
            text = ' '.join([dotted, doc, *(r['label'] + ' ' + r['doc'] for r in rows + hidden)])
            hits.append({'kind': 'module', 'id': relative, 'summary': about, 'text': text,
                         'symbols': [{'id': f'{dotted}.{r["id"]}', 'line': r['line'], 'summary': r['summary'],
                                      'private': r['private'], 'text': r['label'] + ' ' + r['doc']}
                                     for r in rows + hidden]})
            if cache:  # the words of the text are saved too, so a search does not split it again
                row = state['files'][relative]
                if not row[3]:
                    row[3], state['dirty'] = sorted(tokens(text)), True
                SPLIT[text] = row[3]
    return {BASE + f'modules/{k}.md': '\n'.join(v) for k, v in sorted(groups.items())}, hits


FACTS: dict[str, list] = {}   # content digest -> [summary, has a docstring, public rows, imports, docstring, private rows,
#                               run-time loads]
STATE: dict[Path, dict] = {}  # checkout -> what this run knows of its files (see cache_state)
CACHE = {'on': True}          # off under --no-cache: nothing saved by an earlier run is read, nothing is saved
# Set only by an explicit --staged or --scope-from-index: the index, not HEAD, is the candidate commit.
SCOPE_VIEW = {'index': False}
SPLIT: dict[str, list[str]] = {}  # text -> its words, for the texts a cached inventory has already split


def file_facts(root: Path, relative: str, trust: bool = False) -> list:
    """[summary, has a docstring, public symbol rows, imports, whole docstring, private symbol rows, run-time
    loads] of one source file. Do not change the result.

    The file is parsed only when no run has seen this content before: what is kept is found
    by a digest of the content, so a kept answer is the answer a parse would give. With
    ``trust`` (only `search` asks for it) an unchanged size and time are enough to skip
    reading the file.
    """
    state = cache_state(root)
    row = state['files'].get(relative)
    state['read'].add(relative)
    if trust and relative in state['trusted'] and row[2] in FACTS:
        stat = (root / relative).stat()
        if row[:2] == [stat.st_mtime_ns, stat.st_size]:
            return FACTS[row[2]]
    with open(root / relative, 'rb') as stream:
        stat = os.fstat(stream.fileno())
        data = stream.read()
    key = hashlib.blake2b(data, digest_size=16).hexdigest()
    if key not in FACTS:
        tree = parse_source(data, str(root / relative))
        rows = list(symbols(tree, private=True))
        FACTS[key] = [summary(tree), bool(docstring(tree)), [r for r in rows if not r['private']], raw_imports(tree),
                      docstring(tree), [r for r in rows if r['private']], run_loads(tree)]
    fresh = [stat.st_mtime_ns, stat.st_size, key]
    if not row or row[:3] != fresh:
        state['files'][relative] = fresh + [row[3] if row and row[2] == key else None]
        state['trusted'].discard(relative)  # a size and time seen in this run are not old enough to trust
        state['dirty'] = True
    return FACTS[key]


def top_level(rows: list[dict]) -> list[dict]:
    """The symbol rows without the methods: what `symbols(tree, methods=False)` gives."""
    return [row for row in rows if '.' not in row['id']]


def cache_path(root: Path) -> Path:
    """Where the facts read from the source files are kept: outside the checkout, one file per checkout."""
    home = Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache')
    return home / 'components-index' / (hashlib.sha256(os.fsencode(root.resolve())).hexdigest()[:16] + '.json')


def cache_stamp() -> list:
    """What the kept facts depend on besides the content of a file."""
    script = Path(__file__).stat()
    return [8, script.st_mtime_ns, script.st_size, SETTINGS, list(sys.version_info[:2])]


def cache_state(root: Path) -> dict:
    """What earlier runs kept for this checkout, read once per run.

    `files` maps a path to [time, size, content digest, search words]; `trusted` holds the
    paths whose size and time are safe to compare; `read` the paths this run asked for.
    """
    state = STATE.get(root)
    if state is None:
        state = STATE[root] = {'files': {}, 'trusted': set(), 'read': set(), 'dirty': False}
        try:
            saved = json.loads(cache_path(root).read_text(encoding='utf-8')) if CACHE['on'] else {}
            if saved.get('stamp') == cache_stamp():
                # A file changed in the same instant the cache was written could keep its size and time.
                trusted = {k for k, v in saved['files'].items() if v[0] < saved['written'] - 2_000_000_000}
                FACTS.update(saved['facts'])
                state.update(files=saved['files'], trusted=trusted)
        except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError):
            pass  # a cache that cannot be read only costs time
    return state


def save_caches() -> None:
    for root, state in STATE.items():
        if state['dirty'] and CACHE['on']:
            write_cache(root, state)
            state['dirty'] = False


def write_cache(root: Path, state: dict) -> None:
    path = cache_path(root)
    try:
        # A file that is gone leaves the cache; one this run did not ask for (a test file, on a search) stays.
        files = {k: v for k, v in state['files'].items() if k in state['read'] or (root / k).is_file()}
        facts = {v[2]: FACTS[v[2]] for v in files.values() if v[2] in FACTS}
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(f'.{os.getpid()}.tmp')
        temporary.write_text(json.dumps({'stamp': cache_stamp(), 'written': time.time_ns(),
                                         'files': files, 'facts': facts}), encoding='utf-8')
        os.replace(temporary, path)
        for other in path.parent.glob('*.json'):  # checkouts that are gone leave a file behind
            if time.time() - other.stat().st_mtime > 30 * 86400:
                other.unlink()
    except OSError:
        pass  # a cache that cannot be written only costs time


class DependencyDiagnostic(str):
    """An unavailable distribution or module, still printable by standalone commands."""


def external_source(dist, dotted: str) -> Path:
    """Locate metadata-owned source first, or probe only the top-level package spec."""
    relative = dotted.replace('.', '/')
    candidates = (relative + '.py', relative + '/__init__.py')
    files = {str(p): p for p in (dist.files or [])}
    for name in candidates:
        if name in files:
            path = Path(dist.locate_file(files[name]))
            if not path.is_file():
                raise FileNotFoundError(f'{dotted}: listed external module source missing: {path}')
            return path
    top, *rest = dotted.split('.')
    spec = util.find_spec(top)  # Dotted find_spec would import parent packages.
    if spec and spec.origin:
        base = Path(spec.origin).parent
        target = base.joinpath(*rest)
        for path in (target.with_suffix('.py'), target / '__init__.py'):
            if path.is_file():
                return path
    raise FileNotFoundError(f'{dotted}: listed external module source missing')


def external_inventory(root: Path) -> tuple[dict, list[dict], dict, list[str]]:
    config = external_config(root)
    files, hits, versions, errors = {}, [], {}, []
    skipped = external_skips(root)
    recorded, _ = recorded_external(root)
    for name, settings in sorted(config.items()):
        path = BASE + f'external/{name}.md'
        if path in skipped:
            files[path] = (root / path).read_text(encoding='utf-8')
            hits.extend(h for h in recorded if h['id'].startswith(tuple(m + '.' for m in settings['modules'])))
            continue
        try:
            dist = metadata.distribution(name)
        except metadata.PackageNotFoundError:
            errors.append(DependencyDiagnostic(f'{name}: distribution not installed'))
            continue
        versions[name] = dist.version
        lines = [f'# {name} external capabilities', '', f'Version: {dist.version}', '', f'Generated by `{LABEL}`.', '']
        for dotted in sorted(settings['modules']):
            try:
                tree = parse(external_source(dist, dotted))
            except FileNotFoundError as exc:
                errors.append(DependencyDiagnostic(f'{dotted}: {exc}'))
                continue
            except (OSError, ValueError, SyntaxError) as exc:
                errors.append(f'{dotted}: {exc}')
                continue
            rows = list(symbols(tree, methods=False))
            for row in rows:
                full = dotted + '.' + row['id']
                row['label'] = dotted + '.' + row['label']
                hits.append({'kind': 'external', 'id': full, 'summary': row['summary'],
                             'text': full + ' ' + row['summary']})
            lines.extend([f'## {shown(dotted)}', summary(tree), '', *table(rows), ''])
        files[BASE + f'external/{name}.md'] = '\n'.join(lines)
    return files, hits, versions, errors


def verb_block(entries: list[dict]) -> str:
    verbs = {}
    for entry in entries:
        for verb in values(entry, 'verbs'):
            verbs.setdefault(verb.lower(), set()).add(entry['id'])
    least = {'all': 1, 'shared': 2, 'none': len(entries) + 1}[SETTINGS['verb_list']]
    lines = ['<!-- verbs:begin -->', '## Verbs', '']
    lines.extend(f'- {verb}: {", ".join(sorted(ids))}' for verb, ids in sorted(verbs.items()) if len(ids) >= least)
    return '\n'.join([*lines, '<!-- verbs:end -->'])


def subsystem(entry: dict) -> bool:
    return entry['id'].startswith('subsystem.')


def import_nodes(tree: ast.AST):
    """Walk runtime imports, excluding TYPE_CHECKING bodies but retaining else arms."""
    if isinstance(tree, ast.If) and ast.unparse(tree.test) in {'TYPE_CHECKING', 'typing.TYPE_CHECKING'}:
        for child in tree.orelse:
            yield from import_nodes(child)
        return
    if isinstance(tree, (ast.Import, ast.ImportFrom)):
        yield tree
    for child in ast.iter_child_nodes(tree):
        yield from import_nodes(child)


def raw_imports(tree: ast.AST) -> list:
    """The runtime imports of a module as [level, module, names]; level -1 is a plain `import`."""
    return [[-1, '', [alias.name for alias in node.names]] if isinstance(node, ast.Import)
            else [node.level, node.module or '', [alias.name for alias in node.names]]
            for node in import_nodes(tree)]


@functools.lru_cache(maxsize=None)
def text_imports(text: str, name: str) -> list:
    """The imports of source that is not a file here (a file as it was at another commit)."""
    return raw_imports(ast.parse(text, filename=name))


def resolve_imports(tree: ast.AST | list, path: str, available: set[str]) -> set[str]:
    """Resolve only the project's own modules; from-import symbols fall back to their base.

    `tree` is a module, or the rows `raw_imports` made of one.
    """
    def resolve(dotted):
        if dotted != PACKAGE and not dotted.startswith(PACKAGE + '.'):
            return None
        stem = SOURCE_ROOT + dotted.replace('.', '/')
        return next((p for p in (stem + '.py', stem + '/__init__.py') if p in available), None)

    package = path.removeprefix(SOURCE_ROOT).split('/')[:-1]
    imported = set()
    for level, base, names in tree if isinstance(tree, list) else raw_imports(tree):
        if level < 0:
            targets = [resolve(name) for name in names]
        else:
            if level:
                if not path.startswith(PACKAGE_DIR + '/') or level > len(package):
                    continue
                base = '.'.join(package[:len(package) - level + 1] + ([base] if base else []))
            targets = [resolve(base + '.' + name) or resolve(base) for name in names]
        imported.update(p for p in targets if p)
    return imported


# --- Run-time loads: one script loading or starting another by a path, read from the source and never run.

# The calls that are read, by their full dotted name: what they are (`loads` a module from a file, `runs` a
# script), and where the path is: its place among the positional arguments and its keyword.
LOAD_CALLS = {'importlib.util.spec_from_file_location': ('loads', 1, 'location'),
              'runpy.run_path': ('runs', 0, 'path_name'),
              **{f'subprocess.{name}': ('runs', 0, 'args')
                 for name in ('run', 'Popen', 'call', 'check_call', 'check_output')}}
LOADERS = frozenset(name.split('.')[0] for name in LOAD_CALLS)
SAME_PATH = frozenset({'pathlib.Path', 'pathlib.PurePath', 'str', 'os.fspath', 'os.path.abspath', 'os.path.realpath'})
PYTHON = re.compile(r'python(3(\.\d+)?)?')  # the last part of a program that is the interpreter
PYTHON_OPTIONS = frozenset({'-u', '-B', '-E', '-I', '-O', '-OO', '-s', '-S', '-q'})  # skipped before the script
PYTHON_OPTIONS_WITH_VALUE = ('-X', '-W')  # skipped with their value, the next element or the rest of this one
PYTHON_RUNS_NO_FILE = frozenset({'-', '-h', '-?', '--help', '-V', '-VV', '--version'})  # as do -c and -m
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
CHANGES_THE_COMMAND = frozenset({'executable', 'shell'})  # keywords of a subprocess call
FOLLOWED = 40  # how many names in a row are followed from one to the next
UNREADABLE = ('other', None)  # a binding of a name that is neither one plain assignment nor an import


def scope_parameters(scope: ast.AST) -> set[str]:
    if not isinstance(scope, FUNCTIONS):
        return set()
    spec = scope.args
    return {a.arg for a in (*spec.posonlyargs, *spec.args, *spec.kwonlyargs, spec.vararg, spec.kwarg) if a}


BINDS = (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.NamedExpr, ast.For, ast.AsyncFor, ast.comprehension, ast.With,
         ast.AsyncWith, ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
         ast.ExceptHandler, ast.MatchAs, ast.MatchStar, ast.MatchMapping, ast.Global, ast.Nonlocal, ast.Delete)


def bind_names(node: ast.AST, table: dict[str, list]) -> None:
    """Add to a scope's table what one node of its body binds: name -> [(kind, what)].
    A plain assignment is ('value', its expression) and an absolute import ('import', the dotted name the
    name stands for); any other way a name gets a value, loses it or is declared (a loop, an unpacking, a
    definition, `+=`, `:=`, a `case`, `del`, `global`, an annotation alone) is UNREADABLE."""
    def add(name, binding=UNREADABLE):
        table.setdefault(name, []).append(binding)

    def names(target):
        """The names a target binds or deletes: `a, b = …` binds both, `box[a] = …` and `a.x = …` bind none."""
        return [n.id for n in ast.walk(target) if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del))]

    if isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name):
                add(target.id, ('value', node.value))
            else:
                for name in names(target):
                    add(name)
    elif isinstance(node, ast.AnnAssign):
        if isinstance(node.target, ast.Name):  # with no value it still makes the name the scope's own
            add(node.target.id, UNREADABLE if node.value is None else ('value', node.value))
    elif isinstance(node, (ast.AugAssign, ast.NamedExpr)):
        if isinstance(node.target, ast.Name):
            add(node.target.id)
    elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
        for name in names(node.target):
            add(name)
    elif isinstance(node, (ast.With, ast.AsyncWith)):
        for item in node.items:
            for name in names(item.optional_vars) if item.optional_vars is not None else []:
                add(name)
    elif isinstance(node, ast.Import):
        for alias in node.names:
            first = alias.name.split('.')[0]
            add(alias.asname or first, ('import', alias.name if alias.asname else first))
    elif isinstance(node, ast.ImportFrom):
        for alias in node.names:
            add(alias.asname or alias.name, UNREADABLE if node.level or not node.module
                else ('import', f'{node.module}.{alias.name}'))
    elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        add(node.name)
    elif isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
        if node.name:
            add(node.name)
    elif isinstance(node, ast.MatchMapping):
        if node.rest:
            add(node.rest)
    elif isinstance(node, (ast.Global, ast.Nonlocal)):
        for name in node.names:
            add(name)
    elif isinstance(node, ast.Delete):
        for target in node.targets:
            for name in names(target):
                add(name)


def run_loads(tree: ast.AST) -> list:
    """The scripts a module loads or runs by path: [line, how, steps], steps None when unread.

    `how` is `loads` (importlib's spec_from_file_location) or `runs` (runpy.run_path, a subprocess call).
    `steps` say where the path leads from the file itself, as ['up', n] and ['down', 'a/b.py'], when the
    path is built from `__file__` and string literals alone; a path that comes from anything else (a
    setting, an argument, a name bound twice) is unread. The source is read and nothing is run.
    """
    # The tree is walked once: what each scope binds (a function, lambda or class is a scope, and its
    # names are its own), its parameters, and every call with the scopes around it.
    tables, taken, calls, meant = {id(tree): {}}, {id(tree): set()}, [], {}
    shared = set()  # a name some function declares `global` or `nonlocal` can get a value there: never followed
    stack = [(tree, (tree,))]
    while stack:
        node, scopes = stack.pop()
        if isinstance(node, BINDS):
            bind_names(node, tables[id(scopes[-1])])
            if isinstance(node, (ast.Global, ast.Nonlocal)):
                shared.update(node.names)
        elif isinstance(node, ast.Call):
            calls.append((node, scopes))
        if isinstance(node, SCOPES):
            tables[id(node)], taken[id(node)] = {}, scope_parameters(node)
            scopes = scopes + (node,)
        stack.extend((child, scopes) for child in ast.iter_child_nodes(node))
    if not any(binding[0] == 'import' and binding[1].split('.')[0] in LOADERS
               for table in tables.values() for found in table.values() for binding in found):
        return []  # no import of a module that loads or runs a file: no call here can be one

    def bound(scope):
        return tables[id(scope)]

    def parameters(scope):
        return taken[id(scope)]

    def one(scope, name):
        """What a name is in the scope that binds it: its one binding, or UNREADABLE (a parameter, a name
        bound more than once); the same import written twice is one binding."""
        key = (id(scope), name)
        if key not in meant:
            found = bound(scope).get(name, ())
            if name in parameters(scope) or not found:
                meant[key] = UNREADABLE
            elif all(binding == found[0] and binding[0] == 'import' for binding in found) or len(found) == 1:
                meant[key] = found[0]
            else:
                meant[key] = UNREADABLE
        return meant[key]

    def lookup(name, scopes):
        """(the binding of a name as Python finds it from the innermost of `scopes`, the scopes down to the
        one that binds it); (None, ()) for a name no scope binds, such as a builtin. A class is looked in
        only when it is the innermost scope: its names are not seen from the functions inside it."""
        for at in range(len(scopes) - 1, -1, -1):
            scope = scopes[at]
            if at != len(scopes) - 1 and isinstance(scope, ast.ClassDef):
                continue
            if name in parameters(scope) or name in bound(scope):
                return (UNREADABLE if name in shared else one(scope, name)), scopes[:at + 1]
        return None, ()

    def dotted(node, scopes):
        """The full name a Name or an a.b.c chain stands for, read through the import that binds its first
        part in the scope Python finds it in; None for anything else."""
        parts = []
        while isinstance(node, ast.Attribute):
            parts.append(node.attr)
            node = node.value
        if not isinstance(node, ast.Name):
            return None
        binding, _ = lookup(node.id, scopes)
        if binding is None:
            first = node.id if node.id == 'str' else None
        else:
            first = binding[1] if binding[0] == 'import' else None
        return '.'.join([first, *reversed(parts)]) if first else None

    def literal(node):
        return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None

    def down(steps, parts):
        """`steps` and then into each literal of `parts`; None when one is not a literal or cannot be joined."""
        names = [literal(part) for part in parts]
        if steps is None or not names or any(not name or name.startswith('/') for name in names):
            return None
        return steps + [['down', name] for name in names]

    def up(steps, count):
        """`steps` and then `count` parents; None after a `.` or `..` was joined: a parent is taken from the
        path as written, and of `a/..` it is `a`, which is not where the path leads."""
        if steps is None or any(kind == 'down' and {'.', '..'} & set(value.split('/')) for kind, value in steps):
            return None
        return steps + [['up', count]]

    def reduce(node, scopes, followed=0):
        """The steps from the file itself to the path an expression builds, or None when it is not in the grammar."""
        if isinstance(node, ast.Name):
            binding, home = lookup(node.id, scopes)
            if binding is None:
                return [] if node.id == '__file__' else None
            # A name is followed in its own function and at module level: not into a function around this one.
            if binding[0] != 'value' or followed >= FOLLOWED or len(home) not in {1, len(scopes)}:
                return None
            return reduce(binding[1], home, followed + 1)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            return down(reduce(node.left, scopes, followed), [node.right])
        if isinstance(node, ast.Attribute) and node.attr == 'parent':
            return up(reduce(node.value, scopes, followed), 1)
        if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Attribute) and node.value.attr == 'parents':
            index = node.slice.value if isinstance(node.slice, ast.Constant) else None
            if type(index) is not int or index < 0:
                return None
            return up(reduce(node.value.value, scopes, followed), index + 1)
        if not isinstance(node, ast.Call) or node.keywords or any(isinstance(a, ast.Starred) for a in node.args):
            return None
        name = dotted(node.func, scopes)
        if name in SAME_PATH and len(node.args) == 1:
            return reduce(node.args[0], scopes, followed)
        if name == 'os.path.dirname' and len(node.args) == 1:
            return up(reduce(node.args[0], scopes, followed), 1)
        if name == 'os.path.join' and len(node.args) > 1:
            return down(reduce(node.args[0], scopes, followed), node.args[1:])
        if isinstance(node.func, ast.Attribute):
            steps = reduce(node.func.value, scopes, followed)
            if steps is None:
                return None
            if node.func.attr in {'resolve', 'absolute'} and not node.args:
                return steps
            if node.func.attr == 'with_name' and len(node.args) == 1:
                name = literal(node.args[0])
                return None if not name or '/' in name or name in {'.', '..'} else down(up(steps, 1), node.args)
            if node.func.attr == 'joinpath' and node.args:
                return down(steps, node.args)
        return None

    def path_steps(node, scopes):
        try:
            return reduce(node, scopes)
        except RecursionError:  # an expression nested deeper than Python can follow
            return None

    def program(command, scopes):
        """What a command written out as a list or tuple runs: (the expression of the script, its steps), or
        None when it runs no script the source names."""
        if not isinstance(command, (ast.List, ast.Tuple)) or not command.elts:
            return None
        parts = command.elts
        if isinstance(parts[0], ast.Starred):
            return None
        steps = path_steps(parts[0], scopes)
        if steps is not None:
            return parts[0], steps  # the script is the program
        first = literal(parts[0])
        if dotted(parts[0], scopes) == 'sys.executable' or (first and PYTHON.fullmatch(first.rsplit('/', 1)[-1])):
            at = 1
            while at < len(parts):
                option = literal(parts[at])
                if option is None or not option.startswith('-'):
                    break
                if option in PYTHON_OPTIONS:
                    at += 1
                elif option in PYTHON_OPTIONS_WITH_VALUE:
                    at += 2
                elif option.startswith(PYTHON_OPTIONS_WITH_VALUE):
                    at += 1
                elif option == '--':
                    at += 1
                    break
                elif option in PYTHON_RUNS_NO_FILE or option.startswith(('-c', '-m')):
                    return None  # Python is not running a file
                else:
                    return parts[at], None  # an option this script does not know: what follows is not read
            if at >= len(parts) or any(isinstance(part, ast.Starred) for part in parts[:at + 1]):
                return None
            return parts[at], path_steps(parts[at], scopes)
        if first and first.endswith('.py'):
            return parts[0], None  # a script named by a bare literal: relative to a folder the source does not say
        return None

    def argument(call, position, keyword):
        if any(isinstance(a, ast.Starred) for a in call.args[:position + 1]):
            return None
        if len(call.args) > position:
            return call.args[position]
        return next((k.value for k in call.keywords if k.arg == keyword), None)

    def as_written(call):
        """Whether a subprocess call runs its command as the list says: no keyword gives it another program
        or hands it to a shell (`shell=False` aside)."""
        return not any(k.arg in CHANGES_THE_COMMAND and not (k.arg == 'shell' and isinstance(k.value, ast.Constant)
                                                             and k.value.value is False) for k in call.keywords)

    # A function of the module that hands a parameter of its own, untouched, to a subprocess call:
    # name -> [(the parameter's position, or None when it is taken by keyword alone, its name)].
    wrappers = {}
    functions = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))] if isinstance(
        tree, ast.Module) else []
    top = {id(function) for function in functions}
    handed = {}  # a function of the module -> its parameters that such a call takes as its command
    for node, scopes in calls:
        if len(scopes) == 2 and id(scopes[1]) in top and node.args and isinstance(node.args[0], ast.Name):
            kind = LOAD_CALLS.get(dotted(node.func, scopes) or '')
            if kind and kind[2] == 'args' and as_written(node):
                handed.setdefault(id(scopes[1]), set()).add(node.args[0].id)
    for function in functions:
        positional = [a.arg for a in (*function.args.posonlyargs, *function.args.args)]
        passed = handed.get(id(function), set()) & (set(positional) | {a.arg for a in function.args.kwonlyargs})
        if not passed:
            continue
        # Changed in place (`command[0] = …`, `command.append(…)`) or bound again, here or in a function
        # inside this one, it is not the command the caller wrote.
        for node in ast.walk(function):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                passed.discard(node.value.id)
            elif isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and not isinstance(node.ctx, ast.Load):
                passed.discard(node.value.id)
            elif isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
                passed.discard(node.id)
        found = [(positional.index(name) if name in positional else None, name) for name in sorted(passed - shared)]
        if found and len(bound(tree).get(function.name, ())) == 1:
            wrappers[function.name] = found  # a name the module binds twice is not known to be that function

    rows = []
    for node, scopes in calls:
        kind = LOAD_CALLS.get(dotted(node.func, scopes) or '')
        if kind:
            how, position, keyword = kind
            path = argument(node, position, keyword)
            if path is not None and keyword == 'args':
                found = program(path, scopes)
                if found is not None:
                    rows.append([node.lineno, how, found[1] if as_written(node) else None])
            elif path is not None:
                rows.append([node.lineno, how, path_steps(path, scopes)])
        elif isinstance(node.func, ast.Name) and node.func.id in wrappers and lookup(node.func.id, scopes)[1] == (tree,):
            for position, keyword in wrappers[node.func.id]:
                command = argument(node, position, keyword) if position is not None else next(
                    (k.value for k in node.keywords if k.arg == keyword), None)
                found = program(command, scopes) if command is not None else None
                if found is not None:
                    rows.append([node.lineno, 'runs', found[1]])
    # A path that is the file itself is a module starting itself: no edge and nothing to look at.
    return sorted((row for row in rows if row[2] != []), key=lambda row: (row[0], row[1], row[2] is None, row[2] or []))


@functools.lru_cache(maxsize=None)
def text_loads(text: str, name: str) -> list:
    """The run-time loads of source that is not a file here (a file as it was at another commit)."""
    return run_loads(ast.parse(text, filename=name))


def resolve_loads(rows: list, path: str, available: set[str]) -> tuple[dict[str, list], list]:
    """(each module of `available` the rows reach from `path`, with the [line, how] of the calls that reach
    it, and the rows that are unread, as [line, how]).

    A path that leaves the checkout, names the file itself, or names a file that is no module of the index
    gives neither: nothing in the index can be said about it.
    """
    reached, unread = {}, []
    for line, how, steps in rows:
        if steps is None:
            unread.append([line, how])
            continue
        parts = path.split('/')
        for kind, value in steps:
            if kind == 'up':
                if value > len(parts):  # above the checkout
                    parts = None
                    break
                del parts[len(parts) - value:]
                continue
            for name in value.split('/'):
                if name == '..':
                    if not parts:
                        parts = None
                        break
                    parts.pop()
                elif name not in {'', '.'}:
                    parts.append(name)
            if parts is None:
                break
        target = '/'.join(parts) if parts else ''
        if target in available and target != path:
            reached.setdefault(target, []).append([line, how])
    return reached, unread


def module_graph(root: Path, entries: list[dict], overrides=None) -> tuple[dict, dict, dict, dict]:
    """The files of the package, optionally at a base revision: the components that hold each
    one, and for each file a component holds, the files it imports, the files it loads or runs
    by path (each with the [line, how] of the calls), and its loads the script cannot read."""
    overrides = overrides or {}
    paths = {p.relative_to(root).as_posix() for p in (root / PACKAGE_DIR).rglob('*.py')}
    for entry in entries:
        for name in values(entry, 'modules') if not subsystem(entry) else []:
            if Path(name).is_absolute() or '..' in Path(name).parts:
                continue
            target = root / name
            members = target.rglob('*.py') if target.is_dir() else [target]
            paths.update(p.relative_to(root).as_posix() for p in members if p.suffix == '.py' and p.is_file())
    paths.update(overrides)
    paths = {p for p in paths if overrides.get(p, '') is not None}
    owners = {p: {e['id'] for e in entries if covers(e, p)} for p in paths}
    imports, loads, unread = {}, {}, {}
    for path in sorted(paths):
        if not owners[path]:
            continue
        if path in overrides:
            rows, found = text_imports(overrides[path], path), text_loads(overrides[path], path)
        else:
            kept = file_facts(root, path)
            rows, found = kept[3], kept[6]
        imports[path] = sorted(resolve_imports(rows, path, paths))
        reached, missed = resolve_loads(found, path, paths)
        if reached:
            loads[path] = reached
        if missed:
            unread[path] = missed
    return owners, imports, loads, unread


def component_graph(root: Path, entries: list[dict], overrides=None, files=None) -> dict:
    """Map component pairs to sorted module evidence, optionally at a base revision.
    `files` is what `module_graph` returned for the same arguments, when the caller has it."""
    owners, imports, _, _ = files or module_graph(root, entries, overrides)
    edges = {}
    for path, targets in imports.items():
        for target in targets:
            for caller in sorted(owners[path] - owners[target]):
                for callee in sorted(owners[target]):
                    edges.setdefault((caller, callee), []).append((path, target))
    return {edge: sorted(set(pairs)) for edge, pairs in sorted(edges.items())}


def run_graph(root: Path, entries: list[dict], overrides=None, files=None) -> dict:
    """Map component pairs to the run-time loads between them, optionally at a base revision: for each
    pair, the loads read from the code as (source, target, line, how), one per pair of files with its
    first line, and whether the caller's entry states the load (`also_runs`). A pair is here when the
    code shows a load or the entry states one."""
    owners, _, loads, _ = files or module_graph(root, entries, overrides)
    found = {}
    for path, targets in loads.items():
        for target, calls in targets.items():
            line, how = min(calls)
            for caller in sorted(owners[path] - owners[target]):
                for callee in sorted(owners[target]):
                    found.setdefault((caller, callee), [[], False])[0].append((path, target, line, how))
    components = {e['id'] for e in entries if not subsystem(e)}
    for entry in entries:
        for callee in values(entry, 'also_runs') if not subsystem(entry) else []:
            if callee in components and callee != entry['id']:
                found.setdefault((entry['id'], callee), [[], False])[1] = True
    return {edge: (sorted(loads, key=lambda row: (row[0], row[2], row[1], row[3])), stated)
            for edge, (loads, stated) in sorted(found.items())}


def private(path: str) -> bool:
    """Whether a package file is private by its name: the file, or a folder above it inside the
    package, starts with one underscore. `__init__.py` and `__main__.py` are not."""
    parts = Path(path).relative_to(PACKAGE_DIR).parts if path.startswith(PACKAGE_DIR + '/') else Path(path).parts
    return any(part.startswith('_') and not part.startswith('__') for part in parts)


def relations(entries: list[dict], edges: dict, runs: dict | None = None) -> dict:
    result = {e['id']: {'uses': set(), 'used_by': set(), 'runs': set(), 'run_by': set(), 'part_of': set()}
              for e in entries}
    for caller, callee in edges:
        result[caller]['uses'].add(callee)
        result[callee]['used_by'].add(caller)
    for caller, callee in runs or ():
        result[caller]['runs'].add(callee)
        result[callee]['run_by'].add(caller)
    for entry in entries:
        if not subsystem(entry):
            continue
        members = set(values(entry, 'components')) & result.keys()
        result[entry['id']]['members_uses'] = set().union(*(result[m]['uses'] for m in members)) - members
        for member in members:
            result[member]['part_of'].add(entry['id'])
    return result


def direct_edges(edges: dict) -> dict:
    """The edges without the imports a package __init__ makes: re-exporting its own modules is not a tangle."""
    return {edge: [pair for pair in pairs if not pair[0].endswith('/__init__.py')] for edge, pairs in edges.items()}


def cycle_groups(pairs) -> list[list[str]]:
    """The groups of two or more names that reach each other along (caller, callee) pairs, largest first."""
    targets = {}
    for caller, callee in pairs:
        targets.setdefault(caller, set()).add(callee)
        targets.setdefault(callee, set())
    order, low, stack, groups = {}, {}, [], []

    def enter(name):
        order[name] = low[name] = len(order)
        stack.append(name)
        return name, iter(sorted(targets[name]))

    for start in sorted(targets):
        work = [] if start in order else [enter(start)]
        while work:
            name, rest = work[-1]
            for target in rest:
                if target not in order:
                    work.append(enter(target))
                    break
                if target in stack:
                    low[name] = min(low[name], order[target])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[name])
                if low[name] == order[name]:
                    at = stack.index(name)
                    if len(stack) - at > 1:
                        groups.append(sorted(stack[at:]))
                    del stack[at:]
    return sorted(groups, key=lambda group: (-len(group), group))


def listing(ids, cap=None) -> str:
    names = sorted(ids)
    if cap and len(names) > cap:
        names = names[:cap] + [f'… +{len(names) - cap} more (graph.md)']
    return ', '.join(names) or '(none)'


def rewrite(text: str, entries: list[dict], edges: dict, runs: dict | None = None) -> str:
    """Replace only generated fields, preserving the authored catalog content."""
    links = relations(entries, edges, runs)
    by_id = {e['id']: e for e in entries}

    def section(match):
        name, body = match[1].strip(), match[2]
        body = re.sub(r'^- (?:uses|used_by|runs|run_by|part_of|members_uses):[^\n]*\n?', '', body, flags=re.M)
        data = links[name]
        if subsystem(by_id[name]):
            line = '- members_uses: ' + listing(data['members_uses'], 12) + '\n'
            body = re.sub(r'(^- components:[^\n]*)(?:\n|$)', lambda m: m[1] + '\n' + line, body, flags=re.M)
        else:
            lines = f'- uses: {listing(data["uses"])}\n- used_by: {listing(data["used_by"], 12)}\n'
            for key in ('runs', 'run_by'):  # run-time loads: only where there is one
                if data[key]:
                    lines += f'- {key}: {listing(data[key], 12)}\n'
            if data['part_of']:
                lines += '- part_of: ' + listing(data['part_of']) + '\n'
            body = re.sub(r'(^- modules:[^\n]*)(?:\n|$)', lambda m: m[1] + '\n' + lines, body, flags=re.M)
        return '### ' + match[1] + '\n' + body

    return ENTRY.sub(section, text)


def graph_text(entries: list[dict], edges: dict, runs: dict | None = None) -> str:
    links = relations(entries, edges, runs)
    lines = ['# Component import graph', '', f'Generated by `{LABEL}`.', '']
    for entry in sorted(entries, key=lambda e: e['id']):
        name = entry['id']
        lines.extend(['### ' + name])
        if subsystem(entry):
            lines.extend(['- members_uses: ' + listing(links[name]['members_uses']), ''])
            continue
        lines.extend(['- uses: ' + listing(links[name]['uses']),
                      '- used_by: ' + listing(links[name]['used_by']), ''])
        for callee in sorted(links[name]['uses']):
            lines.append(f'#### {name} -> {callee}')
            lines.extend(f'- `{source} -> {target}`' for source, target in edges[name, callee][:3])
            lines.append('')
        for callee in sorted(links[name]['runs']):
            loads, stated = runs[name, callee]
            lines.append(f'#### {name} => {callee} (runs)')
            lines.extend(f'- `{source} => {target}`' for source, target, _, _ in loads[:3])
            if stated:
                lines.append('- stated in the entry (`also_runs`)')
            lines.append('')
    return '\n'.join(lines)


def components_text(root: Path, entries: list[dict], edges: dict | None = None, runs: dict | None = None) -> str:
    text = catalog(root).read_text(encoding='utf-8')
    text = rewrite(text, entries, component_graph(root, entries) if edges is None else edges,
                   run_graph(root, entries) if runs is None else runs)
    block = verb_block(entries)
    if VERBS.search(text):
        return VERBS.sub(lambda _: block, text)
    match = re.search(r'^### ', text, re.M)
    offset = match.start() if match else len(text)
    return text[:offset].rstrip() + '\n\n' + block + '\n\n' + text[offset:]


def build_index(root: Path, *, lookup=None) -> tuple[dict[str, str], list[str]]:
    entries = read_components(root)
    external, hits, _, errors = external_inventory(root)
    errors.extend(validate(root, entries, {h['id'] for h in hits}))
    modules, hits = module_inventory(root, entries)
    if lookup is not None:
        lookup.update(entries=entries, modules=hits)
    files = module_graph(root, entries)
    edges, runs = component_graph(root, entries, files=files), run_graph(root, entries, files=files)
    return {**modules, **external, BASE + 'COMPONENTS.md': components_text(root, entries, edges, runs),
            BASE + 'graph.md': graph_text(entries, edges, runs)}, errors


@functools.lru_cache(maxsize=4096)
def tokens(text: str) -> set[str]:
    def stem(word):
        if len(word) > 4 and word.endswith('ies'):
            return word[:-3] + 'y'
        return word[:-1] if len(word) > 3 and word.endswith('s') else word
    return {stem(word) for word in re.findall(r'[a-z0-9]+', text.lower()) if word not in STOPWORDS}


def recorded_external(root: Path) -> tuple[list[dict], dict[str, str]]:
    """Search the recorded catalog even without the dependency installed."""
    hits, versions = [], {}
    for path in sorted((root / BASE / 'external').glob('*.md')):
        text = path.read_text(encoding='utf-8')
        version = re.search(r'^Version: (.+)$', text, re.M)
        if version:
            versions[path.stem] = version[1]
        for line in text.splitlines():
            if not line.startswith('| `'):
                continue
            columns = [v.strip() for v in re.split(r'(?<!\\)\|', line)[1:-1]]
            if len(columns) != 4:
                continue
            name = columns[0].strip('`').split('(', 1)[0]
            description = columns[3].replace(r'\|', '|')
            hits.append({'kind': 'external', 'id': name, 'summary': description,
                         'text': name + ' ' + description})
    return hits, versions


def tree_search_settings(root: Path, tree: str | None) -> dict:
    """Configuration belongs to the same Git view as its module and evidence files."""
    if PLUGIN:
        path = root / '.devtools/components_index.settings.json'
    else:
        path = SETTINGS_FILE
    if tree is None or not path.is_relative_to(root):
        return load_settings(path)
    name = path.relative_to(root).as_posix()
    row = git_bytes(root, 'ls-tree', '-z', tree, '--', name)
    if not row:
        return DEFAULT_SETTINGS
    if not row.startswith((b'100644 blob ', b'100755 blob ')):
        settings_error(f'{name}: expected a regular settings file in {tree[:12]}')
    return validated_settings(path, json.loads(files_at(root, tree, [name])[name]))


def search_inputs(root: Path, tree: str | None, settings: dict | None = None) -> dict[str, bytes]:
    """Read counted modules and structured evidence from one tree, index tree, or checkout."""
    settings = SETTINGS if settings is None else settings
    source_dirs = [settings['package_dir'].strip('/')]
    if settings['count_extra_dirs']:
        source_dirs.extend(settings['extra_source_dirs'])
    directories = [Path(os.path.normpath(root / d)).relative_to(root) for d in source_dirs]
    docs = settings['docs_dir'].strip('/') + '/'
    records = tuple(docs + name + '/' for name in ('receipts', 'decisions', 'overrides'))
    def wanted(name):
        if name in {docs + 'COMPONENTS.md', docs + 'search-rules.json'}:
            return True
        if name.endswith('.json') and any(name.startswith(prefix) and '/' not in name[len(prefix):] for prefix in records):
            return True
        if not name.endswith('.py'):
            return False
        path = Path(name)
        return any(path.is_relative_to(d) and counted_source(path.relative_to(d)) for d in directories)
    if tree is not None:
        return files_at(root, tree, [name for name in tree_files(root, tree) if wanted(name)])
    names = set(git_paths(root, 'ls-files', '-z', '--cached', '--others', '--exclude-standard'))
    files = {}
    for name in names:
        if name and wanted(name):
            path = root / name
            if path.is_file() and not any(p.is_symlink() for p in (path, *path.parents) if p.is_relative_to(root)):
                files[name] = path.read_bytes()
    return files


class SearchFinding(ValueError):
    """A readable search record violates a mandatory requirement."""


class SearchInputError(ValueError):
    """The supplied evidence or rule document could not be read."""


def search_json(path, raw):
    try:
        return json.loads(raw)
    except ValueError as exc:
        raise SearchInputError(f'{path}: {exc}') from exc


def project_search_rules(files, docs):
    path = docs + 'search-rules.json'
    if path not in files:
        return {}
    doc = search_json(path, files[path])
    if not isinstance(doc, dict) or not isinstance(doc.get('rules'), list):
        raise SearchInputError(f'{path}: expected a rules list')
    return {'rules': doc['rules']}


def validate_search_record(kind, identifier, row):
    if kind == 'receipts':
        head = row.get('head')
        if (row.get('id') != identifier or not isinstance(row.get('query'), str) or not isinstance(head, str)
                or not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', head)):
            raise SearchInputError(f'invalid search receipt: {identifier}')
        hits = row.get('hits')
        if (not isinstance(hits, list) or any(not isinstance(h, dict) or not isinstance(h.get('kind'), str)
                or not isinstance(h.get('id'), str) for h in hits) or not isinstance(row.get('time'), str)):
            raise SearchInputError(f'incomplete search receipt: {identifier}')
        record_strings(row, 'modules')
        binding = row.get('ontology')
        if binding is not None:
            if (not isinstance(binding, dict) or not isinstance(binding.get('path'), str)
                    or not isinstance(binding.get('sha256'), str)
                    or not re.fullmatch(r'[0-9a-f]{64}', binding['sha256'])):
                raise SearchInputError(f'invalid ontology binding: {identifier}')
            path = Path(binding['path'])
            if path.is_absolute() or '..' in path.parts or path == Path('.'):
                raise SearchInputError(f'invalid ontology snapshot path: {identifier}')
            record_strings(binding, 'mappings')
    else:
        reason = row.get('reason')
        if kind == 'overrides' and (not isinstance(reason, str) or not reason.strip()):
            raise SearchFinding(f'override {identifier} needs a reason')
        if kind == 'decisions':
            if row.get('action') not in ('reuse', 'adapt', 'new') or not isinstance(reason, str) or not reason.strip():
                raise SearchInputError(f'invalid search decision: {identifier}')
            record_strings(row, 'receipts')
        record_strings(row, 'files')


def search_records(files, kind, docs=None, *, baseline=False):
    """Only a complete valid record can supply evidence, even in the comparison's parent."""
    prefix = (BASE if docs is None else docs) + kind + '/'
    for path, raw in sorted(files.items()):
        if path.startswith(prefix) and path.endswith('.json'):
            identifier = path[len(prefix):-5]
            try:
                record = search_json(path, raw)
                if not isinstance(record, dict) or not re.fullmatch(r'[A-Za-z0-9_-]+', identifier) or record.get('version') != 1:
                    raise SearchInputError(f'{path}: invalid version or record id')
                validate_search_record(kind, identifier, record)
            except (SearchFinding, SearchInputError):
                if baseline:
                    continue
                raise
            yield identifier, record


def record_strings(record, key):
    values = record.get(key)
    if not isinstance(values, list) or not all(isinstance(v, str) and v for v in values):
        raise SearchInputError(f'{key} must be a list of nonempty strings')
    return values


def view_file(root: Path, tree: str | None, name: str) -> bytes | None:
    # Read a regular file in this view, including an untracked working copy.
    relative = Path(name)
    if relative.is_absolute() or '..' in relative.parts:
        raise ValueError(f'expected a project-relative path: {name}')
    name = relative.as_posix()
    if tree is not None:
        field = git_bytes(root, '--literal-pathspecs', 'ls-tree', '-z', tree, '--', name)
        if field.startswith((b'100644 blob ', b'100755 blob ')):
            return files_at(root, tree, [name])[name]
    else:
        path = root / relative
        if path.is_file() and not any(p.is_symlink() for p in (path, *path.parents) if p.is_relative_to(root)):
            return path.read_bytes()
    return None


def phase_register(root, tree):
    config = '.devtools/phase_tool.settings.json'
    if not PLUGIN:
        config = '.claude/skills/process-phase/scripts/phase_tool.settings.json'
        receipt = json.loads(view_file(root, tree, '.devtools-receipt.json') or b'{}')
        for dest, row in receipt.get('files', {}).items():
            if isinstance(row, dict) and row.get('origin') == 'skills/phase/process-phase/scripts/phase_tool.py':
                config = Path(dest).with_suffix('.settings.json').as_posix()
                break
    settings = json.loads(view_file(root, tree, config) or b'{}')
    if not isinstance(settings, dict) or not isinstance(settings.get('planning_dir', ''), str):
        raise ValueError(f'{config}: expected an object with an optional planning_dir string')
    planning = Path(settings.get('planning_dir', '.planning'))
    name = (planning / 'DECISIONS.md').as_posix()
    register = view_file(root, tree, name)
    if register is None and view_file(root, tree, (planning / 'STATE.md').as_posix()) is None:
        return name, None
    # Same row grammar as phase_tool.DEC_ROW, including canonical three- and four-digit IDs.
    return name, re.findall(r'^\|\s*(DEC-(?:[1-9][0-9]{3}|[0-9]{3}))\s*\|', (register or b'').decode('utf-8'), re.M)


def ontology_receipt_current(root, tree, head, catalogue, binding):
    """Check the bound snapshot, catalogue and cited source in the selected view."""
    try:
        raw = view_file(root, tree, binding['path'])
        if raw is None or hashlib.sha256(raw).hexdigest() != binding['sha256']:
            return False
        snapshot = search_json(binding['path'], raw)
        if snapshot['format'] != 'devtools-ontology/1' or snapshot['revision'] != head:
            return False
        mappings = snapshot['mappings']
        if not isinstance(mappings, dict):
            return False
        if view_file(root, tree, catalogue) != view_file(root, head, catalogue):
            return False
        source_digests = {}
        for identifier in binding['mappings']:
            row = mappings[identifier]
            locators = row['mapping']['evidence']
            if row['state'] != 'active' or not locators:
                return False
            for locator in locators:
                name = locator['path']
                if name not in source_digests:
                    source = view_file(root, tree, name)
                    source_digests[name] = hashlib.sha256(source).hexdigest() if source is not None else None
                if source_digests[name] != locator['sha256']:
                    return False
    except (KeyError, TypeError, ValueError):
        return False
    return True


def receipt_ancestors(root, revision, heads, *, limit=4096):
    """Share a bounded history walk. Resolve older or missing heads individually."""
    if not heads:
        return set()
    recent = git(root, 'rev-list', f'--max-count={limit}', revision, '--').splitlines()
    found = heads.intersection(recent)
    if len(recent) == limit:
        for head in heads - found:
            if git(root, 'merge-base', head, revision, check=False).strip() == head:
                found.add(head)
    return found


def search_facts(root, files, revision, docs=None, *, tree=None, baseline=False):
    docs = BASE if docs is None else docs
    modules = sorted(path for path in files if path.endswith('.py'))
    entries = parse_components(files.get(docs + 'COMPONENTS.md', b'').decode('utf-8'))
    facts = {'module': [{'path': p} for p in modules],
             'assigned': [{'path': p} for p in modules if any(covers(e, p) for e in entries)]}
    def add(relation, **roles):
        facts.setdefault(relation, []).append(roles)
    observed_by_receipt = {}
    eligible = set()
    receipts = list(search_records(files, 'receipts', docs, baseline=baseline))
    ancestry = receipt_ancestors(root, revision, {row['head'] for _, row in receipts})
    for receipt, row in receipts:
        head = row['head']
        observed = set(row['modules'])
        observed_by_receipt[receipt] = observed
        binding = row.get('ontology')
        if head in ancestry and (
                not binding or ontology_receipt_current(root, tree, head, docs + 'COMPONENTS.md', binding)):
            eligible.add(receipt)
            add('eligible', receipt=receipt)
        for path in sorted(observed):
            add('observed', receipt=receipt, path=path)
    omitted = set()
    for decision, row in search_records(files, 'decisions', docs, baseline=baseline):
        add('known_decision', decision=decision)
        citations = row['receipts']
        add('unresolved_receipts', decision=decision, count=sum(r not in eligible for r in citations))
        for receipt in citations:
            add('decision_receipt', decision=decision, receipt=receipt)
        for path in row['files']:
            add('decision_file', decision=decision, path=path)
            for receipt in citations:
                if receipt in observed_by_receipt and path not in observed_by_receipt[receipt]:
                    omitted.add((receipt, path))
    for receipt, path in sorted(omitted):
        add('omitted', receipt=receipt, path=path)
    overrides = {}
    records = list(search_records(files, 'overrides', docs, baseline=baseline))
    if records:
        register, decision_ids = phase_register(root, tree)
    for identifier, row in records:
        reason = row['reason']
        if decision_ids is not None and decision_ids.count(str(row.get('decision', ''))) != 1:
            if baseline:
                continue
            raise SearchFinding(f'override {identifier} needs a decision id in {register}')
        for path in row['files']:
            add('overridden', path=path)
            overrides[path] = f'override {identifier}: {shown(path)}: {shown(reason)}'
    return facts, overrides, entries


def search_comparison(root, parent, tree, revision, label, staged=False):
    settings = tree_search_settings(root, tree)
    if not settings['require_search']:
        return None
    old_settings = tree_search_settings(root, parent)
    before = search_inputs(root, parent, old_settings)
    after = search_inputs(root, tree, settings)
    docs = settings['docs_dir'].strip('/') + '/'
    base, _, _ = search_facts(root, before, parent, old_settings['docs_dir'].strip('/') + '/', tree=parent, baseline=True)
    head, overrides, entries = search_facts(root, after, revision, docs, tree=tree)
    diff_args = [parent, tree] if tree else [parent]
    notes = []
    paths = [row['path'] for row in head['module']]
    changed_names = {}
    additions = {}
    for field in git_paths(root, 'diff', '--relative', '--no-ext-diff', '--no-textconv', '--no-renames', '--numstat', '-z', *diff_args, '--', '.'):
        if field:
            count, _, name = field.split('\t', 2)
            if count.isdigit():
                additions[name] = int(count)
    for path in paths:
        if before.get(path) == after[path]:
            continue
        if path not in before:
            head.setdefault('added', []).append({'path': path})
        elif additions.get(path, 0) > settings['growth_lines']:
            head.setdefault('grown', []).append({'path': path})
        if path in overrides:
            notes.append(overrides[path])
        if staged:
            changed_names[path] = lead_names(after[path], path) - lead_names(before.get(path), path)
    if any(changed_names.values()):
        definitions = {p: lead_names(after[p], p) for p in paths}
        for path, names in sorted(changed_names.items()):
            for entry in entries:
                if subsystem(entry) or covers(entry, path):
                    continue
                other = set().union(*(definitions[p] for p in paths if covers(entry, p)))
                verbs = [name_words(v) for v in entry.get('verbs', '').split(',')]
                for name in sorted(names):
                    if name in other or name_words(name) in verbs:
                        notes.append(f'lead: {shown(path)} adds {name}; see {entry["id"]}')
    result = {'label': label, 'head': head, 'base': base, 'notes': notes}
    result.update(project_search_rules(after, docs))
    return result


def search_views(root, base, staged, revision_range):
    if revision_range:
        match = re.fullmatch(r'([^.][^\s]*?)\.\.([^.][^\s]*)', revision_range)
        if not match or revision_range.startswith('-') or '...' in revision_range:
            raise ValueError('expected --range BASE..TIP')
        start, stop = [git(root, 'rev-parse', '--verify', '--end-of-options', ref+'^{commit}').strip() for ref in match.groups()]
        comparisons = []
        empty = git(root, 'hash-object', '-t', 'tree', '/dev/null').strip()
        for line in git(root, 'rev-list', '--reverse', '--topo-order', '--parents', start+'..'+stop).splitlines():
            sha, *parents = line.split()
            comparison = search_comparison(root, parents[0] if parents else empty, sha, sha, sha[:12])
            if comparison is not None:
                comparisons.append(comparison)
        return comparisons
    head = git(root, 'rev-parse', '--verify', 'HEAD', check=not staged).strip()
    if not head:  # An unborn branch has an empty parent tree for its first staged change.
        head = git(root, 'hash-object', '-t', 'tree', '/dev/null').strip()
    parent = head if staged else git(root, 'merge-base', base, head).strip()
    tree = git(root, 'write-tree').strip() if staged else None
    comparison = search_comparison(root, parent, tree, head, 'staged' if staged else 'working tree', staged)
    return [comparison] if comparison is not None else []


def lead_names(data, path):
    """Optional duplicate leads can only use sources with readable definitions."""
    try:
        return public_names(data, path)
    except (SyntaxError, ValueError, LookupError):
        return set()


def judge_search(root, comparisons, *, stdout=None):
    checker = Path(__file__).resolve().with_name('rules_check.py')
    if not checker.is_file():
        checker = root / '.claude/skills/components/scripts/rules_check.py'
    if not checker.is_file():
        print('require_search needs the components rule checker; install the components skill', file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        packet = Path(tmp) / 'search.json'
        packet.write_text(json.dumps({'comparisons': comparisons}), encoding='utf-8')
        return subprocess.run([sys.executable, '-I', str(checker), '--root', str(root),
                               'check', '--search', str(packet)], cwd=root, stdout=stdout).returncode


BRIEF_PREFIX = b'<!-- component-search: '


def search_file_paths(root, names):
    """Give the two evidence writers the same project-relative spelling as Git."""
    project = root.resolve()
    paths = []
    for name in names:
        path = Path(name)
        if (path.is_absolute() or not path.parts or '..' in path.parts
                or not (project / path).resolve().is_relative_to(project)):
            raise ValueError(f'--file needs a project-relative file path: {name!r}')
        paths.append(path.as_posix())
    return paths


def check_search_brief(root, args):
    if args.write:
        path = args.write
        if path.is_symlink():
            raise ValueError('brief --write needs a regular file')
        if not args.decision or not args.file:
            raise ValueError('brief --write needs --decision and --file')
        raw = path.read_bytes() if path.is_file() else b''
        # Preserve the author's prose bytes, including its original line endings.
        prose = b''.join(line for line in raw.splitlines(keepends=True) if not line.startswith(BRIEF_PREFIX))
        metadata = json.dumps({'version': 1, 'decisions': args.decision,
                               'files': search_file_paths(root, args.file)}).encode()
        path.write_bytes(BRIEF_PREFIX + metadata + b' -->\n' + prose)
        return 0
    # With --run the coder owns stdout, including its JSON/JSONL transcript.
    diagnostics = sys.stderr if args.run else sys.stdout
    if not SETTINGS['require_search']:
        print('skip: require_search is off', file=diagnostics, flush=True)
        if not args.run:
            return 0
    raw = args.brief_check.read_bytes()
    if SETTINGS['require_search']:
        matches = [line for line in raw.splitlines() if line.startswith(BRIEF_PREFIX)]
        if len(matches) != 1 or not matches[0].endswith(b' -->'):
            raise ValueError('brief needs exactly one component-search data line')
        meta = json.loads(matches[0][len(BRIEF_PREFIX):-4])
        if not isinstance(meta, dict) or meta.get('version') != 1:
            raise ValueError('unknown component-search brief format')
        files = search_inputs(root, None)
        revision = git(root, 'rev-parse', 'HEAD').strip()
        decisions = record_strings(meta, 'decisions')
        # The brief judges its own evidence, even while other decisions are being drafted.
        evidence = {}
        for decision in decisions:
            path = f'{BASE}decisions/{decision}.json'
            if path in files:
                evidence[path] = files[path]
        for _, row in search_records(evidence, 'decisions'):
            for receipt in record_strings(row, 'receipts'):
                path = f'{BASE}receipts/{receipt}.json'
                if path in files:
                    evidence[path] = files[path]
        brief_facts, _, _ = search_facts(root, evidence, revision)
        brief_facts.update(brief=[{'brief': 'input'}],
                           brief_decision=[{'brief': 'input', 'decision': d} for d in decisions],
                           allowed=[{'brief': 'input', 'path': p} for p in record_strings(meta, 'files')])
        comparison = {'label': 'brief', 'head': brief_facts}
        comparison.update(project_search_rules(files, BASE))
        code = judge_search(root, [comparison], stdout=diagnostics)
        if code:
            return code
        print('brief sha256:', hashlib.sha256(raw).hexdigest(), file=diagnostics, flush=True)
    if args.run:
        argv = [raw.decode('utf-8') if word == '{brief}' else word for word in args.run]
        return subprocess.run(argv, input=None if '{brief}' in args.run else raw).returncode
    return 0


def record_search(root: Path, query: str, hits: list[dict], ontology=None) -> str:
    """Publish a complete receipt under an independent id for each explicit search."""
    receipt = {'query': query,
               'time': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'head': git(root, 'rev-parse', '--verify', 'HEAD').strip(),
               'modules': sorted(counted_modules(root)), 'hits': hits}
    if ontology is not None:
        receipt['ontology'] = ontology
    return write_record(root, 'receipts', receipt)


def write_record(root, kind, record):
    identifier = uuid.uuid4().hex
    record = dict(record, version=1, id=identifier)
    folder = root / BASE / kind
    if not folder.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'{kind} directory must be inside the project')
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / (identifier + '.json')
    temporary = target.with_suffix('.tmp')
    try:
        with temporary.open('x', encoding='utf-8') as stream:
            json.dump(record, stream, indent=2)
            stream.write('\n')
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return identifier


def search(root: Path, query: str, limit: int | None = 5, *,
           entries=None, modules=None, external=None, cache: bool = True, exclude_terms=()) -> list[dict]:
    """The hits that share a word with the query, best first, each with its ``matched`` words.

    A module hit also carries ``symbols``: the names, private ones included, whose
    signature or docstring shares a word with the query, those sharing the most words
    first, each with its ``matched`` words and its line. A symbol never shares more words than its module.
    """
    entries = read_components(root) if entries is None else entries
    external = recorded_external(root)[0] if external is None else external
    modules = module_inventory(root, entries, cache)[1] if modules is None else modules
    external, modules = [dict(hit) for hit in external], [dict(hit) for hit in modules]  # the caller's lists are not changed
    hits = [{'kind': 'subsystem' if subsystem(e) else 'component', 'retired': is_retired(e),
             'id': e['id'] + (f' ({e["status"]})' if is_retired(e) else ''),
             'summary': e.get('does', ''), 'flow': e.get('flow', ''),
             'text': ' '.join(e.get(k, '') for k in ('id', 'does', 'verbs'))} for e in entries]
    # Component context also makes dependency names discoverable by capability vocabulary.
    for hit in external:
        hit['text'] += ' ' + ' '.join(e.get('does', '') + ' ' + e.get('verbs', '')
                                     for e in entries if hit['id'] in values(e, 'external'))
    words = tokens(query).difference(exclude_terms)
    ranked = []
    for hit in hits + external + modules:
        hit['matched'] = sorted(words.intersection(SPLIT.get(hit['text']) or tokens(hit['text'])))
        overlap = len(hit['matched'])
        if overlap:
            ranked.append((overlap, hit))
            if hit['kind'] == 'module':
                found = []
                for symbol in hit['symbols']:
                    symbol = {**symbol, 'matched': sorted(words.intersection(tokens(symbol['text'])))}
                    if symbol['matched']:
                        found.append(symbol)
                hit['symbols'] = sorted(found, key=lambda s: (-len(s['matched']), s['line']))
    order = {'subsystem': 0, 'component': 1, 'external': 2, 'module': 3}
    # On a tie a retired component comes after the others: the first hit is the one to call.
    ranked.sort(key=lambda pair: (-pair[0], order[pair[1]['kind']], pair[1].get('retired', False), pair[1]['id']))
    return [h for _, h in ranked[:None if limit is None else max(0, limit)]]


def ontology_search(root: Path, path: str, query: str, entries: list[dict], limit: int):
    """Look up exact IDs in current reviewed assertions and show their source provenance."""
    relative = Path(path)
    if relative.is_absolute() or '..' in relative.parts or relative == Path('.'):
        raise SearchInputError("expected a project-relative ontology snapshot path")
    raw = view_file(root, None, path)
    if raw is None:
        raise SearchInputError("ontology snapshot must be a regular project-relative file")
    data = search_json(path, raw)
    revision = git(root, 'rev-parse', '--verify', 'HEAD').strip()
    tree = git(root, 'rev-parse', '--verify', 'HEAD^{tree}').strip()
    if (not isinstance(data, dict) or data.get('format') != 'devtools-ontology/1'
            or data.get('revision') != revision or data.get('tree') != tree
            or git(root, 'status', '--porcelain', '--untracked-files=no')):
        raise SearchInputError("ontology snapshot does not match the clean current Git view")

    listed = {entry['id']: entry for entry in entries if not subsystem(entry)}
    requested = query.strip().casefold()
    ranked = {}
    supported = {}
    source_bytes = {}

    def offer(component, authority, summary, mapping):
        score = (component.casefold() == requested, authority)
        hit = {'kind': 'component', 'id': component, 'summary': summary, 'matched': [query]}
        supported.setdefault(component, {})[mapping] = summary
        if component not in ranked or score > ranked[component][0]:
            ranked[component] = (score, hit)

    try:
        rows = data['mappings']
        inventory = data['inventory']
        if not isinstance(rows, dict) or not isinstance(inventory, dict):
            raise ValueError("expected mapping and census objects")
        unknown = sum(row['disposition'] in ('unresolved', 'unsupported') for row in inventory.values())
        stale = sum(row['state'] == 'stale' for row in rows.values())
        if any(row['state'] not in ('active', 'stale', 'withdrawn') for row in rows.values()):
            raise ValueError("invalid mapping state")
        for identifier, row in sorted(rows.items()):
            if row['state'] != 'active':
                continue
            mapping = row['mapping']
            for field in ('ruling', 'author', 'reviewer', 'responsibility', 'assertion', 'review_sha256'):
                if not isinstance(mapping[field], str) or not mapping[field].strip():
                    raise ValueError(f"invalid reviewed mapping field: {field}")
            if (not re.fullmatch(r'[0-9a-f]{64}', mapping['review_sha256'])
                    or mapping['author'].strip() == mapping['reviewer'].strip()
                    or not mapping['evidence']):
                raise ValueError("mapping has no independent ruling and source evidence")
            spans = []
            for loc in mapping['evidence']:
                filename = loc['path']
                if filename not in source_bytes:
                    blob = view_file(root, tree, filename)
                    source_bytes[filename] = (hashlib.sha256(blob).hexdigest(), len(blob.splitlines())) if blob else None
                item = source_bytes[filename]
                if (not item or item[0] != loc['sha256'] or type(loc['start']) is not int
                        or type(loc['end']) is not int or not 1 <= loc['start'] <= loc['end'] <= item[1]):
                    raise ValueError(f"reviewed source locator is stale: {filename}")
                spans.append(f'{shown(filename)}:{loc["start"]}-{loc["end"]}')
            locations = ', '.join(spans)
            relation = mapping['relation']
            names = mapping['components']
            if ((relation, len(names)) not in {('owns', 1), ('delegates', 2)}
                    or len(set(names)) != len(names) or any(name not in listed for name in names)):
                raise ValueError("reviewed mapping has invalid component endpoints")
            if any(is_retired(listed[name]) for name in names):
                stale += 1
                continue
            subject = names[0]
            target = f' -> {names[1]}' if relation == 'delegates' else ''
            summary = (f'{relation} {subject}{target}: {mapping["assertion"]} '
                       f'[{locations}; ruling {mapping["ruling"]}]')
            identifiers = {identifier, mapping['responsibility'], *names}
            if requested not in {name.casefold() for name in identifiers}:
                continue
            for position, component in enumerate(names):
                alias = f'delegate target: {summary}' if position == 1 else summary
                offer(component, 3 if relation == 'owns' else 2 - position, alias, identifier)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError) as exc:
        raise SearchInputError(f'invalid ontology snapshot: {exc}') from exc

    ordered = sorted(ranked.values(), key=lambda item: (
        *(-value for value in item[0]), item[1]['id'],
    ))[:max(0, limit)]
    hits = [hit for _, hit in ordered]
    selected = {hit['id'] for hit in hits}
    relations = [f'additional reviewed assertion: {component}: {summary}'
                 for component in sorted(selected)
                 for summary in supported.get(component, {}).values()
                 if summary != ranked[component][1]['summary']]
    try:
        observed = data.get('structure', {}).get('evidence', {})
        for key, label, field in (('component_uses', 'imports', 'imports'), ('component_runs', 'loads', 'loads')):
            for edge in observed.get(key, []):
                caller, callee = edge['caller'], edge['callee']
                if caller in selected and callee in selected and edge[field]:
                    sources = json.dumps(edge[field], ensure_ascii=True)
                    relations.append(f'observed {label}: {caller} -> {callee} [{sources}]')
    except (AttributeError, KeyError, TypeError) as exc:
        raise SearchInputError(f'invalid ontology structural evidence: {exc}') from exc
    binding = {'path': Path(path).as_posix(), 'sha256': hashlib.sha256(raw).hexdigest(),
               'mappings': sorted({key for component in selected for key in supported.get(component, {})})}
    return hits, binding, sorted(set(relations)), (
        f'ontology coverage: {unknown} unsupported or unresolved paths, {stale} stale mappings'
    )


def coverage_line(root: Path, entries: list[dict]) -> str:
    unassigned, total = coverage(root, entries)
    _, versions = recorded_external(root)
    external = ', '.join(f'{k} {v}' for k, v in versions.items()) or 'none'
    return f'coverage: {total - len(unassigned)}/{total} {counted_dirs()} modules assigned to components; external: {external}'


def generated_paths(root: Path) -> set[str]:
    return {p.relative_to(root).as_posix() for folder in ('modules', 'external')
            for p in (root / BASE / folder).glob('*.md')}


def external_skips(root: Path) -> dict[str, str]:
    """Explain recorded inventories that cannot be reproduced by this installation."""
    config = external_config(root)
    _, versions = recorded_external(root)
    skipped = {}
    for name in sorted(config.keys() & versions.keys()):
        try:
            installed = metadata.version(name)
        except metadata.PackageNotFoundError:
            installed = None
        if installed != versions[name]:
            relative = f'external/{name}.md'
            skipped[BASE + relative] = (
                f'skipped {relative}: installed {installed or "none"} != recorded {versions[name]}')
    return skipped


def generated_bytes(text: str) -> bytes:
    """A generated file's text as it is written and checked: UTF-8, with a module name that is not UTF-8 (held as
    os.fsdecode spells it) written with a backslash escape in place of the byte, as the output prints it."""
    return text.encode('utf-8', errors='backslashreplace')


def stale_files(root: Path, files: dict[str, str] | None = None) -> list[str]:
    """Return sorted stale or missing index paths without writing or printing."""
    if files is None:
        files, _ = build_index(root)
    stale = generated_paths(root) - files.keys()
    different = [name for name, text in files.items()
                 if not (root / name).is_file() or (root / name).read_bytes() != generated_bytes(text)]
    return sorted((set(different) | stale) - external_skips(root).keys())


def write_or_check(root: Path, check: bool, strict: bool = False) -> int:
    files, errors = build_index(root)
    for message in external_skips(root).values():
        print(message)
    if check:
        stale = stale_files(root, files)
        for name in stale:
            print(shown(f'stale or missing: {name}'))
        for error in errors:
            print(shown(error))
        baseline = root / BASE / 'unassigned-baseline.txt'
        refused = strict and baseline.is_file() and not SETTINGS['allow_baseline']
        if refused:
            print(shown(f'baseline refused: {BASE}unassigned-baseline.txt exists and allow_baseline is false '
                        f'(give its modules a component, then delete the file)'))
        tolerated = set(baseline.read_text(encoding='utf-8').split()) if baseline.is_file() and not refused else set()
        unassigned = [p for p in coverage(root, read_components(root))[0] if p not in tolerated] if strict else []
        for path in unassigned:
            print(shown(f'no component: {path} (add it to the modules of an entry in {BASE}COMPONENTS.md)'))
        return int(bool(stale or errors or unassigned or refused))
    if errors:
        for error in errors:
            print(shown(error), file=sys.stderr)
        return 1
    for name, text in files.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(generated_bytes(text))
    for name in generated_paths(root) - files.keys():
        (root / name).unlink()
    return 0


def git(root: Path, *args: str, check: bool = True) -> str:
    """Output of a git command run in `root`; '' when it fails and `check` is off."""
    try:
        # A byte git writes that is not UTF-8 (a folder name in a message) is kept, not stopped on.
        done = subprocess.run(['git', '-C', str(root), '-c', 'core.quotepath=off', *args],
                              capture_output=True, text=True, errors='surrogateescape')
    except OSError as exc:
        raise ValueError(f'git is not available: {exc}')
    if done.returncode and check:
        raise ValueError(f'git {" ".join(args)}: {done.stderr.strip() or "failed"}')
    return '' if done.returncode else done.stdout


def shown(text: str) -> str:
    """Text as one line of output or of a generated page holds it: a backslash doubled, and each character that is
    not printable (a line break, a carriage return, U+2028, a byte that is not UTF-8 as os.fsdecode holds it) as
    its backslash escape. A name is then one line, no line can be taken for another kind of line, and two names
    never print alike."""
    return ''.join(c if c.isprintable() and c != '\\' else c.encode('unicode_escape').decode('ascii') for c in text)


def git_bytes(root: Path, *args: str, repository_view: bool = False) -> bytes:
    """The output of a git command run in `root`, as the bytes git wrote: no newline translated, no name decoded."""
    try:
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')} if repository_view else None
        done = subprocess.run(['git', '-C', str(root), *args], capture_output=True, env=env)
    except OSError as exc:
        raise ValueError(f'git is not available: {exc}')
    if done.returncode:
        raise ValueError(f'git {" ".join(args)}: {done.stderr.decode(errors="replace").strip() or "failed"}')
    return done.stdout


def git_paths(root: Path, *args: str) -> list[str]:
    """The fields of a git command run with -z, each a name as the file system spells it.

    Read as bytes: read as text, a carriage return in a name becomes a line break, and a name that is not
    UTF-8 stops the read. Each field is decoded as os.fsdecode does, so the name opens the file it names.
    """
    return [os.fsdecode(field) for field in git_bytes(root, *args).split(b'\0')]


def tree_files(root: Path, tree: str):
    """Regular blob paths at an immutable tree, relative to the project's root."""
    for field in git_paths(root, 'ls-tree', '-rz', tree, '--', '.'):
        if field.startswith(('100644 blob ', '100755 blob ')):
            yield field.split('\t', 1)[1]


def files_at(root: Path, commit: str, paths: list[str]) -> dict[str, bytes]:
    """The bytes each path (relative to `root`) had at a commit, read with one git process.

    A name that holds a line break, in the file's own name or in the folder of `root`, cannot be asked for in
    that one process, which reads a name a line: such a file is read with a git process of its own.
    """
    if not paths:
        return {}
    # The folder of `root` under the top of the checkout, as git wrote it: only the line break git ends it with
    # is dropped, so a name that ends in a space, or that is not UTF-8, is still its folder.
    prefix = git_bytes(root, 'rev-parse', '--show-prefix').removesuffix(b'\n')
    asked = {p: commit.encode() + b':' + prefix + os.fsencode(p) for p in paths}
    batch = [p for p in paths if b'\n' not in asked[p]]
    try:
        done = subprocess.run(['git', '-C', str(root), 'cat-file', '--batch'], capture_output=True,
                              input=b''.join(asked[p] + b'\n' for p in batch))
        alone = {p: subprocess.run(['git', '-C', str(root), 'cat-file', 'blob', asked[p]], capture_output=True)
                 for p in paths if b'\n' in asked[p]}
    except OSError as exc:
        raise ValueError(f'git is not available: {exc}')
    texts = {}
    for path, one in alone.items():
        if one.returncode:
            raise ValueError(f'git cannot read {path} at {commit[:7]}: {one.stderr.decode(errors="replace").strip()}')
        texts[path] = one.stdout
    out, at = done.stdout, 0
    for path in batch:
        end = out.find(b'\n', at)
        head = out[at:end].split()
        if done.returncode or end < 0 or len(head) != 3 or head[1] != b'blob':
            raise ValueError(f'git cannot read {path} at {commit[:7]}: {done.stderr.decode(errors="replace").strip()}')
        size = int(head[2])
        texts[path] = out[end + 1:end + 1 + size]
        at = end + size + 2
    return texts


def package_imports(root: Path) -> dict[str, set[str]]:
    """Each package module -> the package modules it imports at run time."""
    available = {p.relative_to(root).as_posix() for p in sources(root, PACKAGE_DIR)}
    return {p: resolve_imports(file_facts(root, p)[3], p, available) for p in sorted(available)}


def draft(root: Path, entries: list[dict], only: str = '', by_importers: bool = False) -> list[str]:
    """Stub entries for the modules no component covers: a starting point, never a catalog."""
    unassigned = [p for p in coverage(root, entries)[0] if p.startswith(only)]
    imports = package_imports(root)
    importers = {}
    for path, targets in imports.items():
        for target in targets:
            importers.setdefault(target, set()).add(path)
    if by_importers:
        unassigned.sort(key=lambda p: (-len(importers.get(p, ())), p))
    folder = root / 'tests'
    tests = {}
    for path in sorted(folder.rglob('test_*.py')) if folder.is_dir() else []:
        tests.setdefault(path.name, path.relative_to(root).as_posix())
    testers = outside_importers(root, sorted(imports))
    lines = [f'# Draft entries for {len(unassigned)} module(s) that no component covers.',
             '# One stub per module. Merge the stubs that are one capability (a path ending in /',
             '# covers a whole folder), rewrite every TODO after reading the code, drop the',
             f'# indented lines, then add the entries to {BASE}COMPONENTS.md.']
    taken = {e['id'] for e in entries}
    for path in unassigned:
        tree = parse(root / path)
        # Compared under the root, so a folder written './tools', 'tools/' or absolute holds 'tools/x.py'.
        folder = next((d for d in (PACKAGE_DIR, *EXTRA_DIRS) if (root / path).is_relative_to(root / d)), PACKAGE_DIR)
        parts = [p for p in (root / path).relative_to(root / folder).with_suffix('').parts if p != '__init__']
        words = [re.sub(r'[^a-z0-9_]', '_', p.lower()).strip('_') or 'x' for p in parts]
        top = PACKAGE.lower() if folder == PACKAGE_DIR else \
            re.sub(r'[^a-z0-9_]', '_', Path(folder).name.lower()).strip('_') or 'x'
        area = words[0] if len(words) > 1 else top
        name = '_'.join(words[1:] if len(words) > 1 else words) or 'package'
        ident = '.'.join(w if w[0].isalpha() else 'x' + w for w in (area, name))
        while ident in taken:
            ident += '_2'
        taken.add(ident)
        names = [row['label'] for row in symbols(tree, methods=False)]
        private = [n.name for n in tree.body if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                   and n.name.startswith('_')]
        if names:
            shown = '; '.join(names[:8]) + (f'; +{len(names) - 8} more' if len(names) > 8 else '')
        elif private:
            shown = f'(none public; {len(private)} private: {some(private, 6)})'
        elif imports.get(path):
            shown = '(defines nothing: it re-exports, or only imports)'
        else:
            shown = '(none)'
        lines.extend(['', f'### {ident}', f'- does: TODO {summary(tree)}', '- verbs: TODO',
                      '- status: canonical', f'- modules: {path}'])
        test = tests.get('test_' + Path(path).name)
        if test:
            lines.append(f'- tests: {test}')
        users = sorted(importers.get(path, ()))
        outside = testers.get(path, [])
        lines.append(f'  symbols: {shown}')
        lines.append(f'  imports: {", ".join(sorted(imports.get(path, ()))) or "(nothing in the package)"}')
        lines.append(f'  imported by ({len(users)}): {some(users, 8) or "nothing in the package"}')
        lines.append(f'  imported from tests and scripts ({len(outside)}): {some(outside, 3) or "none"}')
    return lines


def resolve_base(root: Path, base: str) -> tuple[str, str]:
    """The ref to compare with for `base`, and a line to print when it is not the one asked for ('' otherwise).

    In this order: a name that is no commit is read as origin/<name>, or refused when that is none
    either. A name git reads as a local branch (short or in full; not when a tag has the same
    name) that is strictly behind its configured upstream (they differ, and their merge base is
    the local branch) is read as that upstream, and the line says so. Anything else is read
    as given: a branch level with, ahead of or diverged from its upstream, a branch with no
    upstream, a remote-tracking branch, a tag, a commit. Every git command here only reads.
    """
    def commit(ref):
        return git(root, 'rev-parse', '--verify', '--quiet', ref + '^{commit}', check=False).strip()

    if not commit(base):
        if not commit('origin/' + base):
            raise ValueError(f'no branch or commit named {base}: pass --base <the branch this change will merge into>')
        return 'origin/' + base, ''
    # Only a name git itself reads as a local branch: a tag of the same name wins in git, and so here.
    # An ambiguous name prints nothing, and is read as given.
    full = git(root, 'rev-parse', '--symbolic-full-name', base, check=False).strip()
    branch = full.removeprefix('refs/heads/') if full.startswith('refs/heads/') else ''
    local = commit(full) if branch else ''
    upstream = git(root, 'rev-parse', '--abbrev-ref', '--verify', '--quiet', branch + '@{upstream}',
                   check=False).strip() if branch else ''
    ahead = commit(upstream) if local and upstream else ''
    if not ahead or ahead == local or git(root, 'merge-base', local, ahead, check=False).strip() != local:
        return base, ''
    count = git(root, 'rev-list', '--count', f'{local}..{ahead}', check=False).strip()
    return upstream, (f'{base} ({local[:7]}) is {count} commit(s) behind {upstream} ({ahead[:7]}): '
                      f'comparing with {upstream}')


def base_snapshot(root: Path, base: str) -> tuple[str, str, dict, list[dict], dict, str, dict]:
    """The checkout as it was at the merge base with `base`.

    Returns the name `base` resolved to (`resolve_base`), the merge-base commit, {path that
    differs: its git status letter}, the catalog entries there, for each .py file that differs
    its text there (None when it did not exist): the `overrides` of `component_graph`, the
    line `resolve_base` gave ('' when there is none), and the bytes of those files there, for a
    reader that needs the file's own encoding.
    """
    base, said = resolve_base(root, base)
    anchor = git(root, 'merge-base', base, 'HEAD').strip()
    status = {}
    # With -z git writes each name as it is: without it a name that holds a quote, a backslash or a control
    # character comes quoted, and is no file of any component.
    fields = git_paths(root, 'diff', '--name-status', '--no-renames', '--relative', '-z', anchor)
    status.update(zip(fields[1::2], fields[0::2]))
    for path in filter(None, git_paths(root, 'ls-files', '--others', '--exclude-standard', '-z')):
        status.setdefault(path, 'A')
    old_entries = parse_components(git(root, 'show', f'{anchor}:./{BASE}COMPONENTS.md', check=False))
    overrides = {p: None for p, code in status.items() if p.endswith('.py')}
    # A Git symlink blob contains its target path, which is not Python source.
    # Keep the change for reread checks but only parse regular files at the base.
    blobs = files_at(root, anchor, [p for p in tree_files(root, anchor) if p in overrides])
    overrides.update({p: source_text(data) for p, data in blobs.items()})
    return base, anchor, status, old_entries, overrides, said, blobs


CAPABILITY_MIN_TERMS = 3
CAPABILITY_FILLER = tokens(
    'about above after again also am are as at be because been before below being both can could did do does '
    'doing done down during each either else enough even every few further had has have having here how if '
    'instead just least made make many may might more most much must near need neither never no nor not now '
    'off once one only other ours out over own per quite rather really return s same seem shall should since '
    'so some still such than that their them then there these they thing this those though through too under '
    'until up use used using very via was way were what when where whether which while who whose will would you your'
)


def capability_functions(data: bytes | None, path: str) -> list[dict]:
    """The public callable shapes and query text in an indexed Python module."""
    if data is None:
        return []
    try:
        definitions = symbols(parse_source(data, path), shapes=True)
        result = []
        for row in definitions:
            if 'shape' in row:
                name = CAMEL_BREAK.sub(' ', row['id'].rsplit('.', 1)[-1])
                result.append(dict(row, text=name + ' ' + row['doc'], name_terms=tokens(name)))
        return result
    except (SyntaxError, UnicodeError, LookupError):
        # The index's existing source diagnostics own invalid Python.
        return []


def prior_capabilities(root, anchor, entries):
    """Read indexed module capabilities from the same base that the check judges."""
    active = [entry for entry in entries if not subsystem(entry) and not is_retired(entry)]
    owners = {path: matches for path in tree_files(root, anchor) if path.endswith('.py')
              and (matches := sorted(entry['id'] for entry in active if covers(entry, path)))}
    modules = []
    for path, data in files_at(root, anchor, sorted(owners)).items():
        rows = capability_functions(data, path)
        if rows:
            modules.append(dict(kind='module', id=path, text=' '.join(row['text'] for row in rows),
                                symbols=rows, owners=owners[path]))
    return modules


def capability_leads(root, anchor, paths, entries, blobs):
    """Rank the strongest prior counterpart for each changed public callable."""
    queries = []
    for path in sorted(paths):
        source = root / path
        if not source.is_file() or source.is_symlink():
            continue
        before = {(row['id'], row['shape']) for row in capability_functions(blobs.get(path), path)}
        queries.extend((path, row) for row in capability_functions(source.read_bytes(), path)
                       if (row['id'], row['shape']) not in before and len(tokens(row['text']) - CAPABILITY_FILLER) >= CAPABILITY_MIN_TERMS)
    if not queries:
        return
    prior = prior_capabilities(root, anchor, entries)
    for path, row in queries:
        ranked = search(root, row['text'], limit=None, entries=[], modules=prior, external=[], cache=False,
                        exclude_terms=CAPABILITY_FILLER)
        matches = [(module, hit) for module in ranked for hit in module['symbols']
                   if (module['id'], hit['id']) != (path, row['id']) and len(hit['matched']) >= CAPABILITY_MIN_TERMS]
        if matches:
            def order(pair):
                module, hit = pair
                names = row['name_terms'] | hit['name_terms']
                return -len(names.intersection(hit['matched'])), -len(hit['matched']), module['id'], hit['id']

            module, hit = min(matches, key=order)
            yield (f"{path}:{row['id']} matches {', '.join(module['owners'])} / "
                   f"{module['id']}:{hit['id']} ({', '.join(hit['matched'])}). Record reuse/adapt/reject.")


def changed(root: Path, base: str, strict: bool) -> int:
    """Check the index against the files that differ from the merge base with `base`.

    Exits 1 on a `fail:` line; with `strict` also on a `warn:` line and on a component's `reread:`
    line, which an author answers in the entry (`answered`). A component gets the line when a file
    it holds now, or held at the base, differs, and when its modules line took a file in or gave
    one up, edited or not. The line ends with a lead, which fails nothing: the public names those
    files gained that the entry's does and verbs do not speak of, and the ones they lost that it
    still speaks of. A subsystem's `reread:` line is printed and never fails: a component many
    subsystems share would otherwise ask for an answer from each of them on every change.
    """
    base, anchor, status, old_entries, overrides, said, blobs = base_snapshot(root, base)
    entries = read_components(root)
    files, fails = build_index(root)
    fails = list(fails)
    fails.extend(f'stale or missing: {name} (run `{shlex.quote(sys.executable)} {LABEL} write`)' for name in stale_files(root, files))
    package = set(counted_modules(root))
    for path in sorted(status):
        if status[path] == 'A' and path in package and not any(covers(e, path) for e in entries):
            fails.append(f'no component: {path} (new file; add it to the modules of an entry in {BASE}COMPONENTS.md)')

    old_files = module_graph(root, old_entries, overrides)
    old_edges = component_graph(root, old_entries, overrides, files=old_files)
    old_runs = run_graph(root, old_entries, overrides, files=old_files)
    retired = {e['id']: e['status'] for e in entries
               if e.get('status') == 'deprecated' or e.get('status', '').startswith('duplicate-of ')}
    known = {e['id'] for e in old_entries}  # a component first described in this change has no "before"
    existed = {p.relative_to(root).as_posix() for p in (root / PACKAGE_DIR).rglob('*.py')}
    existed |= {p for p, text in overrides.items() if text is not None}

    def imported_before(path, target):
        """Whether the file already imported the target at the base (so a regrouping of entries is not news)."""
        if path not in status:
            return True
        text = overrides.get(path)
        return bool(text) and target in resolve_imports(text_imports(text, path), path, existed)

    def loaded_before(path, target):
        """Whether the file already loaded or ran the target at the base."""
        if path not in status:
            return True
        text = overrides.get(path)
        return bool(text) and target in resolve_loads(text_loads(text, path), path, existed)[0]

    warns = []
    new_files = module_graph(root, entries)
    for (caller, callee), pairs in component_graph(root, entries, files=new_files).items():
        added = sorted(pair for pair in set(pairs) - set(old_edges.get((caller, callee), []))
                       if not imported_before(*pair))
        if callee in retired and callee in known and added:
            evidence = ', '.join(f'{a} -> {b}' for a, b in added[:3])
            warns.append(f'new caller of {callee} ({retired[callee]}): {caller}: {evidence}')
    for (caller, callee), (loads, stated) in run_graph(root, entries, files=new_files).items():
        old_loads, old_stated = old_runs.get((caller, callee), ([], False))
        before_pairs = {row[:2] for row in old_loads}
        added = sorted(row[:2] for row in loads if row[:2] not in before_pairs and not loaded_before(*row[:2]))
        evidence = ', '.join([f'{a} => {b}' for a, b in added[:3]]
                             + ['stated in the entry (`also_runs`)'] * (stated and not old_stated))
        if callee in retired and callee in known and evidence:
            warns.append(f'new caller of {callee} ({retired[callee]}): {caller} runs it: {evidence}')

    before = {e['id']: e for e in old_entries}
    now = {e['id']: e for e in entries}
    # The files a regrouping can move: every file git tracks, named or reached through a folder, in the package
    # or outside it, and the ones git does not track that are counted modules or that a modules line names.
    tracked = set(filter(None, git_paths(root, 'ls-files', '-z')))
    # A file git does not track is a candidate when it is here: a counted module, or a file any modules line
    # names, now or at the base. Every entry's names are taken, as a file one entry names can move to a folder
    # another entry names.
    named = set().union(*(module_paths(e.get('modules', ''))[0] for e in (*entries, *old_entries)))
    untracked = {p for p in (package | named) - tracked if os.path.lexists(root / p) and not (root / p).is_dir()}

    def code_paths(name):
        """The files that say a component's code is not what it was at the base: one that differs and that the
        entry holds now or held there (a module edited, deleted or renamed), and one that does not differ but
        that its modules line took in or gave up (a module regrouped into another entry)."""
        new, old = now.get(name, {'id': name}), before.get(name, {'id': name})
        paths = {p for p in status if covers(new, p) or covers(old, p)}
        if new.get('modules', '') != old.get('modules', ''):
            # What git tracks counts whatever it is here (a link whose target is gone is still its file).
            paths |= {p for p in tracked | untracked if p not in status and covers(new, p) != covers(old, p)}
        return sorted(paths)

    def source(path, at_base):
        """A file's bytes at the base or now; None where it is not there."""
        if at_base and path in overrides:  # a .py file that differs: what it held at the base, in its own encoding
            return blobs.get(path)
        return (root / path).read_bytes() if (root / path).is_file() else None

    def names_lead(old, entry, paths):
        """What to look for in the reread: the public names the entry's files gained that does and verbs do
        not speak of, and the ones they lost that does and verbs still speak of. A name is spoken of when
        each of its words is there."""
        python = [p for p in paths if p.endswith('.py')]
        had = set().union(*(public_names(source(p, True), p) for p in python if covers(old, p)))
        has = set().union(*(public_names(source(p, False), p) for p in python if covers(entry, p)))
        said = name_words(entry.get('does', '') + ' ' + entry.get('verbs', ''))
        new = sorted(n for n in has - had if not name_words(n) <= said)
        lost = sorted(n for n in had - has if name_words(n) and name_words(n) <= said)
        return ''.join(f'; {label}: {some(found, 8)}' for label, found in (
            ('new public names not in does or verbs', new),
            ('removed public names still in does or verbs', lost)) if found)

    # A component the change removed is kept: a subsystem that had it is told its member changed.
    touched = {name: code_paths(name) for name, entry in {**before, **now}.items() if not subsystem(entry)}
    rereads, advisory = [], []  # a component's lines, which --strict refuses, and a subsystem's, which it does not
    for entry in entries:
        name, old = entry['id'], before.get(entry['id'])
        if old is None or answered(old, entry):
            continue  # written in this change, or read in it
        # An edit to any other field (notes, tests, modules) does not say the description was read, and neither
        # does a dating field deleted or left empty.
        others = sorted(key for key in (old.keys() | entry.keys()) - DATING - GENERATED - NOT_FIELDS
                        if old.get(key) != entry.get(key))
        others += ['other lines'] if old[REST] != entry[REST] else []
        gone = sorted(key for key in DATING if old.get(key, '').strip() and not entry.get(key, '').strip())
        state = ', '.join(filter(None, (f'only {", ".join(others)} edited' if others else '',
                                        f'{", ".join(gone)} removed' if gone else ''))) or 'entry not edited'
        if subsystem(entry):
            listed = dict.fromkeys(values(entry, 'components') + values(old, 'components'))
            members = [m for m in listed if touched.get(m)]
            if members:
                advisory.append(f'{name} ({state}): its members changed: {", ".join(members)}')
        elif touched[name]:
            paths = touched[name]
            more = f', +{len(paths) - 5} more' if len(paths) > 5 else ''
            rereads.append(f'{name} ({state}): {", ".join(paths[:5])}{more}{names_lead(old, entry, paths)}')

    notes = [said] if said else []
    if strict and rereads:
        notes.append("--strict fails while a component's reread: line is unanswered: edit the entry's does or "
                     'verbs, or add or update its reread: line')
    for prefix, rows in (('fail', fails), ('warn', warns), ('reread', rereads + advisory), ('note', notes)):
        for row in rows:
            print(shown(f'{prefix}: {row}'))
    for lead in capability_leads(root, anchor, package.intersection(status), old_entries, blobs):
        print(shown(f'capability: {lead}'))
    of_them = f', {len(advisory)} of them subsystem(s)' if advisory else ''
    print(shown(f'changed against {base} ({anchor[:7]}): {len(status)} file(s) differ; '
                f'{len(fails)} to fix, {len(warns)} warning(s), {len(rereads) + len(advisory)} to reread{of_them}'))
    return int(bool(fails or (strict and (warns or rereads))))


# What `facts` writes: each value type, and each fact type as (reading, ((role, value type), ...)).
VALUE_TYPES = {'component': 'String', 'status': 'String', 'area': 'String', 'path': 'String',
               'subsystem': 'String', 'rank': 'Integer'}
FACT_TYPES = {
    'component_is_listed': ('{Component} is listed', (('component', 'component'),)),
    'component_has_status': ('{Component} has {Status}', (('component', 'component'), ('status', 'status'))),
    'component_in_area': ('{Component} is in {Area}', (('component', 'component'), ('area', 'area'))),
    'component_uses': ('{Component} uses {Component}', (('caller', 'component'), ('callee', 'component'))),
    'component_uses_in_cycle': ('{Component} uses {Component} inside a loop of imports',
                                (('caller', 'component'), ('callee', 'component'))),
    'component_runs': ('{Component} runs {Component}', (('caller', 'component'), ('callee', 'component'))),
    'component_has_test': ('{Component} is tested in {Path}', (('component', 'component'), ('path', 'path'))),
    'subsystem_has_member': ('{Subsystem} includes {Component}', (('subsystem', 'subsystem'), ('component', 'component'))),
    'area_has_rank': ('{Area} has {Rank}', (('area', 'area'), ('rank', 'rank'))),
    'area_must_not_use': ('{Area} must not use {Area}', (('source', 'area'), ('target', 'area'))),
}


# More fact types, written only with `facts --modules`: file paths make a renamed file a new fact.
MODULE_FACTS = {
    'component_has_module': ('{Component} holds {Path}', (('component', 'component'), ('path', 'path'))),
    'module_imports': ('{Path} imports {Path}', (('importer', 'path'), ('imported', 'path'))),
    'module_is_private': ('{Path} is private', (('path', 'path'),)),
    'module_runs': ('{Path} runs {Path}', (('runner', 'path'), ('run', 'path'))),
    'module_stores_attribute': ('{Path} stores {Attribute}', (('path', 'path'), ('attribute', 'attribute'))),
}


def attribute_stores(root, modules, base_blobs):
    """Direct attribute stores in these modules, from the same bytes as the facts view."""
    for path in modules:
        raw = base_blobs[path] if path in base_blobs else (root / path).read_bytes()
        try:
            tree = parse_source(raw, path)
        except (SyntaxError, UnicodeError, LookupError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store):
                yield path, node.attr


def facts(root: Path, base: str = '', modules: bool = False, notes: list | None = None) -> dict:
    """The catalog, the import graph and the run-time loads as rows of facts, for a rule checker.

    `component_uses` and the cycle facts are imports alone. One script loading or starting another by
    path is `component_runs`, declared in every document and empty where there is none.

    With `base`, the catalog and the code are those of the merge base with it; the ranks
    and forbidden pairs are always today's, so one set of rules judges both revisions.
    Module paths stay out of the facts (a renamed file is not a new fact); the imports
    behind each edge are under `evidence`, for printing.

    With `modules`, the files come in as well, for rules that name one: which file each
    component holds, which file imports which (both held by a component), and which files
    are private by their name. A renamed file is then a new fact.

    When `notes` is a list, the line `resolve_base` gives for `base` is added to it: the
    caller prints it apart from the facts.
    """
    entries = read_components(root)
    ranks, forbidden = layers_config(root, {e['id'].split('.')[0] for e in entries if not subsystem(e)})
    overrides, base_blobs = None, {}
    if base:
        _, revision, _, entries, overrides, said, base_blobs = base_snapshot(root, base)
        if said and notes is not None:
            notes.append(said)
    else:
        try:
            revision = git(root, 'rev-parse', 'HEAD', check=False).strip()
        except ValueError:  # no git here
            revision = ''
    files = owners, imports, loads, _ = module_graph(root, entries, overrides)
    edges = component_graph(root, entries, overrides, files=files)
    runs = run_graph(root, entries, overrides, files=files)
    components = [e for e in entries if not subsystem(e)]
    direct = [edge for edge, pairs in direct_edges(edges).items() if pairs]  # a loop is judged without __init__ imports
    groups = cycle_groups(direct)
    group_of = {name: number for number, group in enumerate(groups) for name in group}
    found = {
        'component_is_listed': [(e['id'],) for e in components],
        'component_has_status': [(e['id'], e['status'].split()[0]) for e in components if e.get('status')],
        'component_in_area': [(e['id'], e['id'].split('.')[0]) for e in components],
        'component_uses': list(edges),
        'component_uses_in_cycle': [(a, b) for a, b in direct if a in group_of and group_of[a] == group_of.get(b)],
        'component_runs': list(runs),
        'component_has_test': [(e['id'], path) for e in components for path in values(e, 'tests')],
        'subsystem_has_member': [(e['id'], member) for e in entries if subsystem(e)
                                 for member in values(e, 'components')],
        'area_has_rank': list(ranks.items()),
        'area_must_not_use': forbidden,
    }
    types = dict(FACT_TYPES)
    value_types = dict(VALUE_TYPES)
    if modules:
        types.update(MODULE_FACTS)
        value_types["attribute"] = "String"
        found['component_has_module'] = [(name, path) for path in imports for name in owners[path]]
        found['module_imports'] = [(path, target) for path, targets in imports.items()
                                   for target in targets if target in imports and target != path]
        found['module_is_private'] = [(path,) for path in imports if private(path)]
        directories = (PACKAGE_DIR, *EXTRA_DIRS) if SETTINGS['count_extra_dirs'] else (PACKAGE_DIR,)
        counted = {path for path in owners if any(Path(path).is_relative_to(directory)
                   and counted_source(Path(path).relative_to(directory)) for directory in directories)}
        found['module_stores_attribute'] = attribute_stores(root, counted | imports.keys(), base_blobs)
        found['module_runs'] = [(path, target) for path, targets in loads.items() for target in targets
                                if target in imports]
    evidence = {'component_uses': [
        {'caller': a, 'callee': b,
         # Every import behind an edge, those a package __init__ makes last.
         'imports': [list(pair) for pair in sorted(pairs, key=lambda pair: pair[0].endswith('/__init__.py'))]}
        for (a, b), pairs in edges.items()]}
    if runs:  # only where there is a load: a project with none sees the declared type and nothing more
        evidence['component_runs'] = [{'caller': a, 'callee': b, 'loads': [list(row) for row in rows], 'stated': stated}
                                      for (a, b), (rows, stated) in runs.items()]
    evidence['cycle_groups'] = groups
    return {
        'format': 'devtools-facts/1',
        'revision': revision,
        'types': {'values': value_types,
                  'facts': {name: {'reading': reading, 'roles': [list(role) for role in roles]}
                            for name, (reading, roles) in types.items()}},
        'facts': {name: [dict(zip((role for role, _ in types[name][1]), row)) for row in sorted(set(rows))]
                  for name, rows in found.items()},
        'evidence': evidence,
    }


def entry_commits(root: Path) -> dict[str, tuple[str, int, str]]:
    """Component id -> (commit, time, field) of the newest of its lines that date it: does, verbs, flow, and
    reread, which says the entry was read against its code and found true without being edited."""
    def descends(commit, other):
        # Commit times have a resolution of one second: on a tie the commit that has the other in its history is newer.
        return git(root, 'rev-list', '--count', f'{commit}..{other}', check=False).strip() == '0'

    blame = git(root, 'blame', '--line-porcelain', '--', BASE + 'COMPONENTS.md', check=False)
    newest, commit, stamp, current = {}, '', 0, None
    for line in blame.splitlines():
        head = re.fullmatch(r'([0-9a-f]{40}(?:[0-9a-f]{24})?) \d+ \d+(?: \d+)?', line)  # SHA-1, or SHA-256
        if head:
            commit = head[1]
        elif line.startswith('committer-time '):
            stamp = int(line.split()[1])
        elif line.startswith('\t'):
            text = line[1:]
            if text.startswith('### '):
                current = text[4:].strip()
            elif re.match(ENTRY_END, text):  # the entry ended: what follows is the catalog's, as ENTRY reads it
                current = None
            field = re.match(r'- ([a-z_]+):(.*)', text)
            # A field left empty dates nothing, and the words are found as `answered` finds them.
            if not current or not (field and field[1] in DATING and field[2].strip()):
                continue
            earlier = newest.get(current, ('', -1, ''))
            if set(commit) == {'0'}:  # not committed yet: the entry counts as edited now
                newest[current] = ('', float('inf'), field[1])
            elif stamp > earlier[1] or (stamp == earlier[1] and commit != earlier[0] and descends(commit, earlier[0])):
                newest[current] = (commit, stamp, field[1])
    return newest


def is_retired(entry: dict) -> bool:
    return entry.get('status') == 'deprecated' or entry.get('status', '').startswith('duplicate-of ')


def outside_importers(root: Path, package: list[str]) -> dict[str, list[str]]:
    """Package module -> the files in tests/ and the extra source directories that import it."""
    available, found = set(package), {}
    for folder in dict.fromkeys(('tests', *EXTRA_DIRS)):
        base = root / folder
        for path in sorted(base.rglob('*.py')) if base.is_dir() else []:
            relative = path.relative_to(root).as_posix()
            if relative in available:
                continue
            try:
                targets = resolve_imports(file_facts(root, relative)[3], relative, available)
            except (SyntaxError, UnicodeDecodeError):
                continue
            for target in targets:
                found.setdefault(target, []).append(relative)
    return found


def some(items, cap: int) -> str:
    items = list(items)
    return ', '.join(items[:cap]) + (f', +{len(items) - cap} more' if len(items) > cap else '')


def review(root: Path, areas: tuple = (), everything: bool = False) -> list[str]:
    """Leads for a review of the index. Each one is a place to look, not a finding.

    Every group is a list of (component ids, text); `areas` keeps the leads that name a
    component whose id starts with one of them.
    """
    entries = read_components(root)
    components = [e for e in entries if not subsystem(e)]
    graph = holders, _, _, unread = module_graph(root, entries)
    edges, runs = component_graph(root, entries, files=graph), run_graph(root, entries, files=graph)
    links = relations(entries, edges, runs)
    package = [p.relative_to(root).as_posix() for p in sources(root, PACKAGE_DIR)]
    # The import graph stays within the package; the groups read from the modules themselves (names,
    # docstrings, size, entry points) cover every counted module, so count_extra_dirs reaches them too.
    counted = counted_modules(root)
    owners = {p: sorted(e['id'] for e in components if covers(e, p)) for p in counted}
    groups = []

    stale, dated, asked = [], entry_commits(root), []
    for name, (commit, stamp, field) in dated.items():
        entry = next((e for e in components if e['id'] == name), None)
        paths = [p for p in values(entry, 'modules') if (root / p).exists()] if entry else []
        if commit and paths:
            asked.append((name, commit, stamp, paths, field))
    with ThreadPoolExecutor(8) as pool:  # one git call per entry; no call needs another's answer
        counts = list(pool.map(lambda row: int(git(root, 'rev-list', '--count', f'{row[1]}..HEAD', '--', *row[3],
                                                   check=False) or 0), asked))
    for (name, commit, stamp, _, field), count in zip(asked, counts):
        if count:
            day = time.strftime('%Y-%m-%d', time.gmtime(stamp))
            when = 'when it was last marked as reread' if field == 'reread' else 'when its does and verbs were last edited'
            stale.append((-count, [name], f'{name}: {count} commit(s) to its modules since {commit[:7]} ({day}), '
                                          f'{when}'))
    title = 'Descriptions older than their code'
    if not dated:
        title += ' (not computed: the catalog has no git history here)'
    groups.append((title, [row[1:] for row in sorted(stale)]))

    def callers(name):
        """Who imports a component and who runs it, each with the files that do."""
        using = ', '.join(f'{caller} ({some(dict.fromkeys(a for a, _ in edges[caller, name]), 2)})'
                          for caller in sorted(links[name]['used_by']))
        running = ', '.join(
            f'{caller} ({some(dict.fromkeys(row[0] for row in runs[caller, name][0]), 2) or "stated in its entry"})'
            for caller in sorted(links[name]['run_by']))
        return '; '.join(filter(None, (using and f'used by {using}', running and f'run by {running}')))

    def called(name):
        return links[name]['used_by'] or links[name]['run_by']

    groups.append(('Retired components that are still called', [
        ([e['id'], *sorted(links[e['id']]['used_by'] | links[e['id']]['run_by'])],
         f'{e["id"]} ({e["status"]}): {callers(e["id"])}')
        for e in components if is_retired(e) and called(e['id'])]))

    direct = direct_edges(edges)

    def places(a, b):
        pairs = direct[a, b]
        return f'{a} imports {b} in {len(pairs)} place(s): ' + some((f'{x} -> {y}' for x, y in pairs), 3)

    groups.append(('Components that import each other', [
        ([a, b], f'{a} <-> {b}: {places(a, b)}; {places(b, a)}')
        for a, b in sorted(direct) if a < b and direct[a, b] and direct.get((b, a))]))
    groups.append(('Loops of imports through three or more components', [
        (group, f'{len(group)} components: {some(group, 8)}')
        for group in cycle_groups(edge for edge, pairs in direct.items() if pairs) if len(group) > 2]))

    names, undocumented, public, mains, entry_points = {}, [], {}, set(), set()
    for path in counted:
        _, described, rows, _, _, _, _ = file_facts(root, path)
        public[path] = rows = top_level(rows)
        if rows and not described:
            undocumented.append(path)
        if path.endswith('/__main__.py') or any(row['id'] == 'main' for row in rows):
            mains.update(owners[path])
            entry_points.add(path)
        for row in rows:
            if row['id'] != 'main':
                names.setdefault(row['id'], []).append((path, row['label']))

    groups.append(('Retired components nothing calls (ready to remove?)', [
        ([e['id']], f'{e["id"]} ({e["status"]})') for e in components
        if is_retired(e) and e.get('modules') and not called(e['id'])]))

    groups.append(('Components nothing in the package imports or runs (an entry point, or unused?)', [
        ([e['id']], e['id'] + (' (defines main)' if e['id'] in mains else '')) for e in components
        if e.get('status') in {'canonical', 'experimental'} and e.get('modules') and not called(e['id'])]))

    imports = package_imports(root)
    imported = set().union(*imports.values()) if imports else set()
    unused = {e['id'] for e in components if not links[e['id']]['used_by']}
    groups.append(('Modules nothing in the package imports, inside a component that is used', [
        (owners[p], f'{p} ({", ".join(owners[p])})') for p in package
        if p not in imported and p not in entry_points and not p.endswith('/__init__.py')
        and owners[p] and not set(owners[p]) & unused]))

    # Two or three definitions of one name suggest a copy; more suggest a shared convention.
    # Not news: a pair the catalog already records (retired, `duplicates:`, `distinct_from:`),
    # and a definition whose module imports the other one (a wrapper).
    retired = {e['id'] for e in components if is_retired(e)}
    settled = set()
    for entry in components:
        for path in counted:
            if any(path == d or (d.endswith('/') and path.startswith(d)) for d in values(entry, 'duplicates')):
                settled.update((entry['id'], other) for other in owners[path])
        settled.update((entry['id'], other) for other in values(entry, 'distinct_from'))
    settled |= {(b, a) for a, b in settled}
    same, conventions = [], 0
    for name, found in names.items():
        found = [(p, label) for p, label in found if not set(owners[p]) & retired]
        ids = sorted({i for p, _ in found for i in owners[p]})
        if ids and all((a, b) in settled for a in ids for b in ids if a != b) and all(owners[p] for p, _ in found):
            continue
        if len({tuple(owners[p]) for p, _ in found}) < 2:
            continue
        if len(found) > 3:
            conventions += 1
            continue
        paths = [p for p, _ in found]
        if any(q in imports.get(p, ()) for p in paths for q in paths if p != q):
            continue
        alike = len({label for _, label in found}) == 1 and '(' in found[0][1]
        where = ', '.join(f'{p} ({", ".join(owners[p]) or "no component"})' for p in paths)
        same.append((not alike, name, ids, f'{name}{" (same signature)" if alike else ""}: {where}'))
    title = 'The same public name in two or three components (a duplicate?)'
    if conventions:
        title += f'; {conventions} name(s) defined in four or more modules are left out'
    groups.append((title, [row[2:] for row in sorted(same)]))

    groups.append(('Modules listed under more than one component', [
        (ids, f'{p}: {", ".join(ids)}') for p, ids in owners.items() if len(ids) > 1]))

    large = []
    for entry in components:
        covered = [p for p in counted if covers(entry, p)]
        if len(covered) > LARGE:
            count = sum(len(public[p]) for p in covered)
            large.append((-len(covered), [entry['id']],
                          f'{entry["id"]}: {len(covered)} modules, {count} public classes and functions'))
    groups.append((f'Components that cover more than {LARGE} modules (more than one capability?)',
                   [row[1:] for row in sorted(large)]))

    groups.append(('Components with no tests listed', [
        ([e['id']], e['id']) for e in components if e.get('modules') and not values(e, 'tests')]))

    unlisted = {}
    by_test = {}
    for target, files in outside_importers(root, package).items():
        for name in files:
            by_test.setdefault(name, set()).update(owners[target])
    for relative, ids in sorted(by_test.items()):
        name = Path(relative).name
        if len(ids) != 1 or not relative.startswith('tests/') or not (name.startswith('test_') or name.endswith('_test.py')):
            continue  # a test of several components belongs to none of them in particular
        entry = next(e for e in components if e['id'] in ids)
        if not any(relative == t or (t.endswith('/') and relative.startswith(t)) for t in values(entry, 'tests')):
            unlisted.setdefault(entry['id'], []).append(relative)
    groups.append(('Test files that import one component only and are not in its tests', [
        ([name], f'{name}: {some(paths, 4)}') for name, paths in sorted(unlisted.items())]))
    wrong = []
    for entry in entries:
        steps = [m.strip() for m in entry.get('flow', '').split('->') if m.strip()] if subsystem(entry) else []
        for position, step in enumerate(steps[1:], 1):
            if step not in steps[:position] and not any(
                    (earlier, step) in edges or (earlier, step) in runs for earlier in steps[:position]):
                wrong.append(([entry['id'], step],
                              f'{entry["id"]}: no earlier step of the flow imports {step}'))
    groups.append(('Flow steps that no earlier step imports or runs (wrong order, or reached another way?)', wrong))
    groups.append(('Entries marked as checked in part', [
        ([e['id']], e['id']) for e in entries if e.get('checked', '').startswith('partial')]))
    if components and len(components) == len(entries) and not areas:
        groups.append(('No subsystem entries', [([], 'the main paths through the system are not described')]))
    groups.append(('Modules with no docstring (the search cannot describe them)',
                   [(owners[p], p) for p in undocumented]))
    groups.append(('Run-time loads an entry states and the code does not show', [
        ([caller, callee], f'{caller}: also_runs {callee}')
        for (caller, callee), (loads, stated) in runs.items() if stated and not loads]))
    groups.append(('Run-time loads the script cannot read (a setting, a computed path)', [
        (sorted(holders[path]), f'{path}:{line} ({", ".join(sorted(holders[path]))}): {how}')
        for path, rows in sorted(unread.items()) for line, how in rows]))
    groups.append(('Modules with no component', [([], p) for p in counted_modules(root)
                                                 if not any(covers(e, p) for e in components)]))

    def wanted(ids):
        return not areas or any(i.startswith(area) for i in ids for area in areas)

    cap = None if everything or areas else 40
    lines, total, filled = [], 0, 0
    for title, rows in groups:
        rows = [text for ids, text in rows if wanted(ids)]
        total, filled = total + len(rows), filled + bool(rows)
        lines.extend([f'## {title} ({len(rows)})', *rows[:cap]])
        if cap and len(rows) > cap:
            lines.append(f'… +{len(rows) - cap} more (review --all prints every lead; review <area> prints one area)')
        lines.append('')
    scope = f' for {", ".join(areas)}' if areas else ''
    lines.append(f'review{scope}: {total} lead(s) in {filled} group(s), from {len(components)} component(s) and '
                 f'{len(counted)} module(s); each is a place to look in the code, not a finding')
    return lines


def show(root: Path, name: str) -> list[str]:
    """One component as a reviewer needs it: the entry, then each module with its names and its imports."""
    entries = read_components(root)
    entry = next((e for e in entries if e['id'] == name), None)
    if entry is None:
        close = [e['id'] for e in entries if e['id'].startswith(name)]
        raise ValueError(f'no component {name}' + (f'; did you mean: {", ".join(close[:8])}' if close else ''))
    lines = [f'### {name}'] + [f'- {key}: {value}' for key, value in entry.items() if key not in NOT_FIELDS]
    if subsystem(entry):
        return lines
    components = [e for e in entries if not subsystem(e)]
    package = [p.relative_to(root).as_posix() for p in sources(root, PACKAGE_DIR)]
    owners = {p: [e['id'] for e in components if covers(e, p)] for p in package}
    imports = package_imports(root)
    importers = {}
    for path, targets in imports.items():
        for target in targets:
            importers.setdefault(target, []).append(path)
    outside = outside_importers(root, package)
    loads = module_graph(root, entries)[2]
    runners = {}
    for path, targets in loads.items():
        for target in targets:
            runners.setdefault(target, []).append(path)

    def owned(paths):
        """Each path with the components that hold it; a run-time load can reach a file outside the package."""
        for path in paths:
            if path not in owners:
                owners[path] = [e['id'] for e in components if covers(e, path)]
        return ', '.join(f'{p} ({", ".join(owners[p]) or "no component"})' for p in sorted(paths))

    for path in [p for p in counted_modules(root) if covers(entry, p)]:
        text = (root / path).read_text(encoding='utf-8', errors='replace')
        tree = parse(root / path)
        private = [n.name for n in tree.body
                   if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith('_')]
        constants = [t.id for n in tree.body if isinstance(n, (ast.Assign, ast.AnnAssign))
                     for t in (n.targets if isinstance(n, ast.Assign) else [n.target])
                     if isinstance(t, ast.Name) and t.id.isupper()]
        elsewhere = outside.get(path, [])
        lines.extend(['', f'## {path} ({len(text.splitlines())} lines): {summary(tree)}'])
        lines.extend(f'  {row["line"]}: {row["label"]}: {row["summary"]}' for row in symbols(tree, methods=False))
        if private or constants:
            lines.append(f'  also defines: {some(private + constants, 16)}')
        lines.append(f'  imports: {owned(imports.get(path, ())) or "(nothing in the package)"}')
        lines.append(f'  imported by: {owned(importers.get(path, ())) or "(nothing in the package)"}')
        if path in loads:  # run-time loads: only where there is one
            lines.append(f'  runs: {owned(loads[path])}')
        if path in runners:
            lines.append(f'  run by: {owned(runners[path])}')
        lines.append(f'  imported from tests and scripts: {len(elsewhere)} file(s)'
                     + (f': {some(elsewhere, 6)}' if elsewhere else ''))
    return lines


def reach_relative(value):
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"expected a project-relative path: {value}")
    return path


def pinned_reach_view(root, dest, commit, payload):
    """Write the immutable inputs read by the source-only worker."""
    names = list(tree_files(root, commit))
    default = "src" if any(Path(name).parent.is_relative_to("src") for name in names) else "."
    dirs = list(map(reach_relative, payload["source_dir"] or [default]))
    context = reach_relative(payload["context"]) if payload["context"] else None
    selection = [name for name in names if name == "pyproject.toml" or Path(name) == context
                 or (name.endswith(".py") and any(Path(name).is_relative_to(directory) for directory in dirs))]
    for name, raw in files_at(root, commit, selection).items():
        path = dest / reach_relative(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    for directory in dirs:
        if directory != Path(".") and not (dest / directory).is_dir():
            if not any(Path(name).is_relative_to(directory) for name in names):
                raise ValueError(f"missing source directory at {commit}: {directory}")
            (dest / directory).mkdir(parents=True)
    return payload | {"root": str(dest), "report_root": str(root), "revision": commit,
                      "source_dir": list(map(str, dirs))}


def run_reach_query(args):
    root = (args.root or Path.cwd()).resolve()
    worker = Path(__file__).with_name("python_reach.py")
    payload = vars(args) | {"root": str(root)}
    ref, scenario_path, argv_json = (payload.pop(key) for key in ("revision", "scenario", "argv_json"))
    failure_code = "invalid_input"
    try:
        if (scenario_path is not None or argv_json is not None) and args.mode == "safety":
            raise ValueError("console invocation arguments are unavailable for safety queries")
        if scenario_path is not None:
            if args.console or args.entry or args.script or argv_json is not None:
                raise ValueError("the scenario selects the console and argument vector")
            payload["scenario"] = json.loads(scenario_path.read_bytes())
        if argv_json is not None:
            if len(args.console) != 1 or args.entry or args.script:
                raise ValueError("explicit argv requires exactly one console")
            payload["argv"] = json.loads(argv_json)
        failure_code = "infrastructure"
        if ref is not None:
            revision = subprocess.run(
                ["git", "-C", str(root), "rev-parse", "--verify", "--end-of-options", ref + "^{commit}"],
                capture_output=True, text=True,
            )
            if revision.returncode:
                failure_code = "invalid_input"
                raise ValueError(f"cannot resolve revision {ref!r}: {revision.stderr.strip()}")
            ref = revision.stdout.strip()
        with tempfile.TemporaryDirectory() if ref is not None else nullcontext() as view:
            if view is not None:
                payload = pinned_reach_view(root, Path(view).resolve(), ref, payload)
            result = subprocess.run([args.gnd_python, "-I", str(worker)], input=json.dumps(payload, default=str),
                                    text=True, capture_output=True)
        if result.returncode in (0, 2) and json.loads(result.stdout).get("status"):
            print(result.stdout.rstrip())
            return result.returncode
        reason = result.stderr.strip() or "invalid GND worker response"
    except (OSError, ValueError) as error:
        reason = str(error)
    print(json.dumps({"version": 1, "status": "incomplete", "scope": str(root), "reason": reason,
                      "failure_version": 1, "failure_scope": "query", "code": failure_code}))
    return 2


class IndexHold(ValueError):
    def __init__(self, cause, detail=''):
        super().__init__(detail)
        self.cause = cause


def wire(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                       allow_nan=False) + '\n').encode('utf-8')


def index_json(raw):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError('duplicate JSON key')
        return result
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique)


def index_result(workflow, target, catalog_name, cause, detail=''):
    if cause in ('missing_catalog', 'starter_with_source'):
        action, code = 'Build', 3
    elif cause in ('entry_gap', 'unassigned', 'stale_output', 'missing_proof', 'stale_proof'):
        action, code = 'Update', 3
    elif cause == 'verified':
        action, code = 'Ready', 0
    else:
        action, code = 'Blocked', 1 if cause == 'route_conflict' else 2
    if code == 3:
        recovery = f'Run components {action} and verify, then retry {target}'
    elif cause == 'invalid_request':
        recovery = 'Supply a valid workflow and target'
    elif cause == 'route_conflict':
        recovery = f'Resolve the workflow conflict before {target}'
    elif code:
        recovery = f'Resolve {cause} at {detail or catalog_name or "the selected delivery"}, then retry {target}'
    else:
        recovery = ''
    return dict(version=1, workflow=workflow, target=target, catalog=catalog_name, action=action,
                cause=cause, recovery=recovery), code


def safe_index_path(root, name, *, kind=None):
    if not isinstance(name, str) or '\0' in name:
        raise IndexHold('unsafe_path', ascii(name))
    path = Path(name)
    if (not path.parts or path.is_absolute() or path.as_posix() != name or '..' in path.parts
            or '.git' in path.parts):
        raise IndexHold('unsafe_path', ascii(name))
    candidate = root / path
    try:
        name.encode('utf-8')
        redirected = candidate.resolve() != candidate
    except (OSError, RuntimeError, UnicodeError) as exc:
        raise IndexHold('unsafe_path', ascii(name)) from exc
    if redirected:
        raise IndexHold('unsafe_path', name)
    if candidate.exists():
        if not ((kind != 'directory' and candidate.is_file()) or (kind != 'file' and candidate.is_dir())):
            raise IndexHold('unsafe_path', name)
    return candidate


def workflow_route(root, requested):
    """Use the selected delivery's resolver without using a plugin name as a workflow default."""
    origin = 'skills/workflow-routing/scripts/setup.py'
    receipt = safe_index_path(root, '.devtools-receipt.json')
    files = index_json(receipt.read_bytes())['files'] if receipt.is_file() else {}
    script = Path(__file__).resolve()
    if PLUGIN:
        resolver = safe_index_path(PLUGIN, origin)
    elif files:
        names = [name for name, row in files.items() if row.get('origin') == origin]
        if len(names) > 1:
            raise IndexHold('missing_reader', origin)
        resolver = safe_index_path(root, names[0]) if names else None
        if resolver:
            if not script.is_relative_to(root):
                raise IndexHold('missing_reader', origin)
            reader_origin = 'skills/components/scripts/components_index.py'
            readers = [name for name, row in files.items() if row.get('origin') == reader_origin]
            if (readers != [script.relative_to(root).as_posix()]
                    or files[readers[0]].get('sha256') != hashlib.sha256(script.read_bytes()).hexdigest()):
                raise IndexHold('missing_reader', reader_origin)
            for name in (names[0], resolver.with_name('hook_setup.py').relative_to(root).as_posix()):
                path = safe_index_path(root, name)
                row = files.get(name, {})
                if (row.get('origin') != str(Path(origin).with_name(path.name)) or not path.is_file()
                        or hashlib.sha256(path.read_bytes()).hexdigest() != row.get('sha256')):
                    raise IndexHold('missing_reader', name)
    else:
        resolver = None
    if resolver is None or not resolver.is_file():
        # A components-only installation may have its own sync receipt and TOML.
        origins = {row.get('origin') for row in files.values()}
        config = safe_index_path(root, '.devtools.toml')
        if config.is_file():
            origins.update(row['source'] for row in tomllib.loads(config.read_text('utf-8')).get('sync', []))
        workflow_origins = {origin, 'skills/phase/process-phase/scripts/phase_tool.py'} | {
            unit + suffix for unit in ('skills/workflow-routing', 'skills/milestone/start-milestone',
                                       'skills/phase/process-phase', 'skills/milestone/process-phase')
            for suffix in ('', '/SKILL.md')}
        workflow_delivery = PLUGIN and (PLUGIN / 'skills/process-phase/SKILL.md').is_file()
        if (requested or workflow_delivery or origins & workflow_origins
                or any(safe_index_path(root, name).exists() for name in
                       ('.devtools/workflow-routing.json', '.devtools/workflow-routing/hooks.json',
                        '.devtools/phase_tool.settings.json', '.planning/STATE.md',
                        '.planning/phases', '.planning/milestones'))
                or (safe_index_path(root, '.planning/ROADMAP.md').is_file() and
                    re.search(r'^## Phase \d+(?:\.\d+)*: .+', (root / '.planning/ROADMAP.md').read_text('utf-8'), re.M))):
            raise IndexHold('missing_reader', origin)
        return None, None
    companion = resolver.with_name('hook_setup.py')
    if not companion.is_file() or companion != companion.resolve():
        raise IndexHold('missing_reader', str(companion))
    api = runpy.run_path(str(resolver))
    try:
        config, _ = api['saved_route'](root)
        bound = api['project_workflow'](root, config)
        if bound and requested and requested != bound:
            raise IndexHold('route_conflict')
        if PLUGIN and (requested or bound):
            api['resolve_workflow'](root, plugin=PLUGIN, requested=requested or bound)
        elif requested or bound:
            settings = safe_index_path(root, script.with_suffix('.settings.json').relative_to(root).as_posix())
            row = files.get(settings.relative_to(root).as_posix())
            if row is not None or settings.exists():
                if (not row or row.get('origin') != 'settings' or not settings.is_file()
                        or hashlib.sha256(settings.read_bytes()).hexdigest() != row.get('sha256')):
                    raise IndexHold('missing_reader', str(settings.relative_to(root)))
    except api['Conflict'] as error:
        raise IndexHold('route_conflict', str(error)) from error
    return requested or bound, api


def sync_sources(root):
    """Match individual receipt entries to the project's selected sync source and destination."""
    receipt = safe_index_path(root, '.devtools-receipt.json')
    config = safe_index_path(root, '.devtools.toml')
    if not receipt.is_file() or not config.is_file():
        return {}, []
    records = index_json(receipt.read_bytes())['files']
    units = tomllib.loads(config.read_text('utf-8')).get('sync', [])
    return records, units


# A standalone sync has no release tree to consult. Recognize exact source files
# independently of the project's choice of destination or directory-sized unit.
SYNC_SCRIPTS = {
    f'skills/{skill}/scripts/{script}.py'
    for skill, names in {
        'coders': 'coders_tool codex_hooks trial_comparison usage_accounting usage_capture usage_controller',
        'commit-checks': ('audit check feature_choices governed install python_contracts reach_adopt '
                          'reach_changes reach_evidence reach_gate reach_probe reach_upgrade regex_review'),
        'components': 'components_index ontology_admission ontology_snapshot python_reach rules_check',
        'dependency-exposure': 'partition_forecast',
        'dev-handoff': 'handoff',
        'disk-cleanup': 'disk_cleanup',
        'milestone/process-phase': 'local_review milestone_grants milestone_intake milestone_permissions review_tool',
        'phase/process-phase': ('coder_pool codex_gate milestone_execution milestone_state milestone_tests '
                               'objective_witness phase_tool phase_verification review_tool'),
        'workflow-routing': 'hook_setup prompt setup',
    }.items() for script in names.split()
} | {'skills/phase/pytest/phase_selection.py'}


def delivered_source(root, name, records, units):
    row = records.get(name)
    if not isinstance(row, dict) or row.get('origin') not in SYNC_SCRIPTS:
        return False
    origin = row['origin']
    path = Path(name)
    for unit in units:
        dest = Path(unit['dest'])
        if not path.is_relative_to(dest):
            continue
        relative = path.relative_to(dest)
        if relative.as_posix() in unit.get('exclude', []):
            continue
        if (Path(unit['source']) / relative).as_posix() == origin:
            data = safe_index_path(root, name).read_bytes()
            if row.get('sha256') != hashlib.sha256(data).hexdigest():
                return False
            if PLUGIN:
                # Both plugins expose the workflow scripts at stable direct paths.
                installed = origin.replace('skills/phase/', 'skills/').replace('skills/milestone/', 'skills/')
                if origin == 'skills/phase/pytest/phase_selection.py':
                    installed = 'skills/process-phase/pytest/phase_selection.py'
                source = safe_index_path(PLUGIN, installed)
                return source.is_file() and source.read_bytes() == data
            return True
    return False


def verified_routing_companion(root, routing, records, units):
    """Bind the project prompt hook to the current route and the selected setup's own sibling."""
    if routing is None:
        return False
    hooks = routing['routing_hooks']()
    name = hooks['COMPANION']
    for relative in (routing['SETTINGS'], hooks['RECEIPT']):
        if not safe_index_path(root, relative).is_file():
            return False
    config, state = routing['saved_route'](root)
    if not state or state['config'] != config or not state['handlers']:
        return False
    source = Path(routing['__file__']).with_name('prompt.py')
    if PLUGIN:
        provider = routing['verified_provider'](routing['read_object'](PLUGIN / '.claude-plugin/plugin.json'))
        if not provider or not any(routing['plugin_owner'](config, client) == provider for client in state['handlers']):
            return False
    else:
        relative = source.relative_to(root).as_posix()
        if (not any(config['delivery'][client] == 'sync' and
                    any(Path(relative).is_relative_to(prefix) for prefix in routing['DISCOVERY'][client])
                    for client in state['handlers'])
                or records.get(relative, {}).get('origin') != 'skills/workflow-routing/scripts/prompt.py'
                or not delivered_source(root, relative, records, units)):
            return False
    if source != source.resolve() or not source.is_file():
        return False
    data = safe_index_path(root, name).read_bytes()
    return hashlib.sha256(data).hexdigest() == state['sha256'] and data == source.read_bytes()


def committed_scope_file(root, name):
    path = safe_index_path(root, name)
    if not path.is_file():
        raise IndexHold('ambiguous_scope', name)
    data = path.read_bytes()
    try:
        for view in (':0:',) if SCOPE_VIEW['index'] else ('HEAD:', ':0:'):
            if git_bytes(root, 'cat-file', 'blob', view + name, repository_view=True) != data:
                raise IndexHold('ambiguous_scope', name)
    except ValueError as exc:
        raise IndexHold('ambiguous_scope', name) from exc
    return data


def authorized_exclusions(root, docs, candidates, modules, aliases, stale=None, *, source_roots):
    """The members of each owner-approved exclusion, each row pinned by its members' paths and bytes.
    With "pin": "paths" (repeated in its ruling) a row pins the paths only. With stale, a dict, an inventory
    that no longer matches is collected there for scope-refresh instead of held; every other check holds."""
    name = BASE + 'scope.json'
    if not safe_index_path(root, name).exists():
        return set(), {}
    raw = committed_scope_file(root, name)
    digests = {name: hashlib.sha256(raw).hexdigest()}
    try:
        scope = index_json(raw)
        value = git_bytes(root, 'config', '--local', '--no-includes', '--null', '--get-all',
                          'devtools.componentScopeApproval', repository_view=True)
        approval_raw, end = value.split(b'\0')
        if end:
            raise ValueError('unterminated scope approval')
        approval = index_json(approval_raw)
    except (ValueError, UnicodeError) as exc:
        raise IndexHold('ambiguous_scope', name) from exc
    # One approved digest, or several while a release moves the scope from one to the next.
    approved = approval.get('scope_sha256') if isinstance(approval, dict) else None
    approved = [approved] if isinstance(approved, str) else approved
    if (not isinstance(approval, dict) or set(approval) != {'owner', 'scope_sha256'}
            or not isinstance(approval['owner'], str) or not approval['owner'].strip()
            or not isinstance(approved, list) or not approved
            or not all(isinstance(d, str) and re.fullmatch(r'[0-9a-f]{64}', d) for d in approved)
            or len(set(approved)) != len(approved) or digests[name] not in approved
            or not version_one(scope, 'exclusions') or not isinstance(scope['exclusions'], list)
            or not scope['exclusions']):
        raise IndexHold('ambiguous_scope', name)
    excluded, roots = set(), []
    for row in scope['exclusions']:
        fields = {'root', 'reason', 'ruling', 'ruling_sha256', 'inventory_sha256'}
        if (not isinstance(row, dict) or set(row) not in (fields, fields | {'pin'})
                or not all(isinstance(v, str) and v.strip() for v in row.values())
                or row.get('pin', 'paths') != 'paths'):
            raise IndexHold('ambiguous_scope', name)
        pin = {'pin': row['pin']} if 'pin' in row else {}
        directory = safe_index_path(root, row['root'])
        for alias, target in aliases.items():
            if overlaps(alias, directory):
                raise IndexHold('unsafe_path', alias.relative_to(root).as_posix())
            if not overlaps(target, directory):
                continue
            # The ruling names the real archive, never a path through the link.
            milestones = target / 'milestones'
            if (alias != root / '.planning' or pin or not directory.is_relative_to(milestones)
                    or len(directory.relative_to(milestones).parts) < 2 or not directory.is_dir()
                    or any(overlaps(directory, source) for source in source_roots)):
                raise IndexHold('unsafe_path', alias.relative_to(root).as_posix())
        prefix = row['root'] + '/'
        members = sorted(p for p in candidates if p == row['root'] or p.startswith(prefix))
        if (not members or modules.intersection(members) or docs.is_relative_to(directory)
                or directory.is_relative_to(docs) or (roots and row['root'] <= roots[-1])
                or any(directory.is_relative_to(root / earlier) for earlier in roots)):
            raise IndexHold('ambiguous_scope', row['root'])
        roots.append(row['root'])
        ruling = row['ruling']
        data = committed_scope_file(root, ruling)
        try:
            decision = index_json(data)
        except ValueError as exc:
            raise IndexHold('ambiguous_scope', ruling) from exc
        digest = hashlib.sha256(data).hexdigest()
        expected = dict(version=1, decision='exclude', owner=approval['owner'], root=row['root'],
                        reason=row['reason'], **pin, inventory_sha256=row['inventory_sha256'])
        if (digest != row['ruling_sha256'] or not version_one(decision, 'decision', 'owner', 'root', 'reason',
                                                              *pin, 'inventory_sha256') or decision != expected):
            raise IndexHold('ambiguous_scope', ruling)
        inventory = exclusion_inventory(root, members, row.get('pin'))
        if inventory != row['inventory_sha256']:
            if stale is None:
                raise IndexHold('ambiguous_scope', row['root'])
            stale[row['root']] = inventory
        excluded.update(members)
        digests[ruling] = digest
    return excluded, digests


def scope_json(value):
    """The layout of a scope file or ruling: two-space JSON in insertion order, with a final newline."""
    return (json.dumps(value, indent=2, ensure_ascii=False) + '\n').encode('utf-8')


def scope_refresh(root, names=()):
    """Recompute the pins of stale exclusions, in place, after the reader's every other check holds.
    It needs a committed scope.json that the clone's approval names, and it never writes an approval."""
    stale = {}
    try:
        _, routing = workflow_route(root, None)
        workflow_scope(root, routing, stale=stale)
        name = BASE + 'scope.json'
        scope = index_json(committed_scope_file(root, name))
        rows = {row['root']: row for row in scope['exclusions']}
        unknown = sorted(set(names) - set(rows))
        if unknown:
            raise IndexHold('ambiguous_scope', unknown[0])
    except IndexHold as error:
        print(f'scope-refresh: {error.cause} at {error}; nothing written', file=sys.stderr)
        return 2
    chosen = [r for r in dict.fromkeys(names or sorted(stale)) if r in stale]
    if not chosen:
        print('nothing to refresh')
        return 0
    writes, lines = {}, []
    for exclusion in chosen:
        row = rows[exclusion]
        ruling = index_json(safe_index_path(root, row['ruling']).read_bytes())
        ruling['inventory_sha256'] = stale[exclusion]
        data = scope_json(ruling)
        writes[row['ruling']] = data
        lines.append(f"refreshed {exclusion}: {row['inventory_sha256']} -> {stale[exclusion]}")
        row['inventory_sha256'], row['ruling_sha256'] = stale[exclusion], hashlib.sha256(data).hexdigest()
    writes[name] = scope_json(scope)  # last, so an interrupted run leaves the old scope refusing new rulings
    try:
        replace_all(root, writes)
    except OSError as error:
        restored = '' if 'not restored' in str(error) else '; every file restored'
        print(f'scope-refresh: {error}{restored}', file=sys.stderr)
        return 2
    print('\n'.join(lines))
    print('scope.json sha256', hashlib.sha256(writes[name]).hexdigest())
    print('approve it beside the digests already approved, in devtools.componentScopeApproval '
          'and, for CI, DEVTOOLS_COMPONENT_SCOPE_APPROVAL; this command approves nothing')
    return 0


def replace_all(root, writes):
    """Write every file or none: stage each beside its target, replace in order, restore on failure.
    Raises OSError naming any file it could not restore."""
    staged, done = {}, []

    def stage(path, data):
        fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.scope-refresh-')
        try:
            with os.fdopen(fd, 'wb') as stream:
                stream.write(data)
            os.chmod(temporary, stat.S_IMODE(path.stat().st_mode))
        except BaseException:
            Path(temporary).unlink(missing_ok=True)
            raise
        return Path(temporary)

    try:
        for name, data in writes.items():
            path = safe_index_path(root, name, kind='file')
            before = path.read_bytes()
            staged[name] = (path, stage(path, data), before)
        for name, (path, temporary, _) in staged.items():
            os.replace(temporary, path)
            done.append(name)
    except BaseException as error:
        lost = []
        for name in done:
            path, _, before = staged[name]
            restore = None
            try:
                restore = stage(path, before)
                os.replace(restore, path)
            except OSError:
                lost.append(name)
                if restore is not None:
                    restore.unlink(missing_ok=True)
        if lost:
            raise OSError(f'{error}; not restored: {", ".join(lost)}') from error
        raise
    finally:
        for path, temporary, _ in staged.values():
            temporary.unlink(missing_ok=True)


def exclusion_inventory(root, members, pin=None):
    """An exclusion's pin: its sorted member paths, with each member's SHA-256 unless pinned by paths."""
    if pin == 'paths':
        return index_digest(list(members))
    return index_digest([[p, hashlib.sha256(safe_index_path(root, p).read_bytes()).hexdigest()] for p in members])


def overlaps(left, right):
    return left.is_relative_to(right) or right.is_relative_to(left)


def directory_aliases(root, names, tracked, roots, docs, boundaries):
    """Bind one-hop links to real indexed directories without walking through links."""
    aliases, bindings = {}, {}

    def real_directory(path):
        current = root
        for part in path.relative_to(root).parts:
            current /= part
            if (part == '.git' or current.relative_to(root).as_posix() in boundaries
                    or current.is_symlink() or not current.is_dir()
                    or os.path.lexists(current / '.git')):
                return False
        return True

    def present(member):
        path = root / member
        return real_directory(path.parent) and not path.is_symlink() and path.is_file()

    for name in sorted(names):
        link = root / name
        entries = tracked.get(name, ())
        if not any(mode == b'120000' for mode, _, _ in entries) and not link.is_symlink():
            continue
        if not real_directory(link.parent) or not link.is_symlink():
            raise IndexHold('unsafe_path', name)
        raw = os.fsencode(os.readlink(link))
        if entries:
            mode, oid, stage = entries[0]
            if (len(entries) != 1 or stage != b'0' or mode != b'120000'
                    or git_bytes(root, 'cat-file', 'blob', oid.decode(), repository_view=True) != raw):
                raise IndexHold('unsafe_path', name)
        # Regular file links still go through the ordinary source and evidence checks.
        if link.is_file():
            continue
        if (not entries or overlaps(link, docs) or any(overlaps(link, source) for source in roots)
                or os.path.isabs(raw)):
            raise IndexHold('unsafe_path', name)
        target = link.parent
        parts = list(Path(os.fsdecode(raw)).parts)
        while parts and parts[0] == '..' and target != root:
            target = target.parent
            parts.pop(0)
        if '..' in parts:
            raise IndexHold('unsafe_path', name)
        target = target.joinpath(*parts)
        if (overlaps(target, link) or overlaps(target, docs) or not real_directory(target)):
            raise IndexHold('unsafe_path', name)
        prefix = target.relative_to(root).as_posix() + '/'
        if not any(member.startswith(prefix) and len(rows) == 1 and rows[0][2] == b'0'
                   and rows[0][0] in (b'100644', b'100755') and present(member)
                   for member, rows in tracked.items()):
            raise IndexHold('unsafe_path', name)
        aliases[link] = target
        bindings[name] = hashlib.sha256(raw).hexdigest()
    return aliases, bindings


def planning_snapshot(root, tracked, candidates):
    """Bind a pre-proof checkout to one locally selected commit, never to a moving ref."""
    if (SCOPE_VIEW['index'] or BASE + 'scope.json' in tracked or BASE + 'verification.json' in tracked
            or BASE + 'COMPONENTS.md' not in tracked or not SETTINGS_FILE.is_file()):
        return {}
    try:
        base = git_bytes(root, 'config', '--local', '--no-includes', '-z', '--get-all',
                         'devtools.componentPlanningBase', repository_view=True)
        head = git_bytes(root, 'rev-parse', '--verify', 'HEAD', repository_view=True).rstrip()
        if base != head + b'\0' or not (root / '.git').is_dir() or (root / '.git').is_symlink():
            return {}
        trees = git_bytes(root, 'worktree', 'list', '--porcelain', '-z', repository_view=True)
        if sum(row.startswith(b'worktree ') for row in trees.split(b'\0')) != 1:
            return {}
        git_bytes(root, '--no-replace-objects', 'diff-index', '--cached', '--quiet', head.decode(), '--',
                  repository_view=True)
    except ValueError:
        return {}

    # Git's working-tree diff can trust stat data, filters or assume-unchanged.
    # Compare the actual bytes to the pinned index blobs instead.
    policy = '.devtools/ontology-policy.json'
    if policy not in tracked:
        return {}
    inputs = {SETTINGS_FILE.relative_to(root).as_posix(), BASE + 'COMPONENTS.md', policy}
    for name in ('.devtools.toml', '.devtools-receipt.json', BASE + 'layers.toml',
                 BASE + 'external.toml', BASE + 'unassigned-baseline.txt'):
        if name in tracked or (root / name).exists():
            inputs.add(name)
    bindings = {}
    for name in sorted(candidates | inputs):
        rows = tracked.get(name, ())
        if len(rows) != 1 or rows[0][0] not in (b'100644', b'100755') or rows[0][2] != b'0':
            raise IndexHold('ambiguous_scope', name)
        path = safe_index_path(root, name, kind='file')
        if not path.is_file():
            raise IndexHold('ambiguous_scope', name)
        data = path.read_bytes()
        blob = hashlib.new('sha1' if len(head) == 40 else 'sha256', b'blob %d\0' % len(data))
        blob.update(data)
        if blob.hexdigest().encode() != rows[0][1]:
            raise IndexHold('ambiguous_scope', name)
        # Domain-separate this local proof from a normal source-scope approval.
        bindings[name] = hashlib.sha256(b'planning\0' + head + data).hexdigest()
        if name == policy:
            declared = index_json(data)
            if not isinstance(declared, dict) or declared.get('mode') != 'advisory':
                return {}
    return bindings


def workflow_scope(root, routing=None, *, stale=None):
    top = git_bytes(root, 'rev-parse', '--show-toplevel', repository_view=True).removesuffix(b'\n')
    if Path(os.fsdecode(top)).resolve() != root:
        raise IndexHold('ambiguous_scope', str(root))
    docs = safe_index_path(root, SETTINGS['docs_dir'], kind='directory')
    roots = []
    for directory in [SETTINGS['package_dir'], *EXTRA_DIRS]:
        source = safe_index_path(root, directory)
        if (docs.is_relative_to(source) or source.is_relative_to(docs)
                or (source.exists() and not source.is_dir())
                or any(source.is_relative_to(other) or other.is_relative_to(source) for other in roots)):
            raise IndexHold('ambiguous_scope', directory)
        roots.append(source)
    listed = git_bytes(root, 'ls-files', '-z', '--others', '--exclude-standard', repository_view=True)
    names = {os.fsdecode(name) for name in listed.split(b'\0') if name}
    boundaries = {name.rstrip('/') for name in names if name.endswith('/')}
    tracked = {}
    listing = git_bytes(root, 'ls-files', '-z', '--stage', repository_view=True)
    for row in listing.split(b'\0')[:-1]:
        metadata, raw_name = row.split(b'\t', 1)
        name = os.fsdecode(raw_name)
        tracked.setdefault(name, []).append(metadata.split())
        names.add(name)
        if metadata.startswith(b'160000 '):
            boundaries.add(name)
    # Diagnose the redirect first. A repository boundary on its own still holds the census.
    names.difference_update(name + '/' for name in boundaries)
    aliases, bindings = directory_aliases(root, names, tracked, roots, docs, boundaries)
    names.difference_update(bindings)  # A directory alias can itself have a source suffix.
    for name in sorted(boundaries):
        path = root / name
        directory = next((d for d in roots if path.is_relative_to(d)), root)
        if counted_source(path.relative_to(directory) / 'source.py') or any(d.is_relative_to(path) for d in roots):
            raise IndexHold('ambiguous_scope', name)
    modules = set(counted_modules(root))
    unsupported = {'.pyi', '.pyx', '.js', '.jsx', '.mjs', '.cjs', '.ts', '.tsx', '.go', '.rs', '.java',
                   '.kt', '.c', '.h', '.cc', '.cpp', '.cs', '.swift', '.rb', '.php', '.sh'}
    candidates, missing = set(), set()
    records, units = sync_sources(root)
    equipment = {}
    # The portable hook copies selected scripts into the project. Bind those exact
    # files to the proof so an upgrade invalidates it even in an offline checkout.
    unit = Path('.devtools/commit-checks')
    if PLUGIN and (root / unit / 'plugin/.claude-plugin/plugin.json').is_file():
        mismatch = False
        for origin in SYNC_SCRIPTS:
            if origin.startswith('skills/commit-checks/scripts/'):
                name = unit / 'scripts' / Path(origin).name
            elif origin.startswith(('skills/components/', 'skills/phase/process-phase/',
                                    'skills/milestone/process-phase/', 'skills/workflow-routing/')):
                name = unit / 'plugin' / origin.replace('skills/phase/', 'skills/').replace('skills/milestone/', 'skills/')
            else:
                continue
            if str(name) not in names:
                continue
            path = safe_index_path(root, str(name), kind='file')
            data = path.read_bytes()
            if PLUGIN != root / unit / 'plugin':
                source = PLUGIN / (name.relative_to(unit / 'plugin') if name.is_relative_to(unit / 'plugin') else origin)
                if not source.is_file() or source.read_bytes() != data:
                    mismatch = True
            equipment[str(name)] = hashlib.sha256(data).hexdigest()
        # Exact installed Python inventories from delivery_sources, never a
        # version claim or a per-file mix. Still bind every byte to the proof.
        if mismatch and index_digest(equipment) not in {
            '917270cc2b2dd0fd82107e24dc40cd5f983576acc67aa507afb85ec3e8122408',  # 0.2.136
            '1a387fecf2ceb6ff6e06aa1d8ef929fc81839f9e2503193a8e337d62a699c1eb',  # 0.3.3
        }:
            raise IndexHold('ambiguous_scope', str(unit))
    for name in sorted(names | modules):
        path = root / name
        if path.suffix.lower() not in unsupported and path.suffix.lower() != '.py':
            continue
        directory = next((d for d in roots if path.is_relative_to(d)), root)
        relative = path.relative_to(directory)
        if not relative.parts:
            continue
        if not counted_source(relative.with_suffix('.py')):
            continue
        candidate = safe_index_path(root, name)
        if directory != root and not candidate.exists():
            missing.add(name)  # A planning snapshot must also account for tracked deletions.
            continue
        if not candidate.is_file():
            raise IndexHold('ambiguous_scope', name)
        if name not in modules:
            if name == '.devtools/workflow-routing/prompt.py':
                if verified_routing_companion(root, routing, records, units):
                    continue
            elif name in equipment or delivered_source(root, name, records, units):
                continue
        candidates.add(name)
    excluded, authority = authorized_exclusions(root, docs, candidates, modules, aliases, stale, source_roots=roots)
    if not authority and (missing or candidates - modules) and not (docs / 'scope.json').exists():
        authority = planning_snapshot(root, tracked, candidates | missing)
        excluded.update(authority)
    for name in sorted(candidates - excluded - modules):
        raise IndexHold('unsupported_source' if Path(name).suffix.lower() in unsupported else 'ambiguous_scope', name)
    return sorted(modules), {**authority, **equipment, **bindings}


def index_inventory(root, scope):
    modules, authority = scope
    inputs = set(modules)
    if SETTINGS_FILE.is_file():
        inputs.add(SETTINGS_FILE.relative_to(root).as_posix())
    for name in ('COMPONENTS.md', 'graph.md', 'external.toml', 'layers.toml', 'unassigned-baseline.txt'):
        if safe_index_path(root, BASE + name, kind='file').is_file():
            inputs.add(BASE + name)
    for folder in ('modules', 'external'):
        directory = safe_index_path(root, BASE + folder, kind='directory')
        inputs.update(p.relative_to(root).as_posix() for p in directory.rglob('*.md'))
    rows = [[name, hashlib.sha256(safe_index_path(root, name, kind='file').read_bytes()).hexdigest()]
            for name in sorted(inputs)]
    rows.extend([name, digest] for name, digest in authority.items() if name not in inputs)
    return dict(files=sorted(rows), settings=SETTINGS)


def index_digest(value):
    return hashlib.sha256(wire(value)).hexdigest()


def version_one(value, *fields):
    return (isinstance(value, dict) and set(value) == {'version', *fields}
            and type(value['version']) is int and value['version'] == 1)


def read_proof(raw):
    if raw is None:
        return None
    try:
        proof = index_json(raw)
        if not version_one(proof, 'inventory_sha256', 'cases') or not isinstance(proof['cases'], list):
            raise ValueError
        if not re.fullmatch('[0-9a-f]{64}', proof['inventory_sha256']):
            raise ValueError
        for case in proof['cases']:
            if set(case) != {'component', 'positive', 'negative', 'observed_positive',
                             'observed_negative', 'source_sha256'}:
                raise ValueError
            if (not re.fullmatch('[0-9a-f]{64}', case['source_sha256'])
                    or not isinstance(case['negative'], str) or not case['negative'].strip()
                    or not ((case['component'] is None and case['positive'] is None)
                            or all(isinstance(case[key], str) and case[key].strip()
                                   for key in ('component', 'positive')))):
                raise ValueError
            for name in ('observed_positive', 'observed_negative'):
                if not isinstance(case[name], list) or not all(isinstance(i, str) and i.strip() for i in case[name]):
                    raise ValueError
    except (ValueError, TypeError, KeyError) as error:
        raise IndexHold('invalid_evidence') from error
    return proof


def verify_probes(root, entries, queries, modules, inventory, previous):
    if not version_one(queries, 'cases') or not isinstance(queries['cases'], list):
        raise IndexHold('invalid_probes')
    rows = {path: digest for path, digest in inventory['files'] if path in modules}
    assigned = {entry['id']: [[name, rows[name]] for name in rows if covers(entry, name)]
                for entry in entries if not subsystem(entry)}
    expected = {key for key, paths in assigned.items() if paths} or {None}
    old = {case['component']: case for case in previous['cases']} if previous else {}
    cases = {}
    for case in queries['cases']:
        if not isinstance(case, dict) or set(case) != {'component', 'positive', 'negative'}:
            raise IndexHold('invalid_probes')
        component, positive, negative = (case[key] for key in ('component', 'positive', 'negative'))
        if ((component is not None and not isinstance(component, str)) or component not in expected
                or component in cases or not isinstance(negative, str) or not tokens(negative)
                or (component is None and positive is not None)
                or (component is not None and (not isinstance(positive, str) or not tokens(positive)))):
            raise IndexHold('invalid_probes')
        digest = index_digest(assigned.get(component, []))
        cases[component] = dict(case, source_sha256=digest)
    if cases.keys() != expected:
        raise IndexHold('invalid_probes')
    changed = {key for key, case in cases.items()
               if key not in old or case['source_sha256'] != old[key]['source_sha256']}

    # Only component ranks enter the proof. Search has no limit, so other
    # kinds cannot affect their order. Keep repeated queries local to this proof.
    @functools.lru_cache(maxsize=None)
    def observe(query):
        if query is None:
            return []
        hits = search(root, query, None, entries=entries, modules=(), external=(), cache=False)
        return [hit['id'].split(' ', 1)[0] for hit in hits if hit['kind'] == 'component']

    for component, case in cases.items():
        for term in ('positive', 'negative'):
            if component not in changed and case[term] != old[component][term]:
                previous_hits = observe(old[component][term])
                conflicts = previous_hits[:1] if term == 'positive' else previous_hits
                if changed.isdisjoint(conflicts):
                    raise IndexHold('invalid_probes')
            case['observed_' + term] = observe(case[term])
    if any(case['observed_positive'][:1] != ([key] if key else []) or case['observed_negative']
           for key, case in cases.items()):
        raise IndexHold('probe_failed')
    return [cases[key] for key in sorted(cases)]

def workflow_index(root, *, workflow, target, probes=None, routing=None, lookup=None):
    """Return the same decision for entry, lookup and explicit proof publication."""
    catalog_name = BASE + 'COMPONENTS.md'
    submitting = probes is not None

    def hold(cause, verification_cause=None):
        return index_result(workflow, target, catalog_name, verification_cause if submitting and verification_cause else cause)

    def destination():
        path = safe_index_path(root, BASE + 'verification.json')
        if not path.exists():
            return None, None
        if not path.is_file():
            raise IndexHold('unsafe_path', str(path))
        stat = path.stat()
        return path.read_bytes(), (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns)

    try:
        scope = workflow_scope(root, routing)
        modules, _ = scope
        catalog_path = safe_index_path(root, catalog_name)
        prior = destination()
        previous = read_proof(prior[0])
        inventory = index_inventory(root, scope)
        if not catalog_path.exists():
            return hold('missing_catalog', 'invalid_entry')
        entries = read_components(root)
        if not entries and modules:
            return hold('starter_with_source', 'invalid_entry')
        for entry in entries:
            for field in ('modules', 'tests', 'duplicates'):
                for name in values(entry, field):
                    path = safe_index_path(root, name.removesuffix('/'))
                    if field == 'modules' and path.is_dir():
                        for member in path.rglob('*.py'):
                            safe_index_path(root, member.relative_to(root).as_posix())
            names = ' '.join(values(entry, 'modules'))
            if not name_words(entry.get('does', '')) - name_words(names):
                return hold('entry_gap', 'invalid_entry')
        for name in external_config(root):
            if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', name):
                raise IndexHold('unsafe_path', f'{BASE}external.toml')
        if external_skips(root):
            raise IndexHold('missing_dependency', f'{BASE}external.toml')
        files, errors = build_index(root, lookup=lookup)
        if any(isinstance(problem, DependencyDiagnostic) for problem in errors):
            raise IndexHold('missing_dependency', f'{BASE}external.toml')
        for name in files:
            safe_index_path(root, name)
        if errors:
            return hold('entry_gap', 'invalid_entry')
        if coverage(root, entries)[0]:
            return hold('unassigned', 'invalid_entry')
        if (stale_files(root, files) or set(name for name, _ in inventory['files']
                if name.startswith((BASE + 'modules/', BASE + 'external/'))) - files.keys()
                or (not SETTINGS['allow_baseline'] and (root / BASE / 'unassigned-baseline.txt').is_file())):
            return hold('stale_output', 'invalid_output')
        digest = index_digest(inventory)
        if submitting:
            try:
                queries = index_json(probes) if isinstance(probes, bytes) else probes
            except ValueError:
                return hold('invalid_probes')
        elif previous:
            queries = dict(version=1, cases=[{key: case[key] for key in ('component', 'positive', 'negative')}
                                            for case in previous['cases']])
        else:
            return hold('missing_proof')
        try:
            cases = verify_probes(root, entries, queries, set(modules), inventory, previous)
        except IndexHold as error:
            return hold('stale_proof', error.cause)
        fresh = wire(dict(version=1, inventory_sha256=digest, cases=cases))
        if not submitting and fresh != prior[0]:
            return hold('stale_proof')

        def recheck():
            try:
                with redirect_stderr(io.StringIO()):
                    current = working_settings()
                if (current == inventory['settings'] and destination() == prior
                        and index_inventory(root, workflow_scope(root, routing)) == inventory):
                    return
            except (SystemExit, OSError, ValueError, TypeError, KeyError, RuntimeError):
                pass
            raise IndexHold('write_conflict', BASE + 'verification.json')

        if fresh == prior[0]:
            recheck()
        else:
            path = root / BASE / 'verification.json'
            fd, name = tempfile.mkstemp(dir=path.parent, prefix='.verification-')
            temporary = Path(name)
            try:
                with os.fdopen(fd, 'wb') as stream:
                    stream.write(fresh)
                recheck()
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)
        return hold('verified')
    except IndexHold as error:
        return index_result(workflow, target, catalog_name, error.cause, str(error))
    except (ValueError, TypeError, OSError, SyntaxError, KeyError, RuntimeError) as error:
        return index_result(workflow, target, catalog_name, 'invalid_settings', str(error))


class WorkflowArgumentError(ValueError):
    pass


class IndexArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        command = self.prog.rsplit(' ', 1)[-1]
        if command in ('search', 'workflow-check'):
            raise WorkflowArgumentError(command, message)
        super().error(message)


def workflow_selectors(workflow, target):
    if workflow not in ('milestone', 'phase'):
        workflow = None
    if not isinstance(target, str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,199}', target):
        target = None
    return workflow, target


def workflow_entry(args, root, unknown):
    """Standalone tools keep their original behavior. Workflow checks bypass the parse cache."""
    workflow, target = getattr(args, 'workflow', None), getattr(args, 'target', None)
    explicit = workflow is not None or target is not None or args.command == 'workflow-check'
    workflow, target = workflow_selectors(workflow, target)
    invalid = unknown or args.check or args.strict
    if explicit and (invalid or not workflow or not target):
        return index_result(workflow, target, None, 'invalid_request')
    target = target or args.command
    try:
        project = next((p for p in (root, *root.parents) if (p / '.git').exists()), root)
        workflow, routing = workflow_route(project, workflow)
        if invalid and workflow:
            return index_result(None, None, None, 'invalid_request')
        if workflow and project != root:
            raise IndexHold('ambiguous_scope', str(root))
        if not workflow:
            return None
        if PLUGIN and root != checkout_root():
            raise IndexHold('ambiguous_scope', str(root))
        if SETTINGS_FILE.is_relative_to(root):
            safe_index_path(root, SETTINGS_FILE.relative_to(root).as_posix())
        elif SETTINGS_FILE.exists() or PLUGIN:
            raise IndexHold('unsafe_path', str(SETTINGS_FILE))
        with redirect_stderr(io.StringIO()) as diagnostic:
            try:
                configure_index(working_settings())
            except (SystemExit, IndexError) as error:
                raise IndexHold('invalid_settings', diagnostic.getvalue().strip() or str(SETTINGS_FILE)) from error
        CACHE['on'] = False
        STATE.clear()
        FACTS.clear()
        SPLIT.clear()
        args.lookup = {} if args.command == 'search' else None
        return workflow_index(root, workflow=workflow, target=target, routing=routing, lookup=args.lookup,
                              probes=sys.stdin.buffer.read() if getattr(args, 'verify_stdin', False) else None)
    except IndexHold as error:
        return index_result(workflow, target, None, error.cause, str(error))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError) as error:
        return index_result(workflow, target, None, 'invalid_settings', str(error))


def main(argv: list[str] | None = None) -> int:
    parser = IndexArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--strict', action='store_true', help='with --check: also fail on a module with no component')
    parser.add_argument('--no-cache', dest='fresh', action='store_true',
                        help='parse every source file, ignoring what earlier runs kept')
    commands = parser.add_subparsers(dest='command')
    reach = commands.add_parser('reach', help='query Python dependency paths using GND')
    reach.add_argument('mode', choices=('forward', 'reverse', 'candidates', 'safety'))
    for flag in ('source-dir', 'entry', 'console', 'script'):
        reach.add_argument('--' + flag, action='append', default=[])
    reach.add_argument('--profile', default='selected')
    reach.add_argument('--context', type=Path)
    reach.add_argument('--suggest-context', action='store_true', help='group dispatch gaps and suggest validated context spans')
    reach.add_argument('--target')
    reach.add_argument('--revision')
    reach.add_argument('--scenario', type=Path)
    reach.add_argument('--argv-json')
    reach.add_argument('--explain-limits', action='store_true', help='report the budget and cause of a typed limit')
    reach.add_argument('--gnd-python', default=sys.executable)
    commands.add_parser('write')
    commands.add_parser('init')
    inspect = commands.add_parser('workflow-check', allow_abbrev=False)
    inspect.add_argument('--verify-stdin', action='store_true')
    inspect.add_argument('--scope-from-index', action='store_true',
                         help='compare the scope file and its rulings with the index, not HEAD, to prove a staged scope')
    find = commands.add_parser('search', allow_abbrev=False)
    for command in (inspect, find):
        command.add_argument('--workflow')
        command.add_argument('--target')
    find.add_argument('words', nargs='+')
    find.add_argument('--record', action='store_true', help='write a search receipt under the index')
    find.add_argument('--limit', type=int, default=5)
    find.add_argument('--explain', action='store_true', help='show the query words each hit matched')
    find.add_argument('--ontology', metavar='PATH', help='look up an exact ID in a current ontology snapshot')
    find.add_argument('--no-cache', action='store_true', help='the same as --no-cache before the command')
    refresh = commands.add_parser('scope-refresh', allow_abbrev=False,
                                  help='recompute the pins of stale scope exclusions; approves nothing')
    refresh.add_argument('--exclusion', action='append', default=[], metavar='ROOT',
                         help='refresh this exclusion only (repeatable); default: every stale one')
    decide = commands.add_parser('decision', help='record a reuse decision for named files')
    decide.add_argument('--file', action='append', required=True)
    decide.add_argument('--receipt', action='append', required=True)
    decide.add_argument('--action', choices=('reuse', 'adapt', 'new'), required=True)
    decide.add_argument('--reason', required=True)
    brief = commands.add_parser('brief', help='write or check a coder brief')
    command = brief.add_mutually_exclusive_group(required=True)
    command.add_argument('--check', dest='brief_check', type=Path)
    command.add_argument('--write', type=Path)
    brief.add_argument('--decision', action='append')
    brief.add_argument('--file', action='append')
    brief.add_argument('--run', nargs=argparse.REMAINDER, help='give the checked bytes to this command')
    stats = commands.add_parser('stats')
    stats.add_argument('--write-baseline', action='store_true')
    stubs = commands.add_parser('draft')
    stubs.add_argument('--only', default='', help='only modules whose path starts with this')
    stubs.add_argument('--by-importers', action='store_true', help='most-imported modules first')
    diff = commands.add_parser('changed')
    view = diff.add_mutually_exclusive_group()
    view.add_argument('--staged', action='store_true')
    view.add_argument('--range', dest='revision_range', metavar='BASE..TIP')
    view.add_argument('--base', default='main', help='branch or commit the change will merge into')
    diff.add_argument('--scope-from-index', action='store_true',
                      help='compare the scope file and its rulings with the index, not HEAD (implied by --staged)')
    diff.add_argument('--index-only', action='store_true',
                      help='check index changes against the base; the caller judges search on a separate Git view')
    diff.add_argument('--strict', dest='strict_changed', action='store_true',
                      help='also fail on a new caller of a deprecated or duplicate component, and on a '
                           "component's reread: line left unanswered (a subsystem's never fails)")
    rows = commands.add_parser('facts')
    rows.add_argument('--base', default='', help='write the facts as they were at the merge base with this branch or commit')
    rows.add_argument('--search', action='store_true')
    rows.add_argument('--scope-from-index', action='store_true',
                      help='compare the scope file and its rulings with the index, not HEAD (implied by --staged)')
    views = rows.add_mutually_exclusive_group()
    views.add_argument('--staged', action='store_true')
    views.add_argument('--range', dest='revision_range')
    rows.add_argument('--modules', action='store_true', help='also the files: which component holds which, which imports which, which are private')
    rows.add_argument('--out', type=Path, help='write to this file instead of printing')
    look = commands.add_parser('review')
    look.add_argument('areas', nargs='*', help='only leads that name a component whose id starts with one of these')
    look.add_argument('--all', action='store_true', help='print every lead instead of the first 40 of each group')
    one = commands.add_parser('show')
    one.add_argument('id')
    names = commands.add_parser('list')
    names.add_argument('area', nargs='?', default='')
    # A file name that is not UTF-8 is held as os.fsdecode spells it, which no UTF-8 stream can write, and a
    # stream may take less than UTF-8: what it cannot write is printed with a backslash escape, not stopped on.
    # Before the arguments are read, as argparse prints the help and its errors itself.
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(errors='backslashreplace')
    parse_error = None
    args = argparse.Namespace()
    try:
        args, unknown = parser.parse_known_args(argv, namespace=args)
    except WorkflowArgumentError as error:
        command, parse_error = error.args
        # The outer parser already selected the root before dispatching the subcommand.
        context = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
        for flag in ('--workflow', '--target'):
            context.add_argument(flag, nargs='?', const='')
        args, _ = context.parse_known_args(argv, namespace=args)
        args.command = command
        unknown = [parse_error]
    SCOPE_VIEW['index'] = bool(getattr(args, 'staged', False) or getattr(args, 'scope_from_index', False))
    if getattr(args, 'scope_from_index', False) and getattr(args, 'revision_range', None):
        print('--scope-from-index judges the staged index; a committed --range reads its own commits', file=sys.stderr)
        return 2
    checked = False
    if args.command in ('workflow-check', 'search'):
        root = args.root.resolve() if args.root is not None else checkout_root()
        if args.root is None and not PLUGIN:
            # A synced launcher selects its own checkout even when called from elsewhere.
            root = next((p for p in Path(__file__).resolve().parents if (p / '.git').exists()), root)
        decision = workflow_entry(args, root, unknown)
        if decision is not None:
            result, code = decision
            if args.command == 'workflow-check' or code:
                print(wire(result).decode('utf-8'), end='',
                      file=sys.stdout if args.command == 'workflow-check' else sys.stderr)
                return code
            checked = True
            args.root, args.fresh, args.no_cache = root, True, True
        elif unknown or args.check or args.strict:
            message = 'unrecognized arguments: ' + ' '.join(unknown) if unknown else '--check and --strict cannot be used with search'
            argparse.ArgumentParser.error(find, parse_error or message)
    elif unknown:
        parser.error('unrecognized arguments: ' + ' '.join(unknown))
    if args.command == 'reach':
        return run_reach_query(args)
    git_view = args.command in ('changed', 'facts') and (args.staged or args.revision_range)
    if not git_view and not checked:
        configure_index(working_settings())
    if args.root is None:
        if git_view and not PLUGIN:
            # A synced script's path and its settings may both differ in the checkout.
            here = Path(__file__).resolve().parent
            args.root = next((p for p in (here, *here.parents) if (p / '.git').exists()), ROOT)
        else:
            args.root = ROOT
    args.root = args.root.resolve()
    if args.check and args.command:
        parser.error('--check cannot be combined with a subcommand')
    if args.strict and not args.check:
        parser.error('--strict goes with --check (for the changed command, write it after: changed --strict)')
    STATE.clear()
    CACHE['on'] = not (args.fresh or getattr(args, 'no_cache', False))
    try:
        target = args.root / BASE / 'COMPONENTS.md'
        if args.command == 'init' and target.exists():
            print(f'{BASE}COMPONENTS.md exists; left as it is')
            return 0
        if args.command == 'init' or (not target.exists() and not args.check and args.command in (None, 'write')):
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(STARTER.format(label=LABEL, package_dir=PACKAGE_DIR), encoding='utf-8')
            print(f'wrote {BASE}COMPONENTS.md: add one entry per component, then run `{shlex.quote(sys.executable)} {LABEL} write`')
            if args.command == 'init':
                return 0
        if args.command == 'scope-refresh':
            return scope_refresh(args.root, tuple(args.exclusion))
        if args.command == 'decision':
            if not args.reason.strip():
                raise ValueError('a decision needs a reason')
            for rid in args.receipt:
                if not re.fullmatch(r'[A-Za-z0-9_-]+', rid) or not (args.root / BASE / 'receipts' / (rid+'.json')).is_file():
                    raise ValueError(f'unknown receipt: {rid}')
            identifier = write_record(args.root, 'decisions', {'action': args.action, 'reason': args.reason,
                                      'files': search_file_paths(args.root, args.file), 'receipts': args.receipt})
            print('decision:', identifier)
            return 0
        if args.command == 'brief':
            return check_search_brief(args.root, args)
        if args.command == 'search':
            if args.ontology is not None:
                if args.limit < 1:
                    raise SearchInputError('ontology search requires a positive hit limit')
                query = ' '.join(args.words)
                entries = read_components(args.root)
                hits, binding, relations, ontology_coverage = ontology_search(args.root, args.ontology, query, entries, args.limit)
                for hit in hits:
                    reason = f' [{", ".join(hit["matched"])}]' if args.explain else ''
                    print(f'component {hit["id"]}{reason}: {hit["summary"]}')
                for relation in relations:
                    print(relation)
                if not hits:
                    print('ontology abstains: no supported component matched')
                print(ontology_coverage)
                if args.record:
                    displayed = [{'kind': hit['kind'], 'id': hit['id']} for hit in hits]
                    print('receipt:', record_search(args.root, query, displayed, binding))
                return 0
            hits = search(args.root, ' '.join(args.words), None, cache=not args.no_cache,
                          **(args.lookup if checked else {}))
            displayed = []
            budget = 7000
            total = len(tokens(' '.join(args.words)))

            def why(hit):
                return f' [{len(hit["matched"])}/{total}: {", ".join(hit["matched"])}]' if args.explain else ''

            for hit in hits[:max(0, args.limit)]:
                line = f'{hit["kind"]} {hit["id"]}{why(hit)}: {hit["summary"]}'
                if hit.get('flow'):
                    line += '\nflow: ' + hit['flow']
                # Under a module, the symbols that matched: the first SYMBOLS_SHOWN, those matching most words first.
                symbols_found = hit.get('symbols', [])
                for symbol in symbols_found[:SYMBOLS_SHOWN]:
                    where = f'line {symbol["line"]}' + (', private' if symbol['private'] else '')
                    line += f'\n  symbol {symbol["id"]} ({where}){why(symbol)}: {symbol["summary"]}'
                if len(symbols_found) > SYMBOLS_SHOWN:
                    line += f'\n  +{len(symbols_found) - SYMBOLS_SHOWN} more symbol(s) matched in this module'
                if len(line) > budget:
                    break
                print(line)
                if args.record:
                    item = {'kind': hit['kind'], 'id': hit['id']}
                    if 'symbols' in hit:
                        item['symbols'] = [symbol['id'] for symbol in hit['symbols'][:SYMBOLS_SHOWN]]
                    displayed.append(item)
                budget -= len(line) + 1
            if not any(h['kind'] in {'component', 'subsystem'} for h in hits):
                print('no component matched: this is not proof that nothing exists; search modules/ and git grep')
            print(coverage_line(args.root, read_components(args.root)))
            if args.record:
                print('receipt:', record_search(args.root, ' '.join(args.words), displayed))
            return 0
        if args.command == 'stats':
            entries = read_components(args.root)
            unassigned, _ = coverage(args.root, entries)
            print(coverage_line(args.root, entries))
            print('\n'.join(unassigned))
            if args.write_baseline:
                if not SETTINGS['allow_baseline']:
                    raise ValueError('allow_baseline is false: this project keeps no baseline; give each module a component')
                target = args.root / BASE / 'unassigned-baseline.txt'
                known = set(target.read_text(encoding='utf-8').split()) if target.is_file() else None
                added = [p for p in unassigned if known is not None and p not in known]
                if added:
                    raise ValueError('unassigned baseline cannot grow; assign new modules to components: '
                                     + some(added, 5))
                target.write_text(''.join(p + '\n' for p in unassigned), encoding='utf-8')
            return 0
        if args.command == 'draft':
            found = read_components(args.root) if target.is_file() else []
            print('\n'.join(draft(args.root, found, args.only, args.by_importers)))
            return 0
        if args.command == 'list':
            areas = {}
            for entry in read_components(args.root):
                if entry['id'].startswith(args.area):
                    areas.setdefault(entry['id'].split('.')[0], []).append(entry)
            for area, members in areas.items():
                print(f'## {area} ({len(members)})')
                for entry in members:
                    print(f'{entry["id"]}: {entry.get("does", "")}')
                print()
            return 0
        if args.command == 'changed':
            if args.index_only and (args.staged or args.revision_range):
                parser.error('--index-only requires a base comparison')
            legacy = 0 if args.staged or args.revision_range else changed(args.root, args.base, args.strict_changed)
            # Each commit check already runs this comparison in an isolated checkout.
            if not git_view and args.strict_changed and not legacy:
                decision = workflow_entry(args, args.root, unknown)
                if decision and decision[1]:
                    print(wire(decision[0]).decode('utf-8'), end='')
                    legacy = 1
            if args.index_only or (not git_view and not SETTINGS['require_search']):
                return legacy
            comparisons = search_views(args.root, args.base, args.staged, args.revision_range)
            return max(legacy, judge_search(args.root, comparisons)) if comparisons else legacy
        if args.command == 'facts':
            notes = []
            if args.search or git_view:
                comparisons = search_views(args.root, args.base or 'HEAD', args.staged, args.revision_range)
                data = {'enabled': bool(comparisons), 'comparisons': comparisons}
            else:
                data = facts(args.root, args.base, args.modules, notes)
            text = json.dumps(data, indent=1, sort_keys=True) + '\n'
            for line in notes:  # on standard error: standard output, or the file, holds the document only
                print(f'note: {line}', file=sys.stderr)
            if args.out:
                args.out.write_text(text, encoding='utf-8')
            else:
                sys.stdout.write(text)
            return 0
        if args.command == 'review':
            print('\n'.join(review(args.root, tuple(args.areas), args.all)))
            return 0
        if args.command == 'show':
            print('\n'.join(show(args.root, args.id)))
            return 0
        return write_or_check(args.root, args.check, args.strict)
    except (OSError, ValueError, SyntaxError) as exc:
        print(shown(str(exc)), file=sys.stderr)
        if isinstance(exc, SearchFinding):
            return 1
        if isinstance(exc, SearchInputError) or git_view or (args.command == 'facts' and args.search):
            return 2
        return 1
    finally:
        save_caches()


if __name__ == '__main__':
    sys.exit(main())
