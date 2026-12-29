# GCE.1 reproducible census protocol

Run **Native Environment Supplement** on the stage1/section-uuids branch in census mode. The job checks out the pinned baseline and extracts the single Python block below from the dispatcher revision. Both the document and the extracted program have pinned digests. Source code and measurement output are kept in separate directories. The existing 1,471-file Python population stays fixed.

## Experimental design

- Scan all tracked Python and stub files in the frozen tree. Verify Git blob identities and parse every file. Count syntactic calls by final name, including calls inside definitions and tests. Output path, one-based line, zero-based AST byte column, category and name. Aliases, dynamic dispatch and unrelated methods with the same name can introduce missed or false matches. Classify consumers manually before attributing cost.
- Use Python 3.12, hash seed 17 and a fresh process for each route. Each directed fixture has N nodes, N−2 consecutive IMPORTS edges and one isolated node. Node payloads include a nested Boolean. Cross N = 100 and 500 with depths 1, 4, 12 and 32. Varying N at fixed depth grows the unreached region while preserving the requested path. This chain cannot represent hub, cyclic or parallel-edge behaviour.
- Count construction, setup and one query separately using cProfile total calls, including recursion. Group by filename and function name. Exclude native enumeration generators because resumes inflate invocation counts. Do not equate copies with copied bytes or witness calls with completed full scans. Validate output order, source serialization, backend, native lookup count and parity metadata. Timing samples use three additional fresh services in the same process, excluding setup, profiling and subsequent validation. Record raw wall and process CPU nanoseconds and Linux process peak RSS in KiB. No ranking or timing gate applies to the pilot.
- The frozen source predates GCE.1. The NX2 module is the separately digest-checked patch applied outside the checkout. The NX2 route loads only that module via a finder. NetworkX and NX2 are two implementations of one library. Hosted validation adds igraph. Graph-tool and isolated SNAP require their own environments. No missing route receives runtime credit.
- The script records each completed route independently. A missing dependency, changed call budget, backend substitution or integrity error fails the job. Inspect the artifact even if it fails. The 600-second timeout per route guards the harness and does not replace full-repository qualification.

## Reproduction outside Actions

Use a clean Linux checkout at the BASE revision and install its requirements plus jsonschema 4.20 or later within major version 4. Save the Python block as probe.py outside the checkout. Set GCE_OUT to an absolute output directory and export PYTHONHASHSEED=17. From the checkout root run `python -B -c "$(cat /path/to/probe.py)" scan`, then replace scan with reference, networkx, scipy or igraph. For nx2 follow the temporary module procedure in the [workflow](../../../.github/workflows/oi10_r4c3_p6f5a_native_supplement.yml). Keep the checkout clean. The local subset uses inventory(rows, scope) on the file selection in the [report](../../audit-engine/AE-46-S1.63-GCE1-Cross-Engine-Census.md).

```python
"""GCE.1. Run from a clean, pinned source checkout with Python -B."""
import ast, cProfile, hashlib, importlib.util, json, os, platform, pstats
import resource, subprocess, sys, time
from collections import Counter
from pathlib import Path

BASE = "6f18339df9b7fc3c42d0612522ca21806f39d554"
TREE = "2e5a1c918b29e5511cbc20e74d1ce8f43e076e8e"
CANDIDATE = "86fb5409d538385950b1cc8611b82775de380aee6c4069643e55b60a421bb57d"
OUT = Path(os.environ["GCE_OUT"]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
def require(ok, detail):
    if not ok:
        raise RuntimeError(detail)
def save(name, value):
    path = OUT / (name + ".json")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")
    tmp.replace(path)
def git(*args):
    return subprocess.check_output(["git", *args]).decode().strip()

GROUPS = {
    "identity": "graph_fingerprint edge_fingerprint matches_witness capture_witness _assert_source_unchanged _assert_snapshot_unchanged",
    "projection": "make_projection _verify_projection iter_native_nodes iter_native_edges refresh_native_audit _ensure_audit _build_adjacency",
    "lookup": "get_node has_node iter_adjacent_edge_occurrences _candidate_edges incident GetNI get_out_edges get_in_edges",
    "materialization": "deepcopy to_dict tocsc tocsr _clone_validated_graph",
    "consumer": "walk analyze SemanticGraphAnalysisService GraphTraversalEngine SemanticGraph",
    "transport": "_request _stream _audit_nodes _audit_edges",
}
categories = {name:k for k,names in GROUPS.items() for name in names.split()}
def inventory(rows, scope):
    files, hits, counts = {}, [], Counter()
    for path, digest in sorted(rows.items()):
        raw = Path(path).read_bytes()
        require(hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == digest, path)
        tree = ast.parse(raw, filename=path)
        files[path] = digest
        for n in ast.walk(tree):
            if not isinstance(n, ast.Call):
                continue
            name = getattr(n.func, "attr", getattr(n.func, "id", None))
            if name in categories:
                counts[categories[name]] += 1
                hits.append([path,n.lineno,n.col_offset,categories[name],name])
    result = dict(scope=scope, files=len(files), matched_files=len({r[0] for r in hits}),
                  sites=len(hits), categories=dict(counts), source=BASE, tree=TREE)
    save("inventory",dict(result, blobs=files, locations=sorted(hits)))
    save("summary",result)
    print(result, flush=True)

def scan():
    require(git("rev-parse","HEAD")==BASE and git("rev-parse","HEAD^{tree}")==TREE, "wrong source")
    rows = {}
    for entry in git("ls-tree","-rz","HEAD").split("\0"):
        if entry:
            head, path = entry.split("\t",1)
            if path.endswith((".py",".pyi")):
                rows[path] = head.split()[2]
    require(len(rows)==1471, "Python population drift")
    inventory(rows,"full")

def run(route):
    # Every invocation has its own interpreter, graph instances and adapter.
    if route == "nx2":
        module = Path(os.environ["NX2_MODULE"]).resolve()
        require(hashlib.sha256(module.read_bytes()).hexdigest()==CANDIDATE,"candidate drift")
        class Finder:
            @staticmethod
            def find_spec(fullname,path=None,target=None):
                if fullname == "audit_engine.semantic_audit.graph.backend.networkx_traversal":
                    return importlib.util.spec_from_file_location(fullname, module)
        sys.meta_path.insert(0,Finder)
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery,QueryType
    from graph_engine.model.semantic_graph import SemanticGraph,SemanticNode,SemanticEdge
    backend = "networkx" if route=="nx2" else route
    if route=="nx2":
        from audit_engine.semantic_audit.graph.backend import networkx_traversal as nx
        require(Path(nx.__file__).samefile(module), "wrong module")
    def profile(fn,*args):
        prof = cProfile.Profile()
        result = prof.runcall(fn,*args)
        counts = Counter()
        for (f,_,name),(_,calls,*_) in pstats.Stats(prof).stats.items():
            if name in categories and name not in ("iter_native_edges","iter_native_nodes"):
                counts[Path(f).name+"."+name] += calls
        return result, dict(counts)
    def build(size):
        graph=SemanticGraph()
        for i in range(size):
            graph.add_node(SemanticNode(str(i),"Module",{"nested":[True]}))
        for i in range(size-2):
            graph.add_edge(SemanticEdge(str(i),str(i+1),"IMPORTS"))
        return graph
    results=[]
    for size in (100,500):
        graph,construction=profile(build,size)
        require(construction["semantic_graph.py.get_node"]==size+2*(size-2),"construction drift")
        for depth in (1,4,12,32):
            query=GraphQuery("bounded",QueryType.DEPENDENCY,("0",),dict(direction="outgoing",
                relation_types=("IMPORTS","DEPENDS_ON"),max_depth=depth,
                max_visited_nodes=500,max_traversal_steps=3000))
            def service():
                return SemanticGraphAnalysisService(graph,traversal_backend=backend,verify_backend_parity=True)
            engine,setup=profile(service)
            before=json.dumps(graph.to_dict(),sort_keys=True)
            result,calls=profile(engine.analyze,query)
            def validate(r):
                require(r.discovered_entities==tuple(str(i) for i in range(1,depth+1)), "unexpected reachability")
                require(r.metadata["computation_backend"]==("python_reference_traversal" if backend=="reference" else backend), "backend substitution")
                if backend!="reference":
                    require(r.metadata["backend_parity_status"]=="verified_against_reference_per_query","parity")
                    require(r.metadata["backend_native_query_metrics"]["native_adjacency_lookups"]==depth,"lookup count")
                require(json.dumps(graph.to_dict(),sort_keys=True)==before,"source drift")
            validate(result)
            expected={"reference":6,"networkx":20+2*depth,"nx2":20,"scipy":22,"igraph":22}[route]
            require(calls.get("snapshot_integrity.py.matches_witness")==expected,"witness count drift")
            timings=[]
            for _ in range(3):
                fresh=service()
                wall=time.perf_counter_ns()
                cpu=time.process_time_ns()
                check=fresh.analyze(query)
                timings.append([time.perf_counter_ns()-wall,time.process_time_ns()-cpu])
                validate(check)
            results.append(dict(nodes=size,edges=size-2,depth=depth,construction=construction,setup=setup,
                                query=calls,wall_cpu_ns=timings))
    import importlib.metadata as md
    save(route,dict(source=BASE,route=route,candidate=CANDIDATE if route=="nx2" else None,
         python=platform.python_version(),platform=platform.platform(),seed=os.environ.get("PYTHONHASHSEED"),
         library=md.version(backend) if backend!="reference" else None,
         process_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,rows=results))
    print(route,len(results),"cells passed",flush=True)

if __name__=="__main__":
    if sys.argv[1]=="scan":
        scan()
    else:
        run(sys.argv[1])
```
