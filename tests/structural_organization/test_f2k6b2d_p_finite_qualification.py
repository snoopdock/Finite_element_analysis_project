"""F2k.6B.2d.1 — P only: full finite, mutation and consumer qualification.

Positive runs install exactly the measured P source-bound producer experiment.
Original B remains production. Independent P1-P4 oracles and measured A
receipts are unchanged. Extra token observations do not produce the oracle.
"""
from contextlib import ExitStack, contextmanager
from dataclasses import replace
from functools import wraps
import difflib
import hashlib
import importlib
import inspect
import json
from unittest.mock import patch

import pytest

import test_f2k6b2_correction_candidates as comp
import test_f2k5e_finite_candidate_qualification as finite

prior, candidate, spec, obs, mut = comp.prior, comp.candidate, comp.spec, comp.obs, comp.mut
kernel, walk, ROOT = comp.kernel, comp.walk, comp.ROOT
P_ID = "c680d5c1e583fbf086524f990f6f694d30ac58fd013b859e3f1ab000d7cb97c9"
P_MODULE = "tests/structural_organization/test_f2k6b2_correction_candidates.py"
P_BLOB = "3711651607f9d63f70b96789c35001c25a01f8e5"
P_SOURCE = {
    candidate.REFERENCE:"deda1bcf89cf6a600efe6de23124781b715671d0fd1789211cced2b9e2a936fc",
    candidate.ADAPTER:"6d8b3fe6c912d104dacfdb4cfd7e98738ff3521394180bbd9492e1fb39531ff1",
    candidate.NETWORKX:"995129d82a25e4752c0f8e690113f82406f8379536e48ef32042735afa53259f",
}
REPORT = "cdf2356816cb5bb8460bfcfb741eee23400cf63fb082d6042f8d660481656a58"
COMMIT = "a77d2aea77e6ea58bf903c360d5c9a0abf620bfc"


def pin():
    assert mut.blob((ROOT/P_MODULE).read_bytes()) == P_BLOB
    sources = comp.source_variants("P")
    assert {p:mut.sha(s.encode()) for p,s in sources.items()} == P_SOURCE
    material = {"sources": P_SOURCE, "dispatch": inspect.getsource(comp.dispatch),
        "representation": inspect.getsource(comp.OccurrenceRow)+inspect.getsource(comp.PairBuilder)+
            inspect.getsource(comp.SealedRows)+inspect.getsource(comp.finish)+inspect.getsource(comp.finish_map),
        "token": inspect.getsource(comp.paired_token)}
    assert hashlib.sha256(spec.wire(material).encode()).hexdigest() == P_ID
    return sources


def emit(record,label,data):
    record("f2k6b2d_P_"+label,spec.wire({"candidate_sha256":P_ID,
        "baseline_commit":COMMIT,"baseline_report_sha256":REPORT,**data}))


@contextmanager
def observed_p():
    pin()
    counts = dict(state=0,driver=0,begins=0,commits=0)
    events = []
    with comp.installed("P") as reach:
        with ExitStack() as stack:
            for owner,name,key in ((kernel.State,"__init__","state"),(kernel,"drive","driver"),
                                   (kernel.State,"begin","begins"),(kernel.State,"commit","commits")):
                original = getattr(owner,name)
                def counter(fn,k):
                    @wraps(fn)
                    def forward(*args,**kwargs):
                        counts[k]+=1
                        result=fn(*args,**kwargs)
                        if k=="begins" and result is not None:
                            events.append(("effect",result.token,result.neighbor))
                        return result
                    return forward
                stack.enter_context(patch.object(owner,name,counter(original,key)))
            original = walk.GraphTraversalEngine._candidate_edges
            @wraps(original)
            def capture(receiver,node,**kwargs):
                rows=original(receiver,node,**kwargs)
                assert type(rows) is comp.SealedRows
                carried=tuple((kernel.token_at(rows,i),n) for i,(e,n) in enumerate(rows))
                assert all(receiver.graph.edges[t] is e for (t,_),(e,_) in zip(carried,rows))
                events.append(("candidates",node,carried))
                return rows
            stack.enter_context(patch.object(walk.GraphTraversalEngine,"_candidate_edges",capture))
            yield counts,events,reach
    assert kernel.drive is comp.DRIVE


def finite_run(label,procedure,arg,expected,record):
    receipts=[]
    original=spec.qualify
    calls=0
    digest=hashlib.sha256()
    with observed_p() as (counts,events,reach):
        def qualify(case):
            nonlocal calls
            before=counts.copy()
            events.clear()
            result,trace,classification=original(case)
            diff={k:counts[k]-before[k] for k in before}
            assert diff=={"state":1,"driver":1,"begins":result.examined_edges+
                   int(result.stop_reason=="max_traversal_steps"),"commits":result.examined_edges}
            independent=[]
            step=iter(result.steps)
            for event in trace.events:
                if event[0]=="candidates":
                    independent.append(event)
                else:
                    independent.append(("effect",event[1],next(step).traversed_to))
            assert events==independent,case.identity()
            assert next(step,None) is None
            digest.update(spec.wire((case.identity(),events)).encode()+b"\n")
            calls+=1
            return result,trace,classification
        with patch.object(spec,"qualify",qualify):
            procedure(arg,lambda k,v:receipts.append((k,v)))
        assert calls==expected==counts["state"]==counts["driver"]
        assert reach["GraphTraversalEngine._build_adjacency:trusted"]==calls
        assert not any(k.endswith(":legacy") for k in reach)
        assert len(receipts)==1 and receipts[0][0]=="f2k5a_"+label
        measured=hashlib.sha256(receipts[0][1].encode()).hexdigest()
        assert measured==finite.BASELINE[label]
    assert spec.qualify is original
    emit(record,label,{"walks":calls,"counts":counts,"reach":reach,
        "reference_property_sha256":measured,"actual_carried_trace_sha256":digest.hexdigest(),
        "reference_receipt":json.loads(receipts[0][1]),"carried_trace_equal":True,
        "scope":"distinct-object reference finite P1-P4; independent ordered and carried correspondence"})


@pytest.mark.parametrize("shard",spec.SHARDS,ids=[spec.shard_name(s) for s in spec.SHARDS])
def test_p_finite_shard(shard,record_testsuite_property):
    finite_run("shard_"+spec.shard_name(shard),spec.test_reference_finite_shard,
               shard,len(spec.planned_ids(shard)),record_testsuite_property)


@pytest.mark.parametrize("name",spec.PAIRS)
def test_p_metamorphic_pair(name,record_testsuite_property):
    finite_run("metamorphic_"+name,spec.test_metamorphic_pair,name,2,record_testsuite_property)


@pytest.mark.parametrize("name",spec.DISTINCTIONS)
def test_p_metamorphic_distinction(name,record_testsuite_property):
    finite_run("distinction_"+name,spec.test_metamorphic_distinction,name,2,record_testsuite_property)


def mutation(name,sources):
    if name=="collapse_parallel":
        path,methods=candidate.REFERENCE,("_candidate_edges",)
        base=sources[path]
        changed=candidate.exact(base,"        return _f2k6b_finish(candidates)\n\n    def walk(",
            """        rows = _f2k6b_finish(candidates)
        unique = _f2k6b_builder()
        seen = set()
        for i,(edge,neighbor) in enumerate(rows):
            key = (neighbor,edge.relation_type,edge.source_id,edge.target_id)
            if key in seen:
                _reach('collapse_parallel',node_id,neighbor)
                continue
            seen.add(key)
            unique.append_indexed((edge,neighbor),_traversal_kernel.token_at(rows,i))
        return _f2k6b_finish(unique)

    def walk(""")
    else:
        with patch.object(candidate,"NEUTRAL_SOURCE",(ROOT/prior.KERNEL).read_text()):
            path,methods,changed=candidate.mutation_sources(name,sources)
        base=(ROOT/prior.KERNEL).read_text() if path==candidate.NEUTRAL else sources[path]
    return path,methods,base,changed


@pytest.mark.parametrize("name",tuple(mut.MUTATIONS))
def test_p_reached_computational_mutation(name,record_testsuite_property):
    case=mut.CASES[name]
    sources=pin()
    expected,expected_trace,_=spec.qualify(case)
    with comp.installed("P") as reach:
        good,trace,_=spec.qualify(case)
        assert good==expected and trace==expected_trace
        path,methods,base,changed=mutation(name,sources)
        module,cls=(kernel,kernel.State) if path==candidate.NEUTRAL else candidate.CLASSES[path][:2]
        import ast
        old_ast,old_class=candidate.class_node(base,cls.__name__)
        new_ast,new_class=candidate.class_node(changed,cls.__name__)
        for method in methods:
            a,z=candidate.method_node(old_class,method),candidate.method_node(new_class,method)
            assert ast.dump(a)!=ast.dump(z)
            old_class.body.remove(a)
            new_class.body.remove(z)
        assert ast.dump(old_ast)==ast.dump(new_ast)
        reached=[]
        def marker(label,*values):
            reached.append((label,*values))
            return True
        def reverse(direction):
            marker("reverse_direction",direction.value)
            return {"outgoing":walk.TraversalDirection.INCOMING,"incoming":walk.TraversalDirection.OUTGOING,
                    "both":walk.TraversalDirection.BOTH}[direction.value]
        with ExitStack() as stack:
            for method in methods:
                altered=candidate.compile_method(changed,cls,method,module,"6b2d-P-"+name,
                    {"_reach":marker,"_reverse":reverse})
                stack.enter_context(patch.object(cls,method,altered))
            result,observed=spec.observe(case)
        assert reached and all(x[0]==name for x in reached) and result!=good
        a=mut.classify_a(case,result)
        assert a[0]==("reject" if name in mut.A_REJECT else "accept")
        b=mut.reject_b(case,result,observed)
        restored,restored_trace,_=spec.qualify(case)
        assert restored==good and restored_trace==trace
    emit(record_testsuite_property,"mutation_"+name,{"case":case.identity(),"path":path,
        "methods":methods,"base_sha256":mut.sha(base.encode()),"mutant_sha256":mut.sha(changed.encode()),
        "diff":"".join(difflib.unified_diff(base.splitlines(True),changed.splitlines(True))),
        "reached":reached,"A":a,"B":["reject",b],"mutant":mut.summary(result),
        "actual_events":observed.events,"restored_equal":True})


def test_p_sealed_alias_negative_observer(record_testsuite_property):
    case,g=obs.alias_graph()
    expected=obs.call(walk.GraphTraversalEngine(g),case)
    pin()
    with comp.installed("P"):
        engine=walk.GraphTraversalEngine(g)
        actual=engine._candidate_edges
        reached=[]
        def altered(node,**kwargs):
            rows=actual(node,**kwargs)
            if node=="a":
                assert type(rows) is comp.SealedRows
                assert [kernel.token_at(rows,i) for i in range(len(rows))]==[0,1]
                # Fault injection at publication: create a NEW wrong sequence,
                # not an illegal mutation of the old sealed association.
                rows=comp.SealedRows(tuple(reversed(rows.records)))
                reached.append((node,tuple(r.token for r in rows.records)))
            return rows
        with patch.object(engine,"_candidate_edges",altered):
            capture=candidate.TokenCapture(engine,"reference","alias-swap")
            with capture.installed():
                result=obs.call(engine,case)
        assert result==expected and reached==[("a",(1,0))]
        spec.check_math(case,result)
        assert [x[0] for x in capture.effects]==[1,0]
        with pytest.raises(obs.ObservationUnavailable,match="ambiguous"):
            obs.positional_events(capture.cap.calls[0])
        row=capture.exact_row()
        with pytest.raises(AssertionError,match=r"^B: ordered candidate/effect events"):
            obs.check_capture(case,result,row,"reference",engine,"alias-swap:0")
        restored=obs.call(engine,case)
        assert restored==expected
    emit(record_testsuite_property,"alias_negative",{"reached":reached,"public_equal":True,
        "A":"accept","old_object_group":"inconclusive","explicit_B_C":"reject",
        "tokens":capture.effects,"restored_equal":True,
        "scope":"forged sealed publication, not ordinary mutation or security attestation"})


CONTROLS=tuple(row for row in candidate.CONTROLS if row[0].startswith(("consumer_","context_")))
assert len(CONTROLS)==14


@pytest.mark.parametrize("label,procedure,args",CONTROLS,ids=[r[0] for r in CONTROLS])
def test_p_actual_consumers(label,procedure,args,record_testsuite_property):
    pin()
    expected=candidate.service_wire(*args) if label.startswith("consumer_") else None
    receipts=[]
    with comp.installed("P") as reach:
        procedure(*args,record_testsuite_property=lambda k,v:receipts.append((k,json.loads(v))))
        if expected is not None:
            assert candidate.service_wire(*args)==expected
        else:
            assert reach["NetworkXGraphTraversalEngine._candidate_edges:trusted"]>0
            assert reach["GraphTraversalEngine._candidate_edges:trusted"]>0
        assert any(k.endswith(":trusted") for k in reach)
    assert receipts
    emit(record_testsuite_property,label,{"receipts":receipts,"reach":reach,
        "service_full_serialized_equal":True if expected is not None else None})


@pytest.mark.parametrize("kind",("DEPENDENCY","PATH"))
def test_p_actual_replay(kind,record_testsuite_property):
    pin()
    replay=importlib.import_module("audit_engine.semantic_audit.evolution."+"replay")
    case=spec.Case("P6","replay",("a","b","c"),(("a","b","IMPORTS",0),("b","c","IMPORTS",0)),"a")
    service=obs.service_module.SemanticGraphAnalysisService(spec.build_graph(case))
    query=obs.queries.GraphQuery("f2k5d-replay-"+kind,getattr(obs.queries.QueryType,kind),("a",),
         {"target_entity":"b","relation_types":["IMPORTS"]} if kind=="PATH" else
         {"relation_types":["IMPORTS"],"max_depth":2})
    predecessor=service.analyze(query)
    after=spec.build_graph(replace(case,edges=case.edges+(("a","c","IMPORTS",1),)))
    expected=replay.replay_analysis(predecessor,graph=after,semantic_context=predecessor.semantic_context)
    with comp.installed("P") as reach:
        actual=replay.replay_analysis(predecessor,graph=after,semantic_context=predecessor.semantic_context)
        assert actual.to_dict()==expected.to_dict() and actual.analysis==expected.analysis
        assert actual.analysis is not None and actual.analysis.to_dict()==expected.analysis.to_dict()
        assert any(k.endswith(":trusted") for k in reach)
    emit(record_testsuite_property,"replay_"+kind,{"predecessor":predecessor.analysis_id,
        "successor":actual.to_dict(),"serialized_equal":True,"reach":reach})


# Independent small known-answer checks for the forwarding observer itself.
# These distinguish the exact original defect (missing begin events) from
# valid empty traces and from cap-refused attempts that must not be recorded.
@pytest.mark.parametrize("label,case,expected_events,expected_counts", (
    ("self_loop", spec.Case("observer","self_loop",("0",),(("0","0","R",0),),"0"),
     (("candidates","0",((0,"0"),)),("effect",0,"0")),
     {"state":1,"driver":1,"begins":1,"commits":1}),
    ("refusal", spec.Case("observer","refusal",("a","b"),
        (("a","b","R",0),("a","b","R",0)),"a",K=1),
     (("candidates","a",((0,"b"),(1,"b"))),("effect",0,"b")),
     {"state":1,"driver":1,"begins":2,"commits":1}),
    ("empty", spec.Case("observer","empty",("0",),(),"0"),
     (("candidates","0",()),),{"state":1,"driver":1,"begins":0,"commits":0}),
), ids=("self_loop","refusal","empty"))
def test_p_forwarding_observer_known_answers(label,case,expected_events,expected_counts,
                                             record_testsuite_property):
    with observed_p() as (counts,events,reach):
        result,trace,classification=spec.qualify(case)
        assert tuple(events)==expected_events
        assert counts==expected_counts
        assert result.examined_edges==expected_counts["commits"]
        assert result.stop_reason==("max_traversal_steps" if label=="refusal" else None)
        assert sum(e[0]=="effect" for e in events)==counts["commits"]
        if label=="refusal":
            assert counts["begins"]==counts["commits"]+1
    emit(record_testsuite_property,"observer_"+label,{"events":events,"counts":counts,
        "stop":result.stop_reason,"known_answer_equal":True,
        "scope":"forwarding observer calibration; not additional finite-domain membership"})
