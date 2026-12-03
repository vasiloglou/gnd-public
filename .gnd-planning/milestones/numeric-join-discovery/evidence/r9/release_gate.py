"""Custodian-owned release records. Discovery workers never open this database."""
import hashlib
import itertools
import json
import secrets
import sqlite3
from pathlib import Path
from contextlib import closing, contextmanager

LIMITS = {"seconds": 30, "mib": 512}
FEATURES = ("unique-fee", "confounded", "no-fee", "distinguishable", "equivalent",
            "conflict", "implied", "unreachable", "nonnumeric", "redacted")
REFUSALS = ("constant-target", "conflicting-projection", "insufficient-support", "constant-predictors")
IDENTITIES = {"policy", "distribution", "runtimes", "generator", "oracle", "grader", "contract"}
STAGES = ("discovery", "replay")


def canonical(value):
    return json.dumps(value, allow_nan=False, ensure_ascii=False, separators=(",", ":"),
                      sort_keys=True).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def is_digest(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def roster():
    cases = {}
    for width in (2, 4, 8, 12):
        for count in (100, 1000, 10000):
            cases[f"descriptive-grid-{width}-{count}-0"] = "numeric"
        group, counts = ("narrow", (100, 1000)) if width <= 4 else ("wide", (1000, 10000))
        for count, shape, i in itertools.product(counts, ("fit", "inconsistent"), range(10)):
            cases[f"{group}-{shape}-{width}-{count}-{i}"] = "numeric"
    for shape, width, count in (("S1", 8, 1000), ("S2", 12, 1000), ("C1", 12, 10000), ("C2", 12, 10000)):
        for i in range(10):
            cases[f"decision-{shape}-{width}-{count}-{i}"] = "numeric"
    cases.update(("refusal-" + reason, "refusal") for reason in REFUSALS)
    cases.update(("feature-" + name, "feature") for name in FEATURES)
    return cases


@contextmanager
def transaction(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        yield db


def initialize(path, *, approvals, exposed_seeds, exposed_inputs):
    """The custodian imports the prior exposure inventory when establishing the registry."""
    if not approvals.is_dir():
        raise ValueError("missing custodian approval directory")
    seeds = {str(seed) for seed in exposed_seeds}
    inputs = set(exposed_inputs)
    if not all(map(is_digest, inputs)):
        raise ValueError("invalid exposure inventory")
    with path.open("xb"):
        pass
    with transaction(path) as db:
        db.executescript("""
          CREATE TABLE identity (id TEXT PRIMARY KEY, approvals TEXT NOT NULL);
          CREATE TABLE freezes (id TEXT PRIMARY KEY, identity BLOB NOT NULL, predecessor TEXT NOT NULL);
          CREATE TABLE packets (freeze TEXT PRIMARY KEY, digest TEXT UNIQUE, content BLOB);
          CREATE TABLE used (kind TEXT, value TEXT, PRIMARY KEY(kind,value));
          CREATE TABLE runs (packet TEXT PRIMARY KEY, signature TEXT NOT NULL);
          CREATE TABLE records (packet TEXT, lane TEXT, case_id TEXT, stage TEXT, raw BLOB,
                                PRIMARY KEY(packet,lane,case_id,stage));
          CREATE TABLE seals (packet TEXT, lane TEXT, grade BLOB, PRIMARY KEY(packet,lane));
          CREATE TABLE failed (policy TEXT PRIMARY KEY);
        """)
        db.execute("INSERT INTO identity VALUES (?,?)", (secrets.token_hex(32), str(approvals.resolve())))
        db.executemany("INSERT INTO used VALUES ('seed',?)", ((v,) for v in seeds))
        db.executemany("INSERT INTO used VALUES ('input',?)", ((v,) for v in inputs))


def _history(db):
    prior = []
    for key, in db.execute("SELECT packet FROM runs ORDER BY rowid"):
        lanes = dict(db.execute("SELECT lane,grade FROM seals WHERE packet=?", (key,)))
        blind = json.loads(lanes.get("NJ3", "null"))
        if blind is None or (blind["decision"] == "pass" and "NJ4" not in lanes):
            raise ValueError("seal the outstanding collection before starting a new attempt")
        prior.append([key, {lane: json.loads(grade) for lane, grade in lanes.items()}])
    return digest(prior)


def freeze(path, identities):
    if set(identities) != IDENTITIES or not all(map(is_digest, identities.values())):
        raise ValueError("missing or invalid freeze identity")
    with transaction(path) as db:
        receipt = secrets.token_hex(32)
        db.execute("INSERT INTO freezes VALUES (?,?,?)", (receipt, canonical(identities), _history(db)))
        return receipt


def _one(db, sql, args, error):
    row = db.execute(sql, args).fetchone()
    if row is None:
        raise ValueError(error)
    return row[0]


def draw(path, receipt, materialize):
    """Select seeds inside the transaction, then have the independent custodian certify cases.

    materialize(id, kind, evaluation_seed, replay_seed) stores the custody artifacts and
    returns the digests of training bytes, replay bytes and expected semantic observations.
    A failed draw consumes seeds already exposed to the materializer.
    """
    with transaction(path) as db:
        identities = json.loads(_one(db, "SELECT identity FROM freezes WHERE id=?", (receipt,), "missing freeze"))
        _check_predecessor(db, receipt)
        db.execute("INSERT INTO packets(freeze) VALUES (?)", (receipt,))
        registry = db.execute("SELECT id FROM identity").fetchone()[0]
        assignments = []
        for case, kind in roster().items():
            seeds = [secrets.randbits(63) for _ in STAGES]
            db.executemany("INSERT INTO used VALUES ('seed',?)", ((str(s),) for s in seeds))
            assignments.append((case, kind, *seeds))
    rows = {}
    for case, kind, training, replay in assignments:
        hashes = materialize(case, kind, training, replay)
        if set(hashes) != {"input", "replay", "certificate"} or not all(map(is_digest, hashes.values())):
            raise ValueError("invalid case identities")
        with transaction(path) as db:
            db.executemany("INSERT INTO used VALUES ('input',?)", ((hashes[k],) for k in ("input", "replay")))
        rows[case] = {"kind": kind, "seeds": [training, replay], **hashes}
    packet = {"schema": "nj-r9.1", "registry": registry, "freeze": receipt,
              "identities": identities, "limits": LIMITS, "cases": rows}
    with transaction(path) as db:
        db.execute("UPDATE packets SET digest=?, content=? WHERE freeze=?",
                   (digest(packet), canonical(packet), receipt))
    return packet


def _check_predecessor(db, receipt):
    predecessor = _one(db, "SELECT predecessor FROM freezes WHERE id=?", (receipt,), "missing freeze")
    if predecessor != _history(db):
        raise ValueError("new freeze and draw required after a prior attempt")


def reserve(path, packet, *, signed_digest, installed):
    """signed_digest is the exact digest from the independently retained owner approval."""
    key = digest(packet)
    if key != signed_digest or installed != packet["identities"]:
        raise ValueError("signature or frozen executable mismatch")
    with transaction(path) as db:
        registered = _one(db, "SELECT content FROM packets WHERE digest=?", (key,), "unregistered draw")
        if registered != canonical(packet):
            raise ValueError("packet differs from registered draw")
        if db.execute("SELECT 1 FROM runs WHERE packet=?", (key,)).fetchone():
            raise ValueError("packet already reserved")
        _check_predecessor(db, packet["freeze"])
        directory = Path(db.execute("SELECT approvals FROM identity").fetchone()[0])
        with (directory / (key + ".json")).open("rb") as stream:
            approval = json.loads(stream.read(8192))
            if stream.read(1):
                raise ValueError("oversized approval")
        if (approval.get("manifest_sha256") != key or approval.get("decision") != "approved"
                or approval.get("registry") != packet["registry"] or not approval.get("owner_record")):
            raise ValueError("missing matching owner approval")
        db.execute("INSERT INTO runs VALUES (?,?)", (key, canonical(approval)))
    return key


def _packet(db, key, lane):
    if lane not in ("NJ3", "NJ4"):
        raise ValueError("unknown collection lane")
    raw = _one(db, "SELECT content FROM packets JOIN runs ON runs.packet=packets.digest WHERE digest=?",
               (key,), "unreserved packet")
    if lane == "NJ4":
        grade = _one(db, "SELECT grade FROM seals WHERE packet=? AND lane='NJ3'", (key,), "NJ3 unsealed")
        if json.loads(grade)["decision"] != "pass":
            raise ValueError("NJ3 gate did not pass")
    return json.loads(raw)


def _unsealed(db, key, lane):
    if db.execute("SELECT 1 FROM seals WHERE packet=? AND lane=?", (key, lane)).fetchone():
        raise ValueError("collection already sealed")


def observe(path, key, lane, case, stage, record):
    """Append original supervisor and worker output once, including stops and empty outputs."""
    with transaction(path) as db:
        packet = _packet(db, key, lane)
        _unsealed(db, key, lane)
        if case not in packet["cases"] or stage not in STAGES:
            raise ValueError("unscheduled observation")
        if stage == "replay":
            _one(db, "SELECT raw FROM records WHERE packet=? AND lane=? AND case_id=? AND stage='discovery'",
                 (key, lane, case), "discovery must be sealed before replay")
        db.execute("INSERT INTO records VALUES (?,?,?,?,?)", (key, lane, case, stage, canonical(record)))


def _compare(case, stage, wanted, raw, input_hash, issues):
    label = f"{case}/{stage}"
    if not isinstance(raw, dict) or raw.get("input") != input_hash:
        issues["incomplete"].append(label + "/evidence")
        return
    if raw.get("supervisor") != "normal" or type(raw.get("exit")) is not int or raw["exit"] != 0:
        issues["incomplete"].append(label + "/completion")
        return
    actual = raw.get("semantic")
    if not isinstance(actual, dict):
        issues["incomplete"].append(label + "/result")
        return
    if stage == "discovery" and actual.get("status") == "incomplete":
        issues["incomplete"].append(label + "/search")
        wanted = {k: v for k, v in wanted.items() if k in actual and k not in {"status", "coefficients", "rules"}}
        actual = {k: actual[k] for k in wanted}
    for field in wanted.keys() | actual.keys():
        if field not in actual:
            issues["fail"].append(f"{label}/{field}")
        elif field not in wanted or canonical(actual[field]) != canonical(wanted[field]):
            issues["fail"].append(f"{label}/{field}")


def certificate_complete(case, kind, cert):
    if not isinstance(cert, dict) or set(cert) != set(STAGES):
        return False
    discovery, replay = cert["discovery"], cert["replay"]
    if not isinstance(discovery, dict) or not isinstance(replay, dict):
        return False
    if kind == "feature":
        # NJ2's independent oracle supplies the feature-specific semantic payloads.
        return (discovery.get("case") == case and replay.get("case") == case
                and all(isinstance(stage.get("outcomes"), dict) and stage["outcomes"]
                        for stage in (discovery, replay)))
    if kind == "refusal":
        return (discovery == {"status": "refused", "reason": case.removeprefix("refusal-"), "rules": []}
                and replay == {"checks": []})
    required = {"status", "direct", "coefficients", "support", "coordinates", "references", "rules"}
    if set(discovery) != required or set(replay) != {"checks"}:
        return False
    rules = discovery["rules"]
    if (discovery["status"] not in ("fit", "no-fit") or (discovery["coefficients"] is None)
            != (discovery["status"] == "no-fit") or type(discovery["support"]) is not int
            or discovery["support"] < 3 or not isinstance(rules, list)
            or not isinstance(discovery["references"], list)
            or len(discovery["references"]) != min(256, discovery["support"])
            or not isinstance(replay["checks"], list)):
        return False
    # Every actual rule needs all three independent replay populations.
    expected = {(label, canonical(rule)) for rule in rules for label in ("valid", "low", "high")}
    observed = set()
    for check in replay["checks"]:
        if not isinstance(check, dict) or set(check) != {"population", "rule", "verdict", "binding_count", "offending_keys"}:
            return False
        if (check["verdict"] not in ("pass", "warning") or check["binding_count"] != 4
                or not isinstance(check["offending_keys"], list)
                or bool(check["offending_keys"]) != (check["verdict"] == "warning")):
            return False
        observed.add((check["population"], canonical(check["rule"])))
    return observed == expected and len(observed) == len(replay["checks"])


def _grade(db, key, lane, packet, certificates):
    issues = {"fail": [], "incomplete": []}
    rows = {(case, stage): json.loads(raw) for case, stage, raw in db.execute(
        "SELECT case_id,stage,raw FROM records WHERE packet=? AND lane=?", (key, lane))}
    for case, expected in packet["cases"].items():
        cert = certificates.get(case)
        if (not isinstance(cert, dict) or digest(cert) != expected["certificate"]
                or not certificate_complete(case, expected["kind"], cert)):
            issues["incomplete"].append(case + "/certificate")
            continue
        for stage in STAGES:
            _compare(case, stage, cert[stage], rows.get((case, stage)),
                     expected["input" if stage == "discovery" else "replay"], issues)
            if lane == "NJ4":
                blind = json.loads(_one(db, "SELECT raw FROM records WHERE packet=? AND lane='NJ3' AND case_id=? AND stage=?",
                                        (key, case, stage), "missing blind observation"))
                _compare(case, stage, blind["semantic"], rows.get((case, stage)),
                         expected["input" if stage == "discovery" else "replay"], issues)
    decision = "fail" if issues["fail"] else "incomplete" if issues["incomplete"] else "pass"
    return {"decision": decision, "numeric": sum(c["kind"] != "feature" for c in packet["cases"].values()),
            "features": sum(c["kind"] == "feature" for c in packet["cases"].values()),
            **{k: sorted(set(v)) for k, v in issues.items()}}


def seal(path, key, lane, certificates, *, installed):
    with transaction(path) as db:
        packet = _packet(db, key, lane)
        _unsealed(db, key, lane)
        if installed != packet["identities"]:
            raise ValueError("frozen identities changed")
        grade = _grade(db, key, lane, packet, certificates)
        policy = installed["policy"]
        if grade["fail"]:
            db.execute("INSERT OR IGNORE INTO failed VALUES (?)", (policy,))
        if db.execute("SELECT 1 FROM failed WHERE policy=?", (policy,)).fetchone():
            grade["decision"] = "fail"
        db.execute("INSERT INTO seals VALUES (?,?,?)", (key, lane, canonical(grade)))
        return grade


def audit(path, key, lane, certificates, *, installed):
    with transaction(path) as db:
        packet = _packet(db, key, lane)
        stored = json.loads(_one(db, "SELECT grade FROM seals WHERE packet=? AND lane=?", (key, lane), "unsealed"))
        if installed != packet["identities"]:
            raise ValueError("audit requires the frozen identities")
        grade = _grade(db, key, lane, packet, certificates)
        if any(grade[k] != stored[k] for k in ("fail", "incomplete")):
            raise ValueError("audit does not reproduce original grade")
        return stored
