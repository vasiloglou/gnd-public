# Private Soufflé derivation bridge

The phase 1 bridge runs a complete, covered structured model through the existing
Soufflé exporter. It is not registered as a public backend. The reserved
`backend="souffle"` name remains unavailable unless a caller explicitly injects
`SouffleAdapter` for a controlled run.

The bridge retains the exact validated model and population bytes from a prepared
snapshot. It renders the standard program and facts, writes them to a private
exclusive bundle, and verifies the full bundle before execution. A request for a
strict subset of structured heads is refused. Execution verifies the bundle again,
checks the Soufflé 2.5, 64 bit tool identity, and decodes every selected relation
through the existing token registry. The private path rejects duplicate rows
before normalization, extra or missing outputs, unknown tokens and wrong roles.
It returns typed rows to the common result validator. It makes no proof or
constraint verdict; assurance remains `none`.

The existing export limits remain in force. The bridge also refuses work whose
conservative join, count and recursive round bound exceeds 100,000 intermediate
rows. It checks 100,000 returned cells and 8 MiB encoded output before returning
a private payload; the shared result boundary checks them again. The prepared API defaults to 1,000 returned rows per request. Native
execution uses the five second request budget with a shorter worker allowance
for cleanup. Private bundle directories are removed on both success and failure.

The default smoke test uses an installed `souffle` on `PATH` when available and
otherwise uses a fixed protocol tool, so default CI has no native dependency.
The `derivation_oracle` selection requires the actual Soufflé 2.5 64 bit tool and
fails if it is absent. It compares native rows with independent literal answers.
This bridge covers the whole-model path only; selective projection and public
qualification belong to phase 2.
