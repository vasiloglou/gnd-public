"""Authenticate separate ORM roots and their lossless union transport before discovery."""

import base64
import binascii
import json
import stat
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from gnd import input_policy
from gnd.artifacts import (
    DEFAULT_MAX_TOTAL_BYTES,
    ArtifactError,
    ArtifactSizeError,
    canonical_json_bytes,
    is_sha256_hex,
    read_regular_bounded,
    sha256_hex,
    stat_leaf_at,
)
from gnd.documents import Model, NestedIncludedFile
from gnd.evolve.nominations import _digest as digest
from gnd.evolve.population_check import _sample_identity
from gnd.model import (
    _composed_view,
    _load_model_at,
    bind_population,
    load_model_bytes,
    parse_model_document,
)
from gnd.model._includes import CapturedFiles, declares_includes, parse_declarations
from gnd.model._paths import _relative, retained_root
from gnd.model._unattended import _is_int
from gnd.model_index import ModelIndex
from gnd.model_queries import ordered_declared_roles, reference_fact_ids
from gnd.population import load_population_bytes

FORMAT = "gnd-consolidation-union"


def _read(root, name, limit, *, label="source or logical bundle"):
    try:
        return read_regular_bounded(root, name, max_bytes=limit)[0]
    except ArtifactSizeError as error:
        raise ValueError(f"consolidation {label} exceeds byte limit") from error
    except ArtifactError as error:
        if isinstance(error.__cause__, FileNotFoundError):
            raise error.__cause__ from error
        raise


def _require_files(entries):
    """Check the named file set before spending a per-source or bundle budget."""
    for directory, name in sorted(entries):
        with retained_root(directory) as fd:
            try:
                observed = stat_leaf_at(fd, name)
            except ArtifactError as error:
                if isinstance(error.__cause__, FileNotFoundError):
                    raise error.__cause__ from error
                raise
        if not stat.S_ISREG(observed.st_mode):
            raise ArtifactError("consolidation input must be a regular file")


class TransportSizeError(ValueError):
    """A single input exceeds even the union transport ceiling."""


def envelope_at(path):
    """Called after the ordinary ORM reader refuses a single input."""
    path = Path(path).absolute()
    try:
        raw = _read(path.parent, path.name, input_policy.MAX_BYTES_CEILING, label="envelope transport")
    except ValueError as error:
        if not isinstance(error.__cause__, ArtifactSizeError):
            raise
        raise TransportSizeError(str(error)) from error
    try:
        value = input_policy.loads(raw, max_bytes=input_policy.MAX_BYTES_CEILING)
    except (UnicodeError, ValueError):
        return None
    if isinstance(value, dict) and value.get("format") == FORMAT:
        return UnionTransport(value, len(raw), sha256_hex(raw))
    return None


@dataclass
class UnionTransport:
    envelope: dict
    size: int
    sha256: str


def _metadata_size(value):
    encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    total = 1  # the canonical encoder terminates each document with LF
    for part in encoder.iterencode(value):
        if len(part) > input_policy.MAX_BYTES - total:
            raise ValueError("union metadata exceeds byte limit")
        total += len(part.encode("utf-8"))
        if total > input_policy.MAX_BYTES:
            raise ValueError("union metadata exceeds byte limit")
    return total


@dataclass
class Source:
    sha256: str
    model: Model
    aliases: dict[str, str]
    attached_constraints: list

    @cached_property
    def index(self):
        return ModelIndex.for_model(self.model)

    @cached_property
    def authored_addresses(self):
        return {o.composed_address for o in self.model._provenance if o.origin == "model"}

    def owns(self, address):
        return not self.model._included or address in self.authored_addresses

    @cached_property
    def reference_owners(self):
        return {fact: entry for entry in self.model.reference_populations for fact in reference_fact_ids(entry)}

    @cached_property
    def population(self):
        facts = {}
        for fact in self.index.iter_fact_types_shared():
            if "sample_population" in fact:
                # ORM samples may repeat a tuple at two locations. Validate
                # the relation once and retain every original occurrence below.
                rows = {_sample_identity(row): row for row in fact["sample_population"]}
                facts[fact["id"]] = list(rows.values())
        header = {"model": "source.orm.yaml", "source": "tool-output", "covers": sorted(facts)}
        if self.model.model_id is not None:
            header["model_id"] = self.model.model_id
        raw = canonical_json_bytes({"population": header, "facts": facts}, exact_numbers=True)
        population = load_population_bytes(raw, source="source.population.json", model=self.model)
        if self.model.reference_populations:
            return bind_population(self.model, population, references=self.model._references).combined
        return population

    def samples(self, fact):
        if fact["id"] in self.reference_owners:
            return self.population.facts.get(fact["id"], [])
        return fact.get("sample_population") or []


@dataclass
class Bundle:
    sources: list[Source]
    table: dict
    declarations: dict
    pins: list[str]
    preparation: dict
    seed_sources: dict[str, Source]

    @property
    def identity(self):
        return {"roots": [s.sha256 for s in self.sources], "pins": self.pins,
                "origin_sha256": digest(self.table)}


def _transport(envelope, directory):
    if (not isinstance(envelope, dict) or envelope.get("format") != FORMAT or set(envelope) != {"version", "format", "roots", "pins", "origin_table"}
            or type(envelope["version"]) is not int or envelope["version"] != 2
            or not isinstance(envelope["origin_table"], dict)):
        raise ValueError("invalid consolidation union envelope")
    descriptors = {}
    metadata = {"format": FORMAT, "version": 2, "origin_table": envelope["origin_table"]}
    for kind in ("roots", "pins"):
        entries = envelope[kind]
        if not isinstance(entries, list) or (kind == "roots" and len(entries) < 2):
            raise ValueError("a consolidation union requires multiple roots and a pin inventory")
        descriptors[kind] = {}
        for entry in entries:
            if (not isinstance(entry, dict) or not is_sha256_hex(entry.get("sha256"))
                    or set(entry) not in ({"sha256", "path"}, {"sha256", "base64"})):
                raise ValueError("invalid union source descriptor")
            identity = entry["sha256"]
            if identity in descriptors[kind]:
                raise ValueError("repeated union source digest")
            if "path" in entry:
                _relative(entry["path"])
            descriptors[kind][identity] = entry
        metadata[kind] = [{"sha256": identity} for identity in sorted(descriptors[kind])]
    _metadata_size(metadata)

    _require_files((directory, entry["path"]) for entries in descriptors.values()
                   for entry in entries.values() if "path" in entry)
    sources = {"roots": {}, "pins": {}}
    remaining = DEFAULT_MAX_TOTAL_BYTES
    for kind, entries in descriptors.items():
        for identity, entry in sorted(entries.items()):
            limit = min(input_policy.MAX_BYTES, remaining)
            if "path" in entry:
                name = entry["path"]
                raw = _read(directory, name, limit)
                location = directory / name
            else:
                encoded = entry["base64"]
                if not isinstance(encoded, str) or len(encoded) > 4 * ((limit + 2) // 3):
                    raise ValueError("inline payload exceeds logical byte limit")
                try:
                    raw = base64.b64decode(encoded, validate=True)
                except (ValueError, binascii.Error) as error:
                    raise ValueError("invalid inline base64") from error
                if len(raw) > limit or base64.b64encode(raw).decode("ascii") != encoded:
                    raise ValueError("invalid inline source size or encoding")
                location = directory / (identity + ".orm")
            if sha256_hex(raw) != identity:
                raise ValueError("union source digest mismatch")
            remaining -= len(raw)
            sources[kind][identity] = (location, raw)
    return sources["roots"], {k: v[1] for k, v in sources["pins"].items()}


def _seed_model(pin, pins):
    if not isinstance(pin, NestedIncludedFile):
        return load_model_bytes(pin.raw, source=pin.path)
    descendants = {p.id_path[len(pin.id_path):]: p.raw for p in pins
                   if p.id_path[:len(pin.id_path)] == pin.id_path and p.id_path != pin.id_path}
    if not descendants:
        return load_model_bytes(pin.raw, source=pin.path)
    history = {(ids[0] if pin.version == 5 else json.dumps(ids, separators=(',', ':'))): raw
               for ids, raw in descendants.items()}
    # The enclosing resolver has authenticated and confined this complete
    # subtree. Reopen its immutable bytes without consulting live files.
    return _load_model_at(pin.raw, source=pin.path, descriptor=None, historical=history)


def load_bundle(paths, envelope=None):
    paths = sorted(Path(p).absolute() for p in paths)
    if envelope is not None and len(paths) != 1:
        raise ValueError("a union envelope is a single input")
    transport_size = None
    if isinstance(envelope, UnionTransport):
        transport_size = envelope.size
        envelope = envelope.envelope
    roots = {}
    supplied = None
    if envelope is None:
        _require_files((p.parent, p.name) for p in paths)
        remaining = DEFAULT_MAX_TOTAL_BYTES
        for p in paths:
            raw = _read(p.parent, p.name, min(remaining, input_policy.MAX_BYTES))
            identity = sha256_hex(raw)
            if identity in roots:
                raise ValueError("repeated source root digest")
            roots[identity] = (p, raw)
            remaining -= len(raw)
    else:
        roots, supplied = _transport(envelope, paths[0].parent)
    if len(roots) < 2:
        raise ValueError("multiple distinct roots are required")
    sources = []
    seed_sources = {}
    pins = {}
    sources_bytes = sum(len(raw) for _, raw in roots.values())
    common = None
    lookup = {}
    origins = {}
    occurrences = []
    roles = []
    table_bytes = 0

    def account(row):
        nonlocal table_bytes
        table_bytes += len(canonical_json_bytes(row))
        if table_bytes > input_policy.MAX_BYTES:
            raise ValueError("origin metadata exceeds byte limit")
        return row

    for identity, (path, raw) in sorted(roots.items()):
        doc = parse_model_document(raw, source=path)
        includes = parse_declarations(doc) if declares_includes(doc) else []
        declared_digests = {entry["sha256"] for entry in includes}
        if doc.get("version") != 6 and (common is not None and common[0] != declared_digests
                                       or supplied is not None and set(supplied) != declared_digests):
            raise ValueError("source roots have incompatible pinned includes")
        if supplied is None or not includes:
            history = None
        elif doc.get("version") == 6:
            history = CapturedFiles(supplied, by_digest=True)
        else:
            history = {e["id"]: supplied[e["sha256"]] for e in includes}
        model = _composed_view(raw, source=path, root=path.parent, historical=history)
        pin_set = {p.sha256 for p in model._included}
        signature = (declared_digests, pin_set)
        if common is None:
            common = signature
        if common != signature or supplied is not None and set(supplied) != pin_set:
            raise ValueError("source roots have incompatible pinned includes")
        for pin in model._included:
            if pin.sha256 not in pins:
                sources_bytes += len(pin.raw)
                pins[pin.sha256] = pin.sha256
                seed_model = _seed_model(pin, model._included)
                seed_sources[pin.sha256] = Source(pin.sha256, seed_model, {}, [])
        if sources_bytes > DEFAULT_MAX_TOTAL_BYTES:
            raise ValueError("logical union exceeds byte limit")
        owners = {f"includes[{p.id}]": p.sha256 for p in model._included}
        if any(r.origin != "model" and r.origin not in owners for r in model._provenance):
            raise ValueError("unrecognized declaration ownership")
        ownership = {r.element_id: owners[r.origin] for r in model._provenance if r.origin in owners}
        aliases = {}
        source = Source(identity, model, aliases, doc.get("fact_type_constraints", []))
        sources.append(source)
        # Validate every local population before emitting its origin or a correspondence.
        _ = source.population
        object_rows, fact_rows = source.index.sorted_vocabulary()
        for kind, rows in (("object", object_rows), ("fact", fact_rows)):
            for local, declaration in rows:
                owner = ownership.get(local, identity)
                coordinate = owner, kind, local
                alias = "gnd_" + digest(coordinate)
                aliases[local] = alias
                if owner in seed_sources:
                    seed_sources[owner].aliases[local] = alias
                if alias in origins and origins[alias] != coordinate:
                    raise ValueError("ambiguous declaration alias")
                if alias not in origins:
                    account({"origin": owner, "kind": kind, "local_id": local, "alias": alias})
                    origins[alias] = coordinate
                    lookup[alias] = declaration
                    if kind == "fact":
                        roles.extend(account({"origin": owner, "fact": local, "position": i, "role": r["role_name"]})
                                     for i, r in enumerate(ordered_declared_roles(declaration)))
                if kind == "fact":
                    locators = {}
                    provenance = declaration.get("provenance") or {}
                    for entry in provenance.get("sample_spans") or ():
                        if not isinstance(entry, dict) or not _is_int(entry.get("row")) or not isinstance(entry.get("span"), dict):
                            raise ValueError("invalid source sample locator")
                        locators.setdefault(entry["row"], []).append(entry["span"])
                    samples = source.samples(declaration)
                    reference = source.reference_owners.get(local)
                    reference_origin = {"reference_id": reference["id"], "reference_sha256": reference["sha256"]} if reference else {}
                    if any(i < 0 or i >= len(samples) for i in locators):
                        raise ValueError("sample locator has no source row")
                    for i in range(len(samples)):
                        for j, span in enumerate(locators.get(i, [None])):
                            occurrences.append(account({"origin": identity, "fact": local, "row": i,
                                                "span_index": j, "span": span, **reference_origin}))
    table = {
        "declarations": [{"origin": o, "kind": k, "local_id": i, "alias": a}
                         for a, (o, k, i) in sorted(origins.items(), key=lambda item: item[1])],
        "roles": sorted(roles, key=lambda r: (r["origin"], r["fact"], r["position"])),
        "occurrences": sorted(occurrences, key=lambda r: (r["origin"], r["fact"], r["row"], r["span_index"])),
    }
    metadata = {"format": FORMAT, "version": 2, "origin_table": table,
                "roots": [{"sha256": key} for key in sorted(roots)],
                "pins": [{"sha256": key} for key in sorted(pins)]}
    metadata_size = _metadata_size(metadata)
    if envelope is not None and canonical_json_bytes(envelope["origin_table"]) != canonical_json_bytes(table):
        raise ValueError("supplied origin table differs from verified declarations, roles or occurrences")
    for seed in seed_sources.values():
        for rows in seed.index.sorted_vocabulary():
            for local, declaration in rows:
                if local in seed.aliases:
                    lookup[seed.aliases[local]] = declaration
        # Rule references may cross from an intermediate to its imports.
        for root in sources:
            if any(p.sha256 == seed.sha256 for p in root.model._included):
                for rows in seed.index.sorted_vocabulary():
                    for local, _ in rows:
                        seed.aliases.setdefault(local, root.aliases[local])
                break
    preparation = {"logical_bytes": sources_bytes, "metadata_bytes": metadata_size,
                   "transport_bytes": sources_bytes if transport_size is None else transport_size}
    return Bundle(sources, table, lookup, sorted(pins), preparation, seed_sources)
