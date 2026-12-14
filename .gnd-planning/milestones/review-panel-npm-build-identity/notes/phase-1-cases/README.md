# Offline observations for phase 1

Use [inputs.json](inputs.json) to exercise the two CLI modes independently.
Each case starts with five npm-owned executables under a temporary package
root except when `native_kimi` replaces the Kimi source. All packages
initially report `1.0.0` from inventory, executable and
registry unless a row overrides them. Qwen starts on its configured route
unless `route_active` is false. Use temporary settings and stub all processes.

Each row supplies the target reviewer, inventory string, literal executable
banner and advertised version. `peer_latest` changes the advertised Codex
version. Use the existing harness roster to resolve names and packages.

Simulate a successful npm command by changing only the requested packages'
inventory and banner to the advertised token. With `install_effect` set to
`unchanged`, leave the versions as they were even when the command exits 0.
`registry_after` changes the target advertisement only on the second snapshot
of apply. Simulate route selection independently from npm.

For `fail-after-first`, change the first requested package, then simulate a
nonzero npm exit before touching the second. For `fail-after-pin`, use a
temporary native Kimi path and stub both its banner and the release endpoint
at `1.0.0`. Use inert bytes with a matching digest for the installer probe
and verification. Simulate failure when the native installer is invoked.
Never execute the bytes.

Record both exits, JSON, ordered installer calls including every argument,
route actions and fresh inventory reads. Keep the observations independent
of the answer key. No process may contact a registry, start an installer
or change user settings.
