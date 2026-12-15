"""Read-only subset import probe; no installed-package or whole-repository claim."""
import ast
import hashlib
import importlib
import json
from pathlib import Path
import sys

PINS = {
    'graph_engine/model/semantic_graph.py': 'b174b838bec42b8a34f721afc0b52ee8824dd975',
    'graph_engine/model/__init__.py': '9f038d871d3590d30b7256b08a5c5950ac70395f',
    'graph_engine/__init__.py': '9462e14249eed0335c20a576b7c509b716e1357a',
    'graph_engine/contracts/__init__.py': 'cfd8281b845894b17383d4507a151603903408f5',
    'graph_engine/queries/__init__.py': '8cf154edd8c782e3ee206121c912e77f29454864',
    'graph_engine/queries/results.py': '1f8999a867e9cafa2e61477866f356462d99a1b3',
    'graph_engine/algorithms/__init__.py': 'f25088e07463a7be41dea93fe39ce56ec49933a5',
    'audit_engine/__init__.py': '8b137891791fe96927ad78e64b0aad7bded08bdc',
    'audit_engine/semantic_audit/__init__.py': '8b137891791fe96927ad78e64b0aad7bded08bdc',
    'audit_engine/semantic_audit/core/semantic_graph.py': '6063ec2487423089c7e08af7b37ef72d6370f3ad',
}


def run(root):
    root = Path(root).resolve()
    hashes = {}
    for name, pin in PINS.items():
        data = (root / name).read_bytes()
        blob = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
        assert blob == pin, name
        hashes[name] = {'git_blob': blob, 'sha256': hashlib.sha256(data).hexdigest()}
        if name.startswith('graph_engine/'):
            for n in ast.walk(ast.parse(data)):
                imports = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ''] if isinstance(n, ast.ImportFrom) else []
                assert not any(i.split('.')[0] in {'audit_engine', 'research', 'docs'} for i in imports), name
    sys.path.insert(0, str(root))
    canonical = importlib.import_module('graph_engine.model.semantic_graph')
    importlib.import_module('graph_engine.contracts')
    importlib.import_module('graph_engine.algorithms')
    query = importlib.import_module('graph_engine.queries')
    assert not any(n == 'audit_engine' or n.startswith('audit_engine.') for n in sys.modules)
    legacy = importlib.import_module('audit_engine.semantic_audit.core.semantic_graph')
    for name in ('SemanticNode', 'SemanticEdge', 'SemanticGraph'):
        assert getattr(canonical, name) is getattr(legacy, name), name
    for name in ('graph_engine.model.semantic_graph', 'graph_engine.queries.results', 'audit_engine.semantic_audit.core.semantic_graph'):
        assert Path(sys.modules[name].__file__).resolve().is_relative_to(root)
    graph = legacy.SemanticGraph()
    graph.add_node(canonical.SemanticNode('a', 'fixture'))
    graph.add_node(canonical.SemanticNode('b', 'fixture'))
    graph.add_edge(canonical.SemanticEdge('a', 'b', 'r'))
    graph.add_edge(canonical.SemanticEdge('a', 'b', 'r'))
    graph.add_edge(canonical.SemanticEdge('a', 'a', 'r'))
    assert len(graph.edges) == 3 and graph.edges[0] == graph.edges[1] and graph.edges[0] is not graph.edges[1]
    assert graph.to_dict()['edges'][0] == graph.to_dict()['edges'][1]
    for action in (lambda: graph.add_node(canonical.SemanticNode('a', 'fixture')), lambda: graph.add_edge(canonical.SemanticEdge('a', 'missing', 'r'))):
        try:
            action()
        except ValueError:
            pass
        else:
            raise AssertionError('invalid graph mutation admitted')
    assert query.GraphQueryResult is sys.modules['graph_engine.queries.results'].GraphQueryResult
    assert query.GraphQueryResult('q', ('a',), ('r',)).to_dict() == {'query_id':'q','entities':['a'],'relationships':['r'],'provenance':{}}
    assert not any(n.split('.')[0] in {'networkx','igraph','graph_tool','snap','scipy'} for n in sys.modules)
    return {'python':sys.version.split()[0], 'source_records':hashes, 'checks':['10 source byte pins','neutral static imports','neutral imports do not load audit','3 exact legacy class identities','module paths bound to subset','parallel edges and self-loop retained','duplicate node rejected','dangling endpoint rejected','query export identity and projection','no eager native backend imports'], 'scope':'isolated source subset, not installed package', 'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


if __name__ == '__main__':
    print(json.dumps(run(sys.argv[1]), indent=2))
