# Supplemental runtime verification

These runs followed the fifth panel. They address the launch identity question on the same source revision without changing the original ledgers or extending their provenance. The panel did not see the reruns. No repair to the work estimator or process supervisor was made.

On beast-3 the supervisor checked the [source manifest](../../../evidence/phase-2/sources.sha256) before and after the runs. The first executable on PATH was the retained Soufflé binary. The driver used that exact path. The supervisor verified SHA-256 and version immediately before and after each run and checked the output digest on transfer. Only the absolute executable path was normalized to its basename in the linked reports. The runtime was Soufflé 2.5 with 64-bit words.

The medians are sums of the twelve single-head times per repetition. They exclude setup and cannot establish an acceleration claim.

| Scale | Matched | Unsupported | Resource refusals | Paired repeats | Python median (s) | Soufflé median (s) |
|---|---:|---:|---:|---:|---:|---:|
| [small](runtime-small.json) | 129 | 69 | 2 | 5 | 0.089 | 5.076 |
| [large](runtime-large.json) | 129 | 69 | 2 | 3 | 0.102 | 18.497 |

- small portable SHA-256 e60eea324bcf23dbc2aa1b65a1d8792f18b88ac0901b43d1a00feaf8158173ec
- large portable SHA-256 646a2ae8dd03fc024b37d648f94c24ca741cb3cc6e055a28dc33b56551a82a5e

## Commands and recorded checks

```sh
export PATH="$PWD:$PATH"
for scale in small large
do
  shasum -a 256 souffle
  ./souffle --version
  .venv/bin/python -m tools.measure_souffle_derivations --scale "$scale" --out "r5-runtime/$scale.json"
  shasum -a 256 souffle
  ./souffle --version
done
```

```text
small
Thu Dec 17 05:12:55 UTC 2026
souffle: OK
0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c  souffle
----------------------------------------------------------------------------
Version: 2.5
Word size: 64 bits
Options enabled: ffi ncurses sqlite zlib
{"complete": true, "fit": 129, "refused": 71, "output": "r5-runtime/small.json"}
Thu Dec 17 05:14:54 UTC 2026
souffle: OK
0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c  souffle
----------------------------------------------------------------------------
Version: 2.5
Word size: 64 bits
Options enabled: ffi ncurses sqlite zlib
08700a47d4c628fa7ad7adc75554745504f8a95cce39e7a5c8991551b2476c24  r5-runtime/small.json
large
Thu Dec 17 05:14:54 UTC 2026
souffle: OK
0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c  souffle
----------------------------------------------------------------------------
Version: 2.5
Word size: 64 bits
Options enabled: ffi ncurses sqlite zlib
{"complete": true, "fit": 129, "refused": 71, "output": "r5-runtime/large.json"}
Thu Dec 17 05:24:59 UTC 2026
souffle: OK
0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c  souffle
----------------------------------------------------------------------------
Version: 2.5
Word size: 64 bits
Options enabled: ffi ncurses sqlite zlib
747b8c2df2c0c713653abdc1562b17f426b0676a162f22771fdf385cf60a216b  r5-runtime/large.json
```
