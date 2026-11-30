"""Source-local entity identity and explicitly reviewed cross-source witnesses."""

from collections import defaultdict

from gnd.evolve.consolidation_inputs import digest
from gnd.evolve.cross_candidates import _player_schemas
from gnd.model_queries import ordered_declared_roles
from gnd.values import identity_key


class SourceIdentities:
    def __init__(self, bundle, pairs, groups, equivalents=()):
        self.witnesses = {}
        self.schemes = {}
        self.ancestors = {}
        self.key_shapes = {}
        self.records = {}
        self.parents = {}
        local_ids = {}
        spaces = defaultdict(set)
        compatible = {}
        target_domains = defaultdict(set)
        canonical = {}
        for group in equivalents:
            domain = min(group["members"])
            for alias in group["members"]:
                canonical[alias] = domain
                target_domains[alias].add(domain)
        for group in groups:
            proposal = group["evidence"]
            for entry in proposal["sources"]:
                for binding in entry["role_mappings"]:
                    if binding["disposition"] != "drop":
                        target = proposal["players"][binding["target"]]
                        target_domains[binding["player"]].add(canonical.get(target, target))
        typed = defaultdict(set)
        for source in bundle.sources:
            objects, _ = source.index.sorted_vocabulary()
            _player_schemas(source, objects, self.ancestors, self.schemes, lambda *_: None)
        for alias, (owner, value) in self.schemes.items():
            reference = bundle.declarations[owner]["reference"]
            key_type = bundle.declarations[value]
            self.key_shapes[alias] = (
                {k: v for k, v in reference.items() if k != "value_type"},
                {k: key_type.get(k) for k in ("primitive", "scale", "precision", "components")},
            )
        for source in bundle.sources:
            for fact in source.index.iter_fact_types_shared():
                roles = ordered_declared_roles(fact)
                for i, row in enumerate(source.samples(fact)):
                    for role in roles:
                        name, player = role["role_name"], role["object_type"]
                        if source.index.kind(player) != "entity":
                            continue
                        player_alias = source.aliases[player]
                        scheme = self.schemes.get(player_alias)
                        if scheme is None:
                            raise ValueError(
                                "cannot establish an entity reference scheme for publication"
                            )
                        owner, _ = scheme
                        raw = row[name]
                        typed_source_key = source.sha256, owner, identity_key(raw)
                        key = local_ids.setdefault(
                            typed_source_key, digest([source.sha256, owner, raw])
                        )
                        compatible[key] = self.key_shapes[player_alias]
                        spaces[key].add(owner)
                        for ancestor in self.ancestors[player_alias]:
                            spaces[key].update(target_domains[ancestor])
                        self.parents[key] = key
                        self.records[key] = {
                            "origin": source.sha256,
                            "scheme": owner,
                            "source_value": raw,
                        }
                        self.witnesses[source.sha256, source.aliases[fact["id"]], i, name] = key
                        typed[identity_key(raw)].add(key)
        neighbors = defaultdict(set)
        for pair in pairs:
            if (
                not isinstance(pair, dict)
                or set(pair) != {"left", "right", "rationale"}
                or not isinstance(pair["rationale"], str)
                or not pair["rationale"].strip()
            ):
                raise ValueError("identity pair requires two witnesses and an explicit rationale")
            left, right = [self.witness(endpoint) for endpoint in (pair["left"], pair["right"])]
            lrec, rrec = self.records[left], self.records[right]
            if lrec["origin"] == rrec["origin"] or identity_key(
                lrec["source_value"]
            ) != identity_key(rrec["source_value"]):
                raise ValueError(
                    "identity witnesses require compatible exact keys in different sources"
                )
            if compatible[left] != compatible[right] or not spaces[left].intersection(
                spaces[right]
            ):
                raise ValueError(
                    "identity witnesses require compatible keys in a reviewed common player domain"
                )
            if right in neighbors[left]:
                raise ValueError("repeated reviewed identity pair")
            neighbors[left].add(right)
            neighbors[right].add(left)
        visited = set()
        for left in sorted(neighbors):
            if left in visited:
                continue
            component = {left, *neighbors[left]}
            if any(neighbors[node] != component - {node} for node in component):
                raise ValueError("cannot infer transitive identity from adjacent decisions")
            for node in component:
                self.parents[node] = min(component)
            visited.update(component)
        for keys in typed.values():
            owners = {}
            for key in sorted(keys):
                representative = self.parents[key]
                record = self.records[key]
                for domain in sorted(spaces[key]):
                    other = owners.setdefault(domain, representative)
                    if other != representative:
                        origins = sorted((record["origin"], self.records[other]["origin"]))
                        raise ValueError(
                            f"equal typed keys in target scheme {domain} require explicit identity approval from {origins}"
                        )
                record["target_value"] = record["source_value"]
                record["identity_group"] = representative

    def witness(self, endpoint):
        if (
            not isinstance(endpoint, dict)
            or set(endpoint) != {"origin", "fact", "row", "role"}
            or type(endpoint["row"]) is not int
            or not all(isinstance(endpoint[k], str) for k in ("origin", "fact", "role"))
        ):
            raise ValueError("invalid identity occurrence witness")
        key = self.witnesses.get(
            (endpoint["origin"], endpoint["fact"], endpoint["row"], endpoint["role"])
        )
        if key is None:
            raise ValueError("identity decision names no source entity occurrence")
        return key

    def translate(self, source, fact_alias, row, role, value):
        key = self.witnesses.get((source.sha256, fact_alias, row, role))
        if key is None:
            return value, None
        return self.records[key]["target_value"], key
