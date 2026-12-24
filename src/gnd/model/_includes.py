"""One resolver and admission guards for pinned version-5 model includes."""
from __future__ import annotations

import copy
import hashlib
import json
import re
from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass, field
from itertools import chain
from pathlib import Path
from typing import Any, NoReturn

from ruamel.yaml.error import YAMLError

from gnd import artifacts
from gnd.documents import ElementOrigin, IncludedFile, NestedIncludedFile
from gnd.errors import ModelLoadError, ModelValidationError, ReferenceInputError, ValidationIssue
from gnd.model._paths import _historical_parts_at, _relative, historical_path_at
from gnd.model._validation import (
    ID_SECTIONS,
    MAX_MODEL_BYTES,
    _iter_constraints,
    _layer1_structural,
    parse_model_document,
    semantic_validate,
)

REASONS = ('include:declaration', 'include:path', 'include:unreadable',
           'include:size', 'include:hash-mismatch', 'include:parse',
           'include:forbidden-section', 'include:invalid-included-model',
           'include:unknown-target', 'include:collision', 'include:unresolved',
           'include:unsupported-route', 'include:cycle', 'include:shared-dependency')
Declarations = list[dict[str, Any]]
SECTIONS = (*ID_SECTIONS[:2], 'constraints', 'deontic_notes')


@dataclass(frozen=True)
class CompositionView:
    document: dict
    origins: tuple
    included: tuple
    issues: tuple
    model: Any = None


def _refuse(reason, path='$', detail='') -> NoReturn:
    code = 'include:' + reason
    raise ModelValidationError([ValidationIssue(
        path=path, message=code + (': ' + detail if detail else ''), rule_id=code)])


def refuse_unresolved() -> NoReturn:
    """Refuse a consumer's include Model without matching resolver metadata."""
    _refuse('unresolved')


def declares_includes(document: object) -> bool:
    return isinstance(document, Mapping) and any(
        key in document for key in ('includes', 'fact_type_constraints'))


def parse_declarations(document: object) -> Declarations:
    if not isinstance(document, Mapping) or document.get('version') not in (5, 6):
        _refuse('declaration')
    entries = document.get('includes')
    if not isinstance(entries, list) or not 1 <= len(entries) <= 8:
        _refuse('declaration', '$.includes')
    ids = set()
    for i, entry in enumerate(entries):
        path = f'$.includes[{i}]'
        if not isinstance(entry, Mapping) or set(entry) != {'id', 'path', 'sha256'}:
            _refuse('declaration', path)
        identifier, relative, digest = (entry[k] for k in ('id', 'path', 'sha256'))
        if (not isinstance(identifier, str) or not 1 <= len(identifier) <= 128
                or identifier in ids or not isinstance(relative, str)
                or not 1 <= len(relative) <= 4096 or not isinstance(digest, str)
                or not re.fullmatch('[0-9a-f]{64}', digest)):
            _refuse('declaration', path)
        ids.add(identifier)
    if 'fact_type_constraints' in document:
        attached = document['fact_type_constraints']
        if not isinstance(attached, list) or not attached:
            _refuse('declaration', '$.fact_type_constraints')
        for i, entry in enumerate(attached):
            if (not isinstance(entry, Mapping) or set(entry) != {'fact_type', 'constraints'}
                    or not isinstance(entry['fact_type'], str) or not entry['fact_type']
                    or not isinstance(entry['constraints'], list) or not entry['constraints']):
                _refuse('declaration', f'$.fact_type_constraints[{i}]')
    return entries


def parse_included(raw: bytes, *, include_id: str, path: str) -> dict:
    try:
        doc = parse_model_document(raw, source=path)
        if isinstance(doc, dict):
            return doc
    except (ModelLoadError, UnicodeError, ValueError, TypeError, RecursionError, YAMLError):
        pass
    _refuse('parse', f'includes[{include_id}]')


def _structural(document):
    try:
        from gnd.model._authoring import explain_defaults
        return explain_defaults(_layer1_structural(document), document)
    except (TypeError, ValueError, RecursionError):
        _refuse('declaration')



def _clone(value):
    try:
        return copy.deepcopy(value)
    except RecursionError:
        _refuse('declaration', detail='container depth refused during composition')


def include_reason(error) -> str | None:
    """The rule ID a reader repeats when its own refusal has room for one reason code."""
    return next((i.rule_id for i in error.issues
                 if i.rule_id.startswith('include:') or i.rule_id == 'trace:unsupported-reader'), None)

def _ids(document):
    """One shared id-bearing-kind walk, including anonymous constraint origins."""
    for section in (*ID_SECTIONS, 'constraints', 'deontic_notes'):
        for i, element in enumerate(document.get(section, [])):
            address = f'$.{section}[{i}]'
            yield address, element
            if section == 'fact_types':
                for j, constraint in enumerate(element.get('constraints', [])):
                    yield f'{address}.constraints[{j}]', constraint


def _merge(document, included, declarations, *, issues=None, inherited=None, owner="model"):
    result = _clone(dict(document))
    origins = {address: ElementOrigin('model', address, address, element.get('id'))
               for address, element in _ids(document)}
    targets = {}
    for entry, doc in zip(declarations, included, strict=True):
        offsets = {section: len(result.get(section, [])) for section in SECTIONS}
        for section in SECTIONS:
            result.setdefault(section, []).extend(_clone(doc.get(section, [])))
        for address, element in _ids(doc):
            match = re.match(r'^\$\.([a-z_]+)\[(\d+)\](.*)$', address)
            section, index, rest = match.groups()
            composed = f'$.{section}[{int(index) + offsets[section]}]{rest}'
            prior = inherited[entry['id']][address] if inherited is not None else None
            origins[composed] = ElementOrigin(
                prior.origin if prior else f"includes[{entry['id']}]", composed,
                prior.original_address if prior else address, element.get('id'))
        for i, ft in enumerate(doc.get('fact_types', [])):
            targets[ft['id']] = i + offsets['fact_types']
    result.setdefault('object_types', [])
    result.setdefault('fact_types', [])
    orphaned = []
    for i, attachment in enumerate(document.get('fact_type_constraints', [])):
        target = targets.get(attachment['fact_type'])
        if target is None:
            address = f'$.fact_type_constraints[{i}]'
            if issues is None:
                _refuse('unknown-target', address if owner == 'model' else f'{owner}:{address}')
            issues.append(ValidationIssue(path=address, message='include:unknown-target',
                                          rule_id='include:unknown-target'))
            for j, constraint in enumerate(attachment['constraints']):
                path = f'{address}.constraints[{j}]'
                origins[path] = ElementOrigin('model', path, path, constraint.get('id'))
                orphaned.append((path, constraint))
            continue
        constraints = result['fact_types'][target].setdefault('constraints', [])
        for j, constraint in enumerate(attachment['constraints']):
            address = f'$.fact_types[{target}].constraints[{len(constraints)}]'
            origins[address] = ElementOrigin('model', address,
                f'$.fact_type_constraints[{i}].constraints[{j}]', constraint.get('id'))
            constraints.append(_clone(constraint))
    seen = {}
    for address, element in chain(_ids(result), orphaned):
        identifier = element.get('id')
        if identifier is not None:
            if identifier in seen:
                prior = origins[seen[identifier]]
                current = origins[address]
                location = current.original_address
                if inherited is not None:
                    declaring = owner if current.origin == 'model' else current.origin
                    if declaring != 'model':
                        location = f'{declaring}:{location}'
                prior_owner = owner if prior.origin == 'model' else prior.origin
                current_owner = owner if current.origin == 'model' else current.origin
                _refuse('collision', location,
                        f'{prior_owner} and {current_owner}; {address.split("[")[0]}')
            seen[identifier] = address
    return result, tuple(origins.values())


def compose(document: object, *, descriptor: int, source: str | Path, historical=None, issues=None,
            root_path=None, root_inode=None):
    if isinstance(document, Mapping) and document.get('version') == 6:
        return _compose_tree(document, descriptor=descriptor, historical=historical, issues=issues,
                             root_path=root_path, root_inode=root_inode)
    declarations = parse_declarations(document)
    if historical is not None and (not isinstance(historical, Mapping)
                                  or set(historical) - {entry['id'] for entry in declarations}):
        _refuse('declaration')
    if structural := _structural(document):
        raise ModelValidationError(structural)
    for i, entry in enumerate(declarations):
        try:
            entry['path'].encode('utf-8')  # a path the filesystem cannot name is a path refusal
            _relative(entry['path'])
        except (ReferenceInputError, UnicodeError):
            _refuse('path', f'$.includes[{i}]')
    buffers, total = [], 0
    for i, entry in enumerate(declarations):
        path = entry['path']
        try:
            if historical is not None and entry['id'] in historical:
                if descriptor is not None:
                    historical_path_at(descriptor, path)
                raw = historical[entry['id']]
                if not isinstance(raw, bytes):
                    _refuse('declaration', f'$.includes[{i}]')
                if len(raw) > MAX_MODEL_BYTES:
                    _refuse('size', f'$.includes[{i}]')
            else:
                raw, _ = artifacts.read_regular_bounded_at(descriptor, path, max_bytes=MAX_MODEL_BYTES)
        except (OSError, artifacts.ArtifactError, ReferenceInputError) as error:
            # Exact legacy bounded-reader spellings; no exception class changes.
            growth = f'artifact {path} grew over the {MAX_MODEL_BYTES}-byte cap'
            oversize = re.escape(f'artifact {path} is ') + rf'\d+ bytes, over the {MAX_MODEL_BYTES}-byte cap'
            size = str(error) == growth or re.fullmatch(oversize, str(error))
            _refuse('size' if size else 'unreadable', f'$.includes[{i}]')
        total += len(raw)
        if total > 32 * 1024 * 1024:
            _refuse('size', f'$.includes[{i}]')
        buffers.append(raw)
    for i, (entry, raw) in enumerate(zip(declarations, buffers, strict=True)):
        if hashlib.sha256(raw).hexdigest() != entry['sha256']:
            _refuse('hash-mismatch', f'$.includes[{i}]')
    included = [parse_included(raw, include_id=entry['id'], path=entry['path'])
                for entry, raw in zip(declarations, buffers, strict=True)]
    forbidden = ('includes', 'reference_populations', 'operations',
                 'rejected_proposals', 'fact_type_constraints')
    for entry, doc in zip(declarations, included, strict=True):
        source_doc = doc.get('source')
        forbidden_key = next((key for key in forbidden if key in doc), None)
        if forbidden_key is not None:
            _refuse('forbidden-section', f'includes[{entry["id"]}]', forbidden_key)
        if isinstance(source_doc, Mapping) and source_doc.get('mode') == 'unattended':
            _refuse('forbidden-section', f'includes[{entry["id"]}]', 'unattended source')
    for entry, doc in zip(declarations, included, strict=True):
        included_issues = _structural(doc)
        if not included_issues:
            included_issues = [i for i in semantic_validate(doc) if i.severity == 'error']
        if doc.get('version') not in (1, 2, 3, 4) or included_issues:
            detail = f'{included_issues[0].rule_id} at {included_issues[0].path}' if included_issues else 'version'
            if included_issues:
                from gnd.model._authoring import default_hint
                detail += default_hint(included_issues[0].path, doc)
            _refuse('invalid-included-model', f'includes[{entry["id"]}]', detail)
    result, origins = _merge(document, included, declarations, issues=issues)
    metadata = tuple(IncludedFile(entry['id'], entry['path'], entry['sha256'],
                      doc['version'], doc.get('model_id'), _clone(doc.get('source')), raw)
                     for entry, doc, raw in zip(declarations, included, buffers, strict=True))
    return result, origins, metadata


def included_rows(document: Mapping, origins) -> frozenset[int]:
    """``id()`` of every element of DOCUMENT whose origin is an include (VG3).

    The one origin test of the unattended rules and of the span walk. It walks
    ``_ids(document)``, the walk ``_merge`` keys origins by, so no address is
    parsed. A constraint the root attaches to an included fact type has origin
    ``model``. Positional: it reads the composed document and a dump of it alike.
    """
    if not isinstance(document, Mapping):
        return frozenset()
    by_address = {entry.composed_address: entry.origin for entry in origins}
    try:
        return frozenset(id(element) for address, element in _ids(document)
                         if by_address.get(address, 'model') != 'model')
    except (AttributeError, TypeError):
        return frozenset()


def direct_declarations(pins):
    """Recover the outer document's declarations from either resolver format."""
    return [
        {'id': p.id_path[-1] if isinstance(p, NestedIncludedFile) else p.id,
         'path': p.declared_path if isinstance(p, NestedIncludedFile) else p.path,
         'sha256': p.sha256}
        for p in pins if not isinstance(p, NestedIncludedFile) or len(p.id_path) == 1
    ]


def include_attribution(model) -> list[dict[str, Any]]:
    """One row per include of MODEL: its id, sha256 and what its file declares (VG3, D5).

    Read from each included file's own document, which is what composition
    appends; counts only, never a value.
    """
    rows = []
    for included in getattr(model, '_included', ()) or ():
        doc = parse_included(included.raw, include_id=included.id, path=included.path)
        constraints = [constraint for _, constraint in _iter_constraints(doc)]
        if model.version == 6:
            constraints.extend(rule for attachment in doc.get('fact_type_constraints', [])
                               for rule in attachment['constraints'])
        fact_types = [row for row in doc.get('fact_types') or [] if isinstance(row, Mapping)]
        rows.append({
            'id': included.id, 'sha256': included.sha256,
            'object_type_count': len(doc.get('object_types') or []),
            'fact_type_count': len(fact_types),
            'sample_rows': sum(len(row.get('sample_population') or []) for row in fact_types),
            'constraints': len(constraints),
            'confirmed': sum(c.get('status') == 'confirmed' for c in constraints),
            'alethic': sum(c.get('modality') == 'alethic' for c in constraints),
            'explicit_or_user_supplied': sum(c.get('source') in ('explicit', 'user-supplied')
                                             for c in constraints),
            'deontic_notes': len(doc.get('deontic_notes') or []),
        })
    return rows


def remap_issues(issues, origins):
    addresses = {entry.composed_address: entry for entry in origins}
    # An issue may name an element by id: ``$.fact_types[id=X]`` or, since VG3,
    # ``$.object_types[id=X]`` (plan H17). The selector is matched as the whole
    # text the rules write for a declared element, never parsed, so an id holding
    # a newline or a bracket is still found (VG3 review r1, F2).
    selectors = {}
    for entry in origins:
        for section in ('$.fact_types', '$.object_types'):
            if re.fullmatch(re.escape(section) + r'\[\d+\]', entry.composed_address):
                selectors[f'{section}[id={entry.element_id}]'] = entry
    result = []
    for issue in issues:
        path = issue.path
        selector = max((text for text in selectors if path.startswith(text)), key=len, default=None)
        if selector is not None:
            path = selectors[selector].composed_address + path[len(selector):]
        candidates = re.findall(r'\$\.[a-z_]+\[\d+\](?:\.constraints\[\d+\])?', path)
        address = candidates[0] if candidates else ''
        entry = addresses.get(address)
        if entry is None and '.constraints[' in address:
            address = address.split('.constraints[')[0]
            entry = addresses.get(address)
        if entry is not None:
            if entry.origin == 'model' and entry.original_address == entry.composed_address:
                result.append(issue)
                continue
            prefix = '' if entry.origin == 'model' else entry.origin + ':'
            original = entry.original_address
            host = selectors[selector] if selector is not None else None
            if host is not None and entry.origin != 'model' and original.startswith(host.original_address):
                original = selector + original[len(host.original_address):]
            path = prefix + original + path[len(address):]
            issue = issue.model_copy(update={'path': path})
        result.append(issue)
    return result


def refuse_unsupported(route: str) -> NoReturn:
    _refuse('unsupported-route', detail=route)


def guard_document(document, route):
    """Refuse a parsed model whose includes or trace rules this route would drop."""
    from gnd.model._trace import refuse_trace_document

    refuse_trace_document(document)
    if declares_includes(document):
        refuse_unsupported(route)


def bytes_declare_includes(raw, *, source) -> bool:
    """True when RAW parses and declares includes or attachments.

    Bytes that do not parse are reported as declaring nothing, so the caller's
    ordinary include-free loader keeps its malformed-input refusal.
    """
    if not isinstance(raw, (bytes, bytearray)):
        return False
    try:
        doc = parse_model_document(raw, source=source)
    except (ModelLoadError, ModelValidationError, UnicodeError, ValueError, TypeError, RecursionError, YAMLError):
        return False
    return declares_includes(doc)


def guard_bytes(raw, *, source, route):
    if bytes_declare_includes(raw, source=source):
        refuse_unsupported(route)


def guard_path(path, route):
    try:
        with Path(path).open('rb') as handle:
            raw = handle.read(MAX_MODEL_BYTES + 1)
    except OSError:
        return  # Original route retains its missing/unreadable-input refusal.
    guard_bytes(raw, source=path, route=route)


@dataclass(frozen=True)
class CapturedFiles:
    """Authenticated transport indexed by digest or by published relative path."""
    files: Mapping
    by_digest: bool


@dataclass
class _Layer:
    ids: tuple[str, ...]
    path: Path
    document: dict
    children: list = field(default_factory=list)
    origins: dict = field(default_factory=dict)

    @property
    def key(self):
        return json.dumps(self.ids, ensure_ascii=True, separators=(',', ':'))

    @property
    def owner(self):
        return f'includes[{self.key}]' if self.ids else 'model'


def _compose_tree(document, *, descriptor, historical, issues, root_path, root_inode):
    root = _Layer((), Path(), document)
    pending = deque([root])
    layers = []
    pins = []
    seen_paths = {root_path: ()} if root_path is not None else {}
    if historical is None and root_path is not None and root_inode is None:
        # A rooted buffer may name an existing file or a virtual source.
        try:
            stat = artifacts.stat_leaf_at(descriptor, root_path.as_posix())
        except artifacts.ArtifactError:
            # The buffer's source is a diagnostic label. Only an observable
            # local file contributes an inode. Dependency reads remain strict.
            pass
        else:
            root_inode = (stat.st_dev, stat.st_ino)
    seen_inodes = {root_inode} if root_inode is not None else set()
    total = 0
    if historical is not None and not isinstance(historical, (Mapping, CapturedFiles)):
        _refuse('declaration')
    while pending:
        parent = pending.popleft()
        layers.append(parent)
        doc = parent.document
        try:
            entries = parse_declarations(doc) if declares_includes(doc) else []
        except ModelValidationError as error:
            if not parent.ids:
                raise
            _refuse('declaration', parent.owner, error.issues[0].path)
        if structural := _structural(doc):
            if not parent.ids:
                raise ModelValidationError(structural)
            _refuse('invalid-included-model', parent.owner, f'{structural[0].rule_id} at {structural[0].path}')
        if not entries:
            continue
        if len(parent.ids) >= 8 or len(pins) + len(entries) > 64:
            _refuse('size', parent.owner, 'include tree exceeds depth or edge limit')
        children = []
        for entry in entries:
            ids = (*parent.ids, entry['id'])
            child = _Layer(ids, parent.path.parent / entry['path'], {})
            try:
                entry['path'].encode('utf-8')
                _relative(entry['path'])
            except (ReferenceInputError, UnicodeError):
                _refuse('path', child.owner)
            children.append(child)
        buffers = []
        for entry, child in zip(entries, children, strict=True):
            cap = min(MAX_MODEL_BYTES, 32 * 1024 * 1024 - total)
            try:
                if historical is None:
                    raw, snapshot = artifacts.read_regular_bounded_at(descriptor, child.path.as_posix(), max_bytes=cap)
                    inode = (snapshot.device, snapshot.inode)
                else:
                    if descriptor is not None:
                        _historical_parts_at(descriptor, child.path.parts)
                    if isinstance(historical, CapturedFiles):
                        key = entry['sha256'] if historical.by_digest else child.path.as_posix()
                        raw = historical.files.get(key)
                    else:
                        raw = historical.get(child.key)
                    if not isinstance(raw, bytes):
                        _refuse('unresolved', child.owner, 'missing captured dependency')
                    if len(raw) > cap:
                        _refuse('size', child.owner)
                    inode = None
            except artifacts.ArtifactSizeError:
                _refuse('size', child.owner)
            except (artifacts.ArtifactError, ReferenceInputError, OSError):
                _refuse('unreadable', child.owner)
            total += len(raw)
            buffers.append((raw, inode))
        for child, entry, (raw, _) in zip(children, entries, buffers, strict=True):
            if hashlib.sha256(raw).hexdigest() != entry['sha256']:
                _refuse('hash-mismatch', child.owner)
        for child, entry, (raw, inode) in zip(children, entries, buffers, strict=True):
            if child.path in seen_paths:
                prior = seen_paths[child.path]
                reason = 'cycle' if child.ids[:len(prior)] == prior else 'shared-dependency'
                _refuse(reason, child.owner)
            if inode is not None and inode in seen_inodes:
                _refuse('shared-dependency', child.owner)
            seen_paths[child.path] = child.ids
            seen_inodes.add(inode)
            loaded = parse_included(raw, include_id=child.key, path=str(child.path))
            mode = loaded.get('source')
            forbidden = ('reference_populations', 'operations', 'rejected_proposals')
            if doc.get('version') == 5:
                forbidden += ('includes', 'fact_type_constraints')
            for name in forbidden:
                if name in loaded:
                    _refuse('forbidden-section', child.owner, name)
            if isinstance(mode, Mapping) and mode.get('mode') == 'unattended':
                _refuse('forbidden-section', child.owner, 'unattended source')
            if doc.get('version') == 5 and loaded.get('version') not in (1, 2, 3, 4):
                _refuse('invalid-included-model', child.owner, 'version')
            child.document = loaded
            pins.append(NestedIncludedFile(child.key, child.path.as_posix(), entry['sha256'],
                                     loaded.get('version'), loaded.get('model_id'), _clone(mode), raw,
                                     child.ids, entry['path']))
        parent.children = children
        pending.extend(children)
    if isinstance(historical, CapturedFiles):
        if historical.by_digest and set(historical.files) != {p.sha256 for p in pins}:
            _refuse('declaration', detail='unexpected captured digest')
    elif historical is not None and set(historical) != {pin.id for pin in pins}:
        _refuse('declaration', detail='unexpected captured dependency')
    for layer in reversed(layers):
        doc = layer.document
        if layer.children:
            entries = doc['includes']
            inherited = {entry['id']: ch.origins for entry, ch in zip(entries, layer.children, strict=True)}
            doc, origins = _merge(doc, [ch.document for ch in layer.children], entries,
                                  inherited=inherited, issues=issues if not layer.ids else None, owner=layer.owner)
        else:
            origins = [ElementOrigin('model', addr, addr, obj.get('id')) for addr, obj in _ids(doc)]
        if layer.ids:
            errors = [i for i in semantic_validate(doc) if i.severity == 'error']
            if errors:
                from gnd.model._authoring import default_hint
                issue = remap_issues(errors[:1], origins)[0]
                detail = f'{issue.rule_id} at {issue.path}' + default_hint(errors[0].path, doc)
                _refuse('invalid-included-model', layer.owner, detail)
        layer.document = doc
        layer.origins = {o.composed_address: ElementOrigin(
            layer.owner if o.origin == 'model' else o.origin, o.composed_address,
            o.original_address, o.element_id) for o in origins}
    return root.document, tuple(root.origins.values()), tuple(pins)
