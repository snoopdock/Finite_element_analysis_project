"""R3d.5 integration harness controls; installed execution extends F2b.3."""
import ast
import json
from pathlib import Path

import pytest

import oi10_r3d5_installed_probe as probe

ROOT=Path(__file__).resolve().parents[2]
REV="bcd8c3a6aae4ca2124458e681063a1265962b212"


@pytest.mark.parametrize("mode",probe.MODES)
@pytest.mark.parametrize("backend",probe.BACKENDS)
def test_source_lifecycle_control(mode,backend,tmp_path,record_testsuite_property):
    rows=[]
    for case in probe.CASES:
        anchor=probe.produce_one(tmp_path,mode,backend,case,REV)
        rows.append(probe.read_one(tmp_path,anchor,REV))
    assert len(rows)==len(probe.CASES)==6
    assert len(list(tmp_path.iterdir()))==6
    assert all(r["semantic"]["rule_triggered"] and r["semantic"]["actual_protected_finding"] for r in rows)
    assert all(r["semantic"]["no_currentness_or_execution"] for r in rows)
    record_testsuite_property("oi10_r3d5_source_"+mode+"_"+backend,json.dumps(rows,sort_keys=True))


def test_detached_harness_structure_and_scope():
    source=(ROOT/"tests/structural_organization/oi10_r3d5_installed_probe.py").read_bytes()
    parsed=ast.parse(source)
    imports=[n.module or "" for n in ast.walk(parsed) if isinstance(n,ast.ImportFrom)]
    imports += [a.name for n in ast.walk(parsed) if isinstance(n,ast.Import) for a in n.names]
    assert not any(n.startswith(("tests","test_","tools","oi10_")) for n in imports)
    attrs={n.attr for n in ast.walk(parsed) if isinstance(n,ast.Attribute)}
    assert {"create_verified","store_archive","load_archive","assess_envelope_requirements",
            "is_relative_to","isolated"} <= attrs
    assert len(probe.MODES)*len(probe.BACKENDS)*len(probe.CASES)==24
    packaging=(ROOT/"tests/structural_organization/test_f2b3_packaging_integrity.py").read_text()
    assert 'for writer, (root, anchors, production) in produced.items()' in packaging
    assert 'for reader, (python, copied, outside) in environments.items()' in packaging
    assert 'readbacks[writer, "direct"]["cases"] == readbacks[writer, "rebuilt"]["cases"]' in packaging
