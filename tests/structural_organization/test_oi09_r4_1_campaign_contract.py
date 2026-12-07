"""Central source-side contract for the separate installed qualification."""
import ast
from pathlib import Path

import yaml

ROOT=Path(__file__).resolve().parents[2]


def test_installed_campaign_is_explicit_and_detached():
    path=ROOT/".github/workflows/oi09_r4_1_installed_production.yml"
    workflow=yaml.safe_load(path.read_text())
    trigger=workflow.get("on",workflow.get(True))
    assert set(trigger)=={"workflow_dispatch"}
    assert trigger["workflow_dispatch"]["inputs"]["expected_sha"]["required"] is True
    job=workflow["jobs"]["installed"]
    assert job["strategy"]["matrix"]["backend"]==["reference","networkx"]
    assert job["strategy"]["fail-fast"] is False
    steps=job["steps"]
    checkout=next(s for s in steps if s.get("uses","").startswith("actions/checkout@"))
    assert checkout["with"]["ref"]=="stage1/section-uuids" and checkout["with"]["persist-credentials"] is False
    body="\n".join(s.get("run","") for s in steps)
    for marker in ('[[ "$SOURCE_SHA" == "$EXPECTED_SHA" ]]','python -m pip wheel --no-deps',
                   'python -m venv','cd "$AE46_R4_WORK"','unset PYTHONPATH','-I -m pytest',
                   '--import-mode=importlib','pip install --report','pip check','len(cases)==14',
                   'len(props)==14','cmp "$GITHUB_WORKSPACE/tools/qualify_oi09_r4_1_installed.py"'):
        assert marker in body,marker
    assert "-e ." not in body and "pip install -e" not in body
    assert any(s.get("if")=="always()" and s.get("uses","").startswith("actions/upload-artifact@") for s in steps)


def test_probe_imports_actual_product_and_no_test_candidate():
    path=ROOT/"tools/qualify_oi09_r4_1_installed.py"
    tree=ast.parse(path.read_text())
    imports=[n.module or "" for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
    imports += [a.name for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names]
    assert not any(n.startswith(("tests","test_","tools")) for n in imports)
    required={"audit_engine.semantic_audit.graph.analysis","audit_engine.semantic_audit.evolution",
              "audit_engine.semantic_audit.rules","audit_engine.semantic_audit.verification"}
    assert required<=set(imports)
    names={n.name for n in tree.body if isinstance(n,ast.FunctionDef)}
    assert {"test_installed_capture_replay","test_installed_chain_archive","test_installed_import_origins_and_bytes",
            "test_installed_alias_distinct_attempts","test_installed_unapproved_and_corrupted_capture",
            "test_installed_optional_native_remains_refused"}<=names
