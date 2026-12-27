"""F2k.6C.2 — current U reached mutation conformance and staged migration.

Positive computations use committed production. Negative controls compile
only named changed methods from pinned production source. No altered trust
registration, substitute traversal, or rewrite of independent predicates.
"""
import ast
from contextlib import ExitStack
import difflib
import hashlib
from pathlib import Path
from types import FunctionType
from unittest.mock import patch

import pytest

import test_f2k6c1_current_conformance as prior
import test_f2k6b2e_production_u as production

ROOT, w, k, spec = prior.ROOT, prior.w, prior.k, prior.spec
BASE = "3a4683c587aea02da406189d0b975d101a726d0b"
REPORT = "95e75f1a7ad482c13766efb1370621e96824774a2171bb2337ef8adefbd9f55b"
RESTORED = [
    [
        "tests/structural_organization/test_f2e4_edge_projection.py",
        "04cfb7fe5bda05b5fa1fb52f0ae36e2be4e6b565",
        5
    ],
    [
        "tests/structural_organization/test_f2f3_witness_qualification.py",
        "3e8c812b7bcb84064785a3d2794198439170b65f",
        122
    ],
    [
        "tests/structural_organization/test_f2f4_extraction_boundary.py",
        "1111b2d5adf21de715cf00d0ff521d2ae4b491fb",
        5
    ],
    [
        "tests/structural_organization/test_f2g1_analyzer_binding.py",
        "72f630022f5db58cd48673df971182c644592ee2",
        8
    ],
    [
        "tests/structural_organization/test_f2g3_detached_binding.py",
        "c2f956554efc666dd196a417b6541dc787eb9943",
        29
    ],
    [
        "tests/structural_organization/test_f2g3_r2_verification_boundary.py",
        "17c32daa8d5c7ce47fc6776fc20bc07d87b7ef08",
        18
    ],
    [
        "tests/structural_organization/test_f2g3_r3_evidence_bundle.py",
        "fa05d5897f6e473b2f9e4dc81f69aa7a2f30039b",
        32
    ],
    [
        "tests/structural_organization/test_f2g3_r4_independent_qualification.py",
        "752842feb0f0bd8377261ba2c4348a3733fac30c",
        41
    ],
    [
        "tests/structural_organization/test_f2g4_integration_boundary.py",
        "8349f80d3628b309edcff54898ced948cab543e5",
        7
    ],
    [
        "tests/structural_organization/test_f2h1_public_operation_boundary.py",
        "f9fc7fa25beb3abf8de08e0bb0d58266fa3cf933",
        25
    ],
    [
        "tests/structural_organization/test_f2h2_operation_contract.py",
        "9136f886bc5ae05649eb771325b792e49cdd14a9",
        12
    ],
    [
        "tests/structural_organization/test_f2h3_operation_bridge.py",
        "7eff52022a00ae377d4b1f19395927f8706d739d",
        14
    ]
]
PENDING = [
    "tests/structural_organization/test_f2d1_query_boundary.py",
    "tests/structural_organization/test_f2e1_identity_boundary.py",
    "tests/structural_organization/test_f2e2_identity_contract.py",
    "tests/structural_organization/test_f2f1_witness_boundary.py",
    "tests/structural_organization/test_f2f2_witness_contract.py",
    "tests/structural_organization/test_f2g2_binding_contract.py",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py",
    "tests/structural_organization/test_f2i2_selector_preparation_contract.py",
    "tests/structural_organization/test_f2i3a_selector_extraction.py",
    "tests/structural_organization/test_f2k1_traversal_boundary.py",
    "tests/structural_organization/test_f2k5a_reference_qualification.py",
    "tests/structural_organization/test_f2k5b_occurrence_observation.py",
    "tests/structural_organization/test_f2k5c_mutation_and_exclusion.py",
    "tests/structural_organization/test_f2k5d_comparative_feasibility.py",
    "tests/structural_organization/test_f2k5e_finite_candidate_qualification.py",
    "tests/structural_organization/test_f2k6_production_traversal.py",
    "tests/structural_organization/test_f2k6b_occurrence_compatibility.py",
    "tests/structural_organization/test_f2k6b2_correction_candidates.py",
    "tests/structural_organization/test_f2k6b2d_p_finite_qualification.py",
    "tests/structural_organization/test_f2k6b2d2a_unified_producer.py",
    "tests/structural_organization/test_f2k6b2d2b_effective_binding.py",
    "tests/structural_organization/test_f2k6b2d2c_materialized_candidate.py",
    "tests/structural_organization/test_f2k6b2d2d_operational_qualification.py"
]
REFERENCE = "audit_engine/semantic_audit/graph/analysis/traversal.py"
NEUTRAL = "graph_engine/algorithms/bounded_traversal.py"
CASES = {
    "fifo_to_lifo": spec.motif("M7"),
    "mark_on_pop": spec.motif("M6"),
    "collapse_parallel": spec.motif("M3"),
    "duplicate_both_loop": spec.motif("M2",direction="both"),
    "reverse_direction": spec.motif("M5"),
    "step_off_by_one": spec.motif("M3",K=1),
    "visited_before_exam": spec.motif("M4",B=1),
    "false_exact_cap": spec.Case("P8","exact",("a","b"),(("a","b","R",0),),"a",K=1),
}
A_REJECT = {"fifo_to_lifo","mark_on_pop","reverse_direction"}


def emit(record,label,value):
    record("f2k6c2_"+label,spec.wire({"baseline":BASE,
        "baseline_report_sha256":REPORT,"production_source_sha256":production.SOURCE,**value}))


def test_migration_inventory(record_testsuite_property):
    production.pin()
    prior.verify_retention_migration("tests/structural_organization/test_f2k6c1_current_conformance.py", "ebfaba2e3ec375df90d71783f811cb232d3911c8")
    restored = [r[0] for r in RESTORED]
    assert len(restored) == len(set(restored)) == 12
    assert len(PENDING) == len(set(PENDING)) == 23
    assert set(restored).isdisjoint(PENDING)
    assert set(restored)|set(PENDING) == set(prior.PENDING)
    assert sum(r[2] for r in RESTORED) == 318
    assert prior.targets("G3.0.57") == prior.targets("G3.0.56")+restored+[
        "tests/structural_organization/test_f2k6c2_mutation_conformance.py"]
    from test_oi10_r4c3p6e_migration_and_guards import verify_migration
    for path,sha,count in RESTORED:
        assert count > 0
        if path == "tests/structural_organization/test_f2e4_edge_projection.py":
            verify_migration(path, sha)
        else:
            prior.verify_retention_migration(path, sha)
    assert all((ROOT/path).is_file() for path in PENDING)
    assert prior.blob("tests/structural_organization/test_f2k5a_reference_qualification.py") == "1f30eb1162f5c1106409d4d853f97d22d215c364"
    emit(record_testsuite_property,"migration",{"previously_measured_modules":RESTORED,
        "previously_measured_tests":318,"pending_modules":PENDING,
        "historical_xml_sha256":"f06c9761e10f13a010e4d40b688b52192970a54af0af9bf2400d00da6aabe728",
        "current_outcome":"requires independent JUnit identity and outcome reconciliation"})


def exact(source,old,new):
    assert source.count(old) == 1, old
    return source.replace(old,new,1)


def mutation(name):
    """Eight prior reached faults, applied to the current owning source."""
    neutral = (ROOT/NEUTRAL).read_text(encoding="utf-8")
    reference = (ROOT/REFERENCE).read_text(encoding="utf-8")
    pop = "            current, depth, path = self.queue.popleft()"
    if name == "fifo_to_lifo":
        path,methods = NEUTRAL,("next_expansion",)
        changed = exact(neutral,pop,
            "            if len(self.queue)>1:\n                _reach('fifo_to_lifo',tuple(x[0] for x in self.queue))\n"
            "            current, depth, path = self.queue.pop()")
    elif name == "mark_on_pop":
        path,methods = NEUTRAL,("next_expansion","commit")
        changed = exact(neutral,pop,pop+"\n            self.visited.add(current)")
        changed = exact(changed,"        self.visited.add(neighbor)",
            "        _reach('mark_on_pop',pending.current,neighbor)")
    elif name == "collapse_parallel":
        path,methods = REFERENCE,("_candidate_edges",)
        changed = exact(reference,"        return _f2k6b_finish(candidates)\n\n    def walk(",
            """        rows = _f2k6b_finish(candidates)
        unique = _unified_builder(self)
        seen = set()
        for i,(edge,neighbor) in enumerate(rows):
            key = (neighbor,edge.relation_type,edge.source_id,edge.target_id)
            if key in seen:
                _reach('collapse_parallel',node_id,neighbor)
                continue
            seen.add(key)
            unique.append_indexed((edge,neighbor),_unified_token(self,rows,i))
        return _f2k6b_finish(unique)

    def walk(""")
    elif name == "duplicate_both_loop":
        path,methods = REFERENCE,("_candidate_edges",)
        changed = exact(reference,
            "                if direction is TraversalDirection.BOTH and edge.source_id == node_id and edge.target_id == node_id:\n                    continue",
            "                if direction is TraversalDirection.BOTH and edge.source_id == node_id and edge.target_id == node_id:\n                    _reach('duplicate_both_loop',node_id)")
    elif name == "reverse_direction":
        path,methods = REFERENCE,("walk",)
        changed = exact(reference,"                direction=direction,\n                relation_types=normalized_relations,",
            "                direction=_reverse(direction),\n                relation_types=normalized_relations,")
    elif name == "step_off_by_one":
        path,methods = NEUTRAL,("begin",)
        changed = exact(neutral,"        if self.step_limit is not None and self.examined >= self.step_limit:",
            "        if self.step_limit is not None and self.examined == self.step_limit:\n"
            "            _reach('step_off_by_one',current,neighbor,self.examined)\n"
            "        if self.step_limit is not None and self.examined > self.step_limit:")
    elif name == "visited_before_exam":
        path,methods = NEUTRAL,("begin","commit")
        changed = exact(neutral,
            '        if self.visited_limit is not None and len(self.visited) >= self.visited_limit:\n'
            '            self.stop_reason = "max_visited_nodes"\n            return\n',"")
        changed = exact(changed,"        self.examined += 1",
            """        if neighbor not in self.visited and self.visited_limit is not None and len(self.visited)>=self.visited_limit:
            _reach('visited_before_exam',current,neighbor)
            self.stop_reason = "max_visited_nodes"
            return None
        self.examined += 1""")
    else:
        assert name == "false_exact_cap"
        path,methods = NEUTRAL,("finish",)
        changed = exact(neutral,"        self.hits.sort(key=lambda hit:(hit.depth,hit.node))",
            """        if not self.stopped and self.step_limit is not None and self.examined==self.step_limit:
            _reach('false_exact_cap',self.examined)
            self.stop_reason = "max_traversal_steps"
        self.hits.sort(key=lambda hit:(hit.depth,hit.node))""")
    return path,methods,(neutral if path == NEUTRAL else reference),changed


def compile_changed(path,methods,base,changed,reached):
    module,cls = (k,k.State) if path == NEUTRAL else (w,w.GraphTraversalEngine)
    before,after = ast.parse(base),ast.parse(changed)
    def owner(tree):
        return next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name == cls.__name__)
    a,z = owner(before),owner(after)
    variants = {}
    def mark(label,*values):
        reached.append((label,*values))
        return True
    def reverse(direction):
        mark("reverse_direction",direction.value)
        return {"outgoing":w.TraversalDirection.INCOMING,
                "incoming":w.TraversalDirection.OUTGOING,
                "both":w.TraversalDirection.BOTH}[direction.value]
    namespace = dict(vars(module))
    for name in methods:
        x = next(n for n in a.body if isinstance(n,ast.FunctionDef) and n.name == name)
        y = next(n for n in z.body if isinstance(n,ast.FunctionDef) and n.name == name)
        assert ast.dump(x.args) == ast.dump(y.args) and ast.dump(x) != ast.dump(y)
        actual = getattr(cls,name)
        assert Path(actual.__code__.co_filename).resolve() == ROOT/path
        future = [n for n in after.body if isinstance(n,ast.ImportFrom) and n.module == "__future__"]
        executable = ast.Module(body=future+[y],type_ignores=[])
        exec(compile(executable,"<f2k6c2:"+name+">","exec"),namespace)
        compiled = namespace[name]
        # Execute with actual live module globals, including active observers.
        variant = FunctionType(compiled.__code__, actual.__globals__, name,
                               compiled.__defaults__, compiled.__closure__)
        variant.__kwdefaults__ = compiled.__kwdefaults__
        variant.__annotations__ = compiled.__annotations__
        assert variant.__globals__ is actual.__globals__ is vars(module)
        variants[name] = variant
        a.body.remove(x)
        z.body.remove(y)
    assert ast.dump(before) == ast.dump(after)
    return module,cls,variants,mark,reverse


def observe(case, trusted):
    # Distinct fixture objects independently map observed occurrences.
    # No patch of guarded receiver methods in this observer.
    graph = spec.build_graph(case)
    engine = w.GraphTraversalEngine(graph)
    positions = {id(edge):i for i,edge in enumerate(graph.edges)}
    assert len(positions) == len(case.edges)
    assert w._binding_policy(engine) is trusted
    events,raw = [],[]
    original_admit,original_finish = w._binding_admit,w._f2k6b_finish_map
    original_effect = w.EvidenceRecord.from_edge
    def finish(mapping):
        result = original_finish(mapping)
        raw.append(tuple(sorted((v,len(rows)) for v,rows in result.items())))
        return result
    def admit(receiver,node,rows):
        result = original_admit(receiver,node,rows)
        assert receiver is engine and w._binding_policy(receiver) is trusted
        expected = tuple((positions[id(e)],n) for e,n in result)
        if trusted:
            assert type(result) is k.SealedRows
            assert tuple((k.token_at(result,i),n) for i,(e,n) in enumerate(result)) == expected
        else:
            assert type(result) is list and all(k.token_at(result,i) is None for i in range(len(result)))
        events.append(("candidates",node,expected))
        return result
    def effect(cls,edge):
        value = original_effect(edge)
        events.append(("effect",positions[id(edge)],value.evidence_id))
        return value
    with patch.object(w,"_binding_admit",admit),patch.object(
            w,"_f2k6b_finish_map",finish),patch.object(
            w.EvidenceRecord,"from_edge",classmethod(effect)),patch.object(
            k,"drive",wraps=k.drive) as driver:
        result = prior.obs.call(engine,case)
    assert driver.call_count == 1 and len(raw) == 2
    # Every reached expansion must be observed; an empty batch still emits
    # its admission event (including the reverse-direction mutant).
    assert events and events[0][0] == "candidates"
    assert w._binding_policy(engine) is trusted
    return result,spec.Observation(tuple(events),*raw)


@pytest.mark.parametrize("name",tuple(CASES))
def test_reached_current_production_mutation(name,record_testsuite_property):
    production.pin()
    case = CASES[name]
    good,trace = observe(case,True)
    spec.check_math(case,good)
    spec.check_prefix(case,good,trace)
    path,methods,base,changed = mutation(name)
    reached = []
    module,cls,variants,mark,reverse = compile_changed(path,methods,base,changed,reached)
    original = {method:getattr(cls,method) for method in methods}
    with ExitStack() as stack:
        stack.enter_context(patch.object(module,"_reach",mark,create=True))
        stack.enter_context(patch.object(module,"_reverse",reverse,create=True))
        for method,variant in variants.items():
            stack.enter_context(patch.object(cls,method,variant))
        bad,bad_trace = observe(case,path == NEUTRAL)
    assert all(getattr(cls,method) is fn for method,fn in original.items())
    # No credit for an unreached mutation or exception instead of a result.
    assert reached and all(row[0] == name for row in reached)
    assert isinstance(bad,w.TraversalResult) and bad != good
    try:
        scope = spec.check_math(case,bad)
        a = ("accept",scope)
    except AssertionError as exc:
        assert str(exc).startswith("A:")
        a = ("reject",str(exc))
    assert a[0] == ("reject" if name in A_REJECT else "accept")
    with pytest.raises(AssertionError,match=r"^B:") as rejected:
        spec.check_prefix(case,bad,bad_trace)
    restored,restored_trace = observe(case,True)
    assert restored == good and restored_trace == trace
    spec.check_math(case,restored)
    spec.check_prefix(case,restored,restored_trace)
    emit(record_testsuite_property,"mutation_"+name,{"case":case.identity(),"path":path,
        "methods":methods,"base_sha256":hashlib.sha256(base.encode()).hexdigest(),
        "mutant_sha256":hashlib.sha256(changed.encode()).hexdigest(),
        "diff":"".join(difflib.unified_diff(base.splitlines(True),changed.splitlines(True))),
        "reached":reached,"A":a,"B":["reject",str(rejected.value)],
        "mutant_trusted":path == NEUTRAL,"actual_events":bad_trace.events,
        "examined_before":good.examined_edges,"examined_mutant":bad.examined_edges,
        "restored_equal":True})
