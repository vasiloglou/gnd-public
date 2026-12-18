# Offline replay

Use a fresh folder containing these scripts and model.orm.json. The following inputs are public. Keep the two projects in separate environments. No live model or airline requests are needed.

1. Place TrustedAgents/Soteria commit 63fa3b383c8a13d1124f055dc51f052ec7ef7ab4 in sot/. Place AD1024/tau2-bench commit 11f4d1d976c01212b2e3255eab6e3acd007e5143 under tau/. Only its src/ and data/tau2/domains/airline/ plus the results file are used. Copy tau/data/tau2/results/final/gpt-4.1-2025-04-14_airline_default_gpt-4.1-2025-04-14_4trials.json to official.json (Git blob f4847076cbf6e509098d22fbf26ff26a7f2b4603).
2. Use Python 3.12 for .venv. Install ./sot with the versions in deps.txt, omitting the soteria==0.1.0 line in favor of that checkout. The file records versions, not a cryptographic lock. srun sets the τ² source and data paths. Use a separate Python environment with GND from vasiloglou/gnd-public b6a9f8817d73c5357795917ce5cc964c14c7130a (Python 3.14 in this run). Set GND_PYTHON to its interpreter.
3. Run the following in order. Generated output files will be replaced.

```sh
.venv/bin/python more.py
sh srun
"$GND_PYTHON" gnd_replay.py
.venv/bin/python compare.py
```

A complete run prints 82 2378 8. more.py selects full simulations by exact call sequence and restores output type tags. The replay uses one-based step positions, canonical ordered flight-number lists and integer cents. The recorded hours value is required to be within a microsecond of an integer second. GND evaluates only the projection required by the model. The raw sample file and temporary last population are excluded from this distribution.

steps.csv and steps.md give one row per recorded event. rules.csv provides all rule IDs at each prefix, the GND pre/post verdicts, SpecGuard's pre-call index membership and its all-rule failure indicator. guard.jsonl contains the original diagnostic text with zero-based step numbers and profiling counts. gnd.jsonl contains pre and post verdict maps. The profile uses Python call events only. The comparison fails if the two lists of violations differ, if type restoration changes data, or if trace constraint evaluation logs a diagnostic.
