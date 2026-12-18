set -eu
export PYTHON_DOTENV_DISABLED=1 TAU2_DATA_DIR=$PWD/tau/data PYTHONPATH=$PWD/tau/src LITELLM_LOCAL_MODEL_COST_MAP=True OPENBLAS_NUM_THREADS=1
"$GND_PYTHON" run_gnd.py >glog 2>&1 &
for i in 0 1 2 3; do
    .venv/bin/python run_sg.py "$i" 4 >"out-$i" 2>"err-$i" &
done
wait
wc -l *.jsonl
