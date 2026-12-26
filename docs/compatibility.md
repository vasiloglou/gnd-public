# Compatibility and version policy

Distribution `get-nick-done`, import and CLI `gnd` remain stable. Versions
0.1.0, 0.2.0, 0.3.0, 0.4.0, 0.5.0, 0.6.0, 0.7.0 and 0.7.1 are published (0.7.1
on 2026-12-02). Version 0.7.2 is a GitHub tag only and is not published on the
package index. Version 0.7.3 is a GitHub tag only and is not published on the
package index. Version 0.7.4 is a GitHub tag only and is not published on the
package index. Version 0.7.5 is a GitHub tag only and is not published on the
package index. Version 0.7.6 is a GitHub tag only and is not published on the
package index. Version 0.7.7 is a GitHub tag only and is not published on the
package index. Version 0.7.8 is a GitHub tag only and is not published on the
package index. For the next version, confirm service ownership and that the
version is still free before candidate freeze and again before any upload.
Milestone numbers are not package versions. Version 0.8.0 is prepared and not published.

Preserve documented schemas, exit bands and deterministic behavior unless an
explicit reviewed compatibility decision says otherwise. Record breaking changes
and migration instructions in release notes. Do not overwrite released files;
corrections receive new version/artifact identities. Base dependencies remain
separate from optional synth/provider/native requirements. Python >=3.11 metadata
does not assert every interpreter/platform has been tested.

[Rules over several steps](reference/trace-compatibility.md) says how each tool
treats operations and rules it does not know, and how to upgrade and roll back
when that support arrives.
