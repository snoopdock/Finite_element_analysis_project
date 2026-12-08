#!/usr/bin/env bash
set -euo pipefail
python -m pip wheel --no-deps --wheel-dir "$AE46_R4_WORK/wheel" "$GITHUB_WORKSPACE" | tee "$AE46_R4_REPORT/build.log"
shopt -s nullglob
wheels=("$AE46_R4_WORK"/wheel/*.whl)
[[ "${#wheels[@]}" == 1 ]]
WHEEL="${wheels[0]}"
cp "$WHEEL" "$AE46_R4_REPORT/"
if [[ "$AE46_R4_BACKEND" == graph-tool ]]; then
  python -m venv --system-site-packages "$AE46_R4_WORK/venv"
else
  python -m venv "$AE46_R4_WORK/venv"
fi
PY="$AE46_R4_WORK/venv/bin/python"
extras=dev
if [[ "$AE46_R4_BACKEND" == networkx ]]; then extras=dev,graph-core; fi
cd "$AE46_R4_WORK"
"$PY" -m pip install --report "$AE46_R4_REPORT/installation.json" "$WHEEL[$extras]" | tee "$AE46_R4_REPORT/install.log"
"$PY" -m pip check | tee "$AE46_R4_REPORT/pip-check.txt"
"$PY" -m pip freeze --all > "$AE46_R4_REPORT/pip-freeze.txt"
"$PY" -m pip --version > "$AE46_R4_REPORT/pip-version.txt"
"$PY" --version > "$AE46_R4_REPORT/python-version.txt"
"$PY" - "$WHEEL" <<'PYTHON'
import hashlib,json,os,pathlib,subprocess,sys
root=os.environ["AE46_R4_CHECKOUT"]
raw=subprocess.check_output(["git","-C",root,"ls-tree","-r","-z","HEAD"])
blobs={}
for entry in raw.split(b"\0"):
    if not entry:
        continue
    meta,path=entry.split(b"\t",1)
    mode,kind,oid=meta.decode().split()
    path=path.decode()
    if kind=="blob" and path.endswith(".py") and path.startswith(("audit_engine/","graph_engine/")):
        blobs[path]=oid
report=pathlib.Path(os.environ["AE46_R4_REPORT"])
wheel=pathlib.Path(sys.argv[1])
manifest={"commit":os.environ["AE46_SOURCE_SHA"],"tree":(report/"tree.txt").read_text().strip(),
          "backend":os.environ["AE46_R4_BACKEND"],"wheel":wheel.name,
          "wheel_sha256":hashlib.sha256(wheel.read_bytes()).hexdigest(),"blobs":blobs}
(report/"source.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
PYTHON
cp "$GITHUB_WORKSPACE/tools/qualify_oi09_r4_1_installed.py" "$AE46_R4_WORK/test_installed.py"
cmp "$GITHUB_WORKSPACE/tools/qualify_oi09_r4_1_installed.py" "$AE46_R4_WORK/test_installed.py"
printf '[pytest]\n' > "$AE46_R4_WORK/pytest.ini"
set -euo pipefail
cd "$AE46_R4_WORK"
unset PYTHONPATH
"$AE46_R4_WORK/venv/bin/python" -I -m pytest -c pytest.ini --import-mode=importlib -q -ra --junitxml="$AE46_R4_REPORT/targeted.xml" test_installed.py | tee "$AE46_R4_REPORT/targeted.log"
