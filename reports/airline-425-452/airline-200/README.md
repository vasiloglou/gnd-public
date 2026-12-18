# Offline replay

Use a fresh folder containing these scripts and model.orm.json. The following inputs are public. Keep the two projects in separate environments. No live model or airline requests are needed.

1. Place TrustedAgents/Soteria commit 63fa3b383c8a13d1124f055dc51f052ec7ef7ab4 in sot/. Place AD1024/tau2-bench commit 11f4d1d976c01212b2e3255eab6e3acd007e5143 under tau/. Only its src/ and data/tau2/domains/airline/ plus the results file are used. Copy tau/data/tau2/results/final/gpt-4.1-2025-04-14_airline_default_gpt-4.1-2025-04-14_4trials.json to official.json (Git blob f4847076cbf6e509098d22fbf26ff26a7f2b4603).
2. Use Python 3.12 for .venv. Install ./sot with the versions in deps.txt, omitting the soteria==0.1.0 line in favor of that checkout. The file records versions, not a cryptographic lock. batch.sh sets the τ² source and data paths. Use a separate Python environment with GND from vasiloglou/gnd-public b6a9f8817d73c5357795917ce5cc964c14c7130a (Python 3.14 in this run). Set GND_PYTHON to its interpreter.

Run from this folder after setting GND_PYTHON and preparing the two environments. This writes fresh copies of the reports. The recorded source data is not bundled.

```sh
.venv/bin/python prepare.py
"$GND_PYTHON" gnd_replay.py
sh batch.sh
.venv/bin/python compare.py
"$GND_PYTHON" current_call.py
.venv/bin/python analysis.py
export PYTHON_DOTENV_DISABLED=1 TAU2_DATA_DIR=$PWD/tau/data PYTHONPATH=$PWD/tau/src LITELLM_LOCAL_MODEL_COST_MAP=True
.venv/bin/python retry.py
```

Read findings.md first. steps.csv lists each proposal. rules.csv has 29 rows per call. five.csv focuses on status and certificates. coverage.csv counts action-indexed hits, blocks and first failures within each trace. discrepancies.csv contains 143 whole-history versus proposal differences plus four current-only differences. Four additional cancellations in steps.csv have prior_only_rules but also fail another rule on the current attempt. All times are represented by call order. Rule names and signed-off source inputs remain trace-specific; no live tools execute.

The GND adapter uses normalized reservation and profile snapshots, ordered flight keys, cents and a pending status marker for pre-call checks. Soteria inputs were restored to the pinned classes, including mapping the legacy name field to full_name. All inputs and outputs round-tripped. The five additional prose constraints from the earlier experiment were excluded. The probe only needs the 281 proposals with some failure because narrowing a universal guard to one occurrence cannot introduce a new violation. The diagnostic uses the original witness definitions. retry.py removes blocked calls while keeping later recorded results fixed, not simulating a new agent run.
