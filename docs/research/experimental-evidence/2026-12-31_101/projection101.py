"""Change only the second native occurrence on the path into a real walk."""
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
import json
import sys

sys.path[:0] = [str(Path.cwd()),str(Path.cwd()/'tests/structural_organization')]
import test_f2k5b_occurrence_observation as obs

CASES = {'nested':([0],[False]), 'numeric':(1,1.0), 'signed':(0.0,-0.0),
         'key':({0:'a'},{False:'a'})}


def run(backend, field, case_name, reverse):
    case,graph = obs.alias_graph()
    expected,wrong = CASES[case_name]
    if reverse:
        expected,wrong = wrong,expected
    assert expected == wrong
    getattr(graph.edges[0],field)['s101'] = expected
    engine = obs.make_engine(backend,graph)
    original = engine.adapter.iter_adjacent_edge_occurrences
    baseline = obs.call(engine,case)
    assert baseline.examined_edges == 2
    outcomes = []
    for fault in (False,True):
        reached = []
        def changed(node,direction):
            rows = list(original(node,direction))
            if node == 'a':
                assert not reached
                reached.extend(r.occurrence_id for r in rows)
                assert reached == [0,1]
                old = getattr(rows[1],field)
                value = dict(old,s101=wrong if fault else expected)
                assert old == value
                rows[1] = replace(rows[1],**{field:value})
            return iter(rows) if backend=='networkx' else tuple(rows)
        with patch.object(engine.adapter,'iter_adjacent_edge_occurrences',changed):
            try:
                result = obs.call(engine,case)
            except obs.projection_error(backend) as exc:
                assert fault
                message = str(exc)
                assert message == ('networkx_projection_semantic_payload_mismatch' if backend=='networkx'
                                   else 'scipy_native_edge_occurrence_semantic_mismatch')
            else:
                assert not fault and result == baseline
                message = 'clean'
        assert reached == [0,1] and engine.adapter.iter_adjacent_edge_occurrences == original
        assert obs.call(engine,case) == baseline
        outcomes.append([reached,message,'restored'])
    return [backend,field,case_name,reverse,outcomes]


if __name__ == '__main__':
    assert __debug__
    output = Path(sys.argv[1])
    results = []
    for backend in ('networkx','scipy'):
        for field in ('attributes','metadata'):
            for name in CASES:
                for reverse in (False,True):
                    results.append(run(backend,field,name,reverse))
                    output.write_text(json.dumps(results))
    print(len(results),'paired checks')
