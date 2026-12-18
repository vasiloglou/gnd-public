# Offline replay

Use a fresh folder containing these scripts and model.orm.json. The following inputs are public. Keep the two projects in separate environments. No live model or airline requests are needed.

1. Place TrustedAgents/Soteria commit 63fa3b383c8a13d1124f055dc51f052ec7ef7ab4 in sot/. Place AD1024/tau2-bench commit 11f4d1d976c01212b2e3255eab6e3acd007e5143 under tau/. Only its src/ and data/tau2/domains/airline/ plus the results file are used. Copy tau/data/tau2/results/final/gpt-4.1-2025-04-14_airline_default_gpt-4.1-2025-04-14_4trials.json to official.json (Git blob f4847076cbf6e509098d22fbf26ff26a7f2b4603).
2. Use Python 3.12 for .venv. Install ./sot with the versions in deps.txt, omitting the soteria==0.1.0 line in favor of that checkout. The file records versions, not a cryptographic lock. run.sh sets the τ² source and data paths. Use a separate Python environment with GND from vasiloglou/gnd-public b6a9f8817d73c5357795917ce5cc964c14c7130a (Python 3.14 in this run). Set GND_PYTHON to its interpreter.

Run from this folder after setting GND_PYTHON and preparing the two environments. This writes fresh copies of the reports. The recorded source data is not bundled.
```sh
.venv/bin/python prepare.py
.venv/bin/python build.py
export GND_PYTHON
sh run.sh
.venv/bin/python report.py
export PYTHON_DOTENV_DISABLED=1 TAU2_DATA_DIR=$PWD/tau/data PYTHONPATH=$PWD/tau/src LITELLM_LOCAL_MODEL_COST_MAP=True
.venv/bin/python probe.py
```

steps.csv and coverage.csv are the frozen prior replay inputs. cases.json contains the exact field replacements and source simulation and call IDs. cases.csv compares decisions, reasons and expected targets. rules.csv is the complete rule matrix. targets.csv separates targeted hits from incidental hits. missing-key.csv records the independent Z3 probe. findings.md explains the results. Use fresh copies of the files when rerunning. The tests do not invoke live tools.
