# Share a research vocabulary across papers

Two papers in the same directory can use the same cluster model. Each paper pins the cluster. The cluster pins its research area, and the area pins the general bibliography. A paper can use `work_id` in its own facts without redeclaring it.

| File | Version | What it contributes |
|---|---|---|
| [General bibliography](cluster/area/vocabulary/general.orm.json) | 4 | A work identifier and the fact that one work cites another |
| [Research area](cluster/area/area.orm.json) | 5 | The venue where an inherited work appears |
| [Benchmark cluster](cluster/cluster.orm.json) | 6 | The benchmark an inherited work evaluates |
| [Paper](paper.orm.json) | 6 | The repository where an inherited work publishes its code |

## Run it

Use a checkout containing the v6 nested-includes implementation. A standalone 0.7.1 installation can report the same version as this checkout and still reject the first model. From the checkout, run the following command. It uses the checkout's installed GND CLI and copies the models to a temporary directory. It validates two paper roots with one shared subtree and a third paper with a separate byte-identical copy. It also exercises a stale pin, a bottom-up update and a refused projection. The original four files stay unchanged.

```sh
uv run python examples/layered-vocabularies/walkthrough.py
```

To inspect the record yourself, run these commands from the repository root. Use a fresh output directory each time. The CLI requires a physical path without symlinked ancestors, which is why the example uses `pwd -P`.

```sh
uv run gnd validate examples/layered-vocabularies/paper.orm.json
output=$(mktemp -d)
output=$(cd "$output" && pwd -P)
uv run gnd flatten examples/layered-vocabularies/paper.orm.json --out "$output/flat"
cat "$output/flat/paper.orm.flattening.json"
```

The `gnd-flattening/2` record contains three edges. For the citation fact, `id_path` is `["cluster", "area", "general"]`. Its `owner_sha256` is the SHA-256 of the exact bytes of the general bibliography. The repository fact has an empty id path and the paper’s digest. An edge's `declared_path` starts at the declaring file’s directory. Its `path` starts at the paper’s directory.

## Update a shared layer

The [walk-through](walkthrough.py) adds an edition name to the general vocabulary. At this point validating the paper exits 3 with `include:hash-mismatch`. Review the new declaration before accepting the change.

1. Compute the new general file's SHA-256. Replace the digest in the area's `general` entry.
2. Hash the updated area file. Replace the digest in the cluster's `area` entry.
3. Hash the updated cluster file. Replace the digest in each paper that should accept the revision. Validate each updated root. A paper that still pins the old digest refuses the changed shared cluster.
4. Keep old versions of the complete tree alongside any receipts you need to replay. A copy in another directory keeps working while its own files remain unchanged.

To calculate the first digest with the Python standard library, run this command from the example directory.

```sh
python -c 'from pathlib import Path; import hashlib; print(hashlib.sha256(Path("cluster/area/vocabulary/general.orm.json").read_bytes()).hexdigest())'
```

Use a copy of the complete subtree for papers in disjoint directories. Each declared path must descend from the file declaring it. Parent-directory references, shared-file diamonds within one paper and remote URLs are outside the format.

## Choose the authored input

To reuse an existing v5 area, pin its authored file and keep its original vocabulary in place. The example does this without changing the area's version. A v5 paper that needs nested dependencies should be saved as a separate v6 revision and validated before updating its callers.

Keep a flattened projection and its record together for extraction, verification or export. This example’s flat file contains an empty `rejected_proposals` section. Trying to import it as a vocabulary exits 3 with `include:forbidden-section`. Removing that key and pinning the edited file can produce an accepted vocabulary with different bytes and no original layer ownership. To preserve ownership, pin the authored layer with its descendants. If the outer root has reference populations, its reference paths still resolve relative to the authored root.

An unattended paper may import eligible reviewed vocabularies. Imported layers may not declare unattended mode, operations, reference populations or rejected proposals, including empty sections. Ordinary root-owned evolution edits are supported. A v6 evolution re-pin proposal refuses before writing. Use the manual update above for planned dependency changes.

See the [format and limits](../../src/gnd/skills/gnd-orm-core/references/representation-format.md#model-includes-version-6), [CLI reference](../../docs/reference/cli.md), and [growth guidance](../../docs/how-to/grow-a-model.md).
