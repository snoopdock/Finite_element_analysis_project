"""F2k.6B.2d.2a — compare a single authoritative producer per seam with P.

U retains P's actual sealed rows and exact-class boundary, but chooses a
construction policy instead of executing a separately maintained legacy body.
Neither experimental variant is a production change. Baseline P procedures,
independent predicates and production driver are unchanged.
"""
import ast
from contextlib import ExitStack, contextmanager
from functools import wraps
import hashlib
import inspect
import json
from unittest.mock import patch

import pytest

import test_f2k6b2d_p_finite_qualification as measured

comp, prior, candidate = measured.comp, measured.prior, measured.candidate
spec, obs, mut, kernel, walk, ROOT = (
    measured.spec, measured.obs, measured.mut, measured.kernel, measured.walk, measured.ROOT)
BASELINE = "9f93bb4a82e61cc133013faf94004df62619181c"
REPORT = "2b7bbb65a25073d16624a5becde9dbc7f57652804a1ebf18c954369f8dbcf74c"
P_INSTALLED = comp.installed
P_FINITE = measured.finite_run

# Actual measured carried trace digests from run 47608607762, artifact
# 15969978715. Independent of U and of its generated source.
TRACES = dict(line.split() for line in """shard_P1-1-0-2 377a6efd6ae241b3c41f874f7d534639526533116c2eb8a5297dfa4a42372f87
shard_P1-2-0-16 895bf3bfb8111aa0afadb46c2272d9a2867786f7b7519453ce328bd26fb4b4df
shard_P1-3-0-64 1d9d1fb9f6a873a6b059b1844adcc5786a5e46e78b2d29d5180640d9ab50db6c
shard_P1-3-64-128 b3de2bd7db379ac809dd817c84c686ce6d980529892064a091bc4dc54215ece9
shard_P1-3-128-192 8266224d2fab018cfbfcf0d7f1adc9d49d34a78e6c0ba1238a8592216bf1e2b9
shard_P1-3-192-256 a629cbb6d25a77020dfff042aefa9e84e8a09c71f788aa15bbb825e5ea82fcb8
shard_P1-3-256-320 2a89047a522473496a52e08d92d0aa093af7be6c8a6def4dd8adaf12bac7ea35
shard_P1-3-320-384 898e7219befe79f5eb065c4aa454f3ace0beaf4acb52005fb8e0003e6ac79753
shard_P1-3-384-448 98f3a3946294c0ae4d43c15b55c12bc3a6d7499e481564c5b427c9167411053b
shard_P1-3-448-512 77a5be04a02848956214ed8a219b83b93c355f882c3863a50183556f67bdefb4
shard_P2-1-0-2 5529d072531dee8e2b7d2dbd82bdb387e2479e5e5299d090b31b4a4b726be578
shard_P2-2-0-4 42b831faa6327b5eba09f618ff3df362f563056bd95bf36126d0a2dad040f041
shard_P2-2-4-8 5e28b57e77b7a502814dce7b7e701e25541bfa563f3e8641663f29d44dacf48a
shard_P2-2-8-12 6bf38b13e85e9ce24d3740f65aa45fc4b791f0a3db980d4aea1c39fb3eb9750b
shard_P2-2-12-16 51dc883db1006a3074c9241905f615dc6c4cb0bb245228bd2bdb1151e2997279
shard_P3-M1-0-1 dec5610e58faeb2f922266efade9a54fd6cda1f1fa5f0ec3d260588092e1d48c
shard_P3-M2-0-1 b738985f7c192f6ad2456fd8367585fc10fb8fe2f7c4e6a180783ea30d7361f2
shard_P3-M3-0-1 d5c3e3749022cea49f118ab763534e613144517cd22b9d70efc88d9145b95af7
shard_P3-M4-0-1 1aabac724cb193002114e8ec775d27699fae236043b100833f7747da3ca6c682
shard_P3-M5-0-1 4d4b2593c9ad65b1ccb7c034a9b0c15586e07047bd8647a51ce08d06eb223d05
shard_P3-M6-0-1 1cf5ba1670d7cce7d15451ddb596718173a76ee684c0f842b664918ea7c98c69
shard_P3-M7-0-1 52a79fc54a95c53965a9f9d234586b7726752e49de68979b33de60f19d207107
shard_P3-M8-0-1 8d9b11e4ce5fb9626932adc62edc59673373a0295157bd4724a4da3e6e7b6ecb
metamorphic_rename 414c37f00e497d0a144bb975d16a9868737013eb9a4666e61f9e6d8d3cca135b
metamorphic_reorder 78ed806b6b13bb0fd035c8621c1532144d931a683d897c7374275217f9f77741
metamorphic_duplicate 2dff8ec689b8f201708b2df72fd3bce76e2634da5c3210b10c2fd9cfd1e788c5
metamorphic_transpose c4a8f3d57520247a167fde78cd078fd03dccd2ab568625e1cf22f46e3ae39297
metamorphic_depth e4752c6796d66d7e6bfa7fff68439deac9d3087810717d9babe8b2c9917e00a0
metamorphic_isolate d11d2c4a74f540733ed14f123d27f9ae7d61ad0ed799c0a96321c1c23d2f4231
metamorphic_ineligible b34e7e1e470cbb20d9bd633d60c3d1a8556dcaa45b3972bb0a2f2335d7c65458
metamorphic_extend_step e8b47981b6a688a60b07103fd206169d380d2b3a9365ee45a375842fc036157d
metamorphic_extend_visited 630d50d66f797a15f6bbabe63570a312ac4c6e6cf8de442a4399ae9b4099b403
distinction_tie_parent 78ed806b6b13bb0fd035c8621c1532144d931a683d897c7374275217f9f77741
distinction_duplicate_cap 05c63d03c002a8e46ca10b3473db11c291fd8f40bd0fb6dd3aede14ded196f82
distinction_renamed_parent 414c37f00e497d0a144bb975d16a9868737013eb9a4666e61f9e6d8d3cca135b
distinction_transpose_orientation c4a8f3d57520247a167fde78cd078fd03dccd2ab568625e1cf22f46e3ae39297
distinction_ineligible_raw_index b34e7e1e470cbb20d9bd633d60c3d1a8556dcaa45b3972bb0a2f2335d7c65458
distinction_isolated_identity d11d2c4a74f540733ed14f123d27f9ae7d61ad0ed799c0a96321c1c23d2f4231""".splitlines())
assert len(TRACES)==38


class LegacyBuilder:
    """Construction policy only; publish the actual ordinary list."""
    def __init__(self):
        self._rows=[]

    def append_indexed(self,value,token):
        self._rows.append(value)

    def sort(self,*,key=None,reverse=False):
        self._rows.sort(key=key,reverse=reverse)

    def finish(self):
        return self._rows


def trusted(receiver):
    # Same deliberately limited trust rule as P; no native library selection.
    return type(receiver) in comp.TRUSTED


def builder(receiver):
    return comp.PairBuilder() if trusted(receiver) else LegacyBuilder()


def source_token(receiver,rows,index):
    # A legacy producer cannot borrow occurrence authority from its input.
    return comp.paired_token(rows,index) if trusted(receiver) else None


def source_variants():
    sources=measured.pin()
    result={}
    for path,text in sources.items():
        expected={candidate.REFERENCE:3,candidate.ADAPTER:1,candidate.NETWORKX:1}[path]
        assert text.count("_f2k6b_builder()")==expected
        unified=text.replace("_f2k6b_builder()","_unified_builder(self)")
        if path==candidate.ADAPTER:
            assert unified.count("defaultdict(_f2k6b_builder)")==2
            unified=unified.replace("defaultdict(_f2k6b_builder)",
                                    "defaultdict(lambda: _unified_builder(self))")
        if path==candidate.REFERENCE:
            assert unified.count("_traversal_kernel.token_at(rows, index)")==2
            unified=unified.replace("_traversal_kernel.token_at(rows, index)",
                                    "_unified_token(self, rows, index)")
        # Exact byte reversal: only representation-policy calls change.
        restored=(unified.replace("defaultdict(lambda: _unified_builder(self))",
                                  "defaultdict(_f2k6b_builder)")
                  .replace("_unified_builder(self)","_f2k6b_builder()")
                  .replace("_unified_token(self, rows, index)",
                           "_traversal_kernel.token_at(rows, index)"))
        assert restored==text
        module,cls,methods=candidate.CLASSES[path]
        old_ast,old_class=candidate.class_node(text,cls.__name__)
        new_ast,new_class=candidate.class_node(unified,cls.__name__)
        for name in methods:
            if name=="walk":
                continue
            a,z=candidate.method_node(old_class,name),candidate.method_node(new_class,name)
            assert ast.dump(a.args)==ast.dump(z.args)
            assert ast.dump(a)!=ast.dump(z)
            old_class.body.remove(a)
            new_class.body.remove(z)
        assert ast.dump(old_ast)==ast.dump(new_ast)
        result[path]=unified
    return result


def material_id(sources):
    material={"sources":{p:mut.sha(s.encode()) for p,s in sources.items()},
        "P_material":measured.P_ID,
        "policy":"".join(inspect.getsource(x) for x in
                         (LegacyBuilder,trusted,builder,source_token))}
    return hashlib.sha256(spec.wire(material).encode()).hexdigest()


def emit(record,label,data):
    record("f2k6b2d2a_U_"+label,spec.wire({"candidate":"U",
        "candidate_sha256":material_id(source_variants()),
        "comparison_P_sha256":measured.P_ID,"baseline_commit":BASELINE,
        "baseline_report_sha256":REPORT,**data}))


@contextmanager
def installed(architecture):
    # Procedure parameter P indicates which existing positive predicates to
    # reuse. U is the actually compiled candidate; no historical-body dispatch.
    assert architecture=="P"
    sources=source_variants()
    reach={}
    assert all(getattr(cls,name) is fn for (cls,name),fn in comp.ORIGINAL.items())
    assert kernel.drive is comp.DRIVE and walk.GraphTraversalEngine.walk is comp.WALK
    with ExitStack() as stack:
        stack.enter_context(patch.object(kernel,"token_at",comp.paired_token))
        stack.enter_context(patch.object(candidate,"neutral",kernel))
        for module,cls,methods in candidate.CLASSES.values():
            for name,binding in (("_unified_builder",builder),("_unified_token",source_token),
                                 ("_f2k6b_finish",comp.finish),("_f2k6b_finish_map",comp.finish_map)):
                stack.enter_context(patch.object(module,name,binding,create=True))
        for path,module,cls,name in comp.PRODUCERS:
            actual=candidate.compile_method(sources[path],cls,name,module,"6b2d2a-U")
            def forwarding(fn,label):
                @wraps(fn)
                def call(receiver,*args,**kwargs):
                    lane="trusted" if trusted(receiver) else "legacy"
                    key=label+":"+lane
                    reach[key]=reach.get(key,0)+1
                    return fn(receiver,*args,**kwargs)
                return call
            stack.enter_context(patch.object(cls,name,forwarding(actual,cls.__name__+"."+name)))
        yield reach
    assert all(getattr(cls,name) is fn for (cls,name),fn in comp.ORIGINAL.items())
    assert kernel.drive is comp.DRIVE and walk.GraphTraversalEngine.walk is comp.WALK


def test_single_authoritative_producer_and_policy(record_testsuite_property):
    sources=source_variants()
    with installed("P") as reach:
        ordinary=comp.rows_for(comp.Legacy(comp.graph()))
        exact=comp.rows_for(walk.GraphTraversalEngine(comp.graph()))
        assert type(ordinary) is list and type(exact) is comp.SealedRows
        assert list(ordinary)==list(exact)
        assert [kernel.token_at(ordinary,i) for i in range(3)]==[None]*3
        assert [kernel.token_at(exact,i) for i in range(3)]==[0,1,2]
        for _,_,cls,name in comp.PRODUCERS:
            actual=getattr(cls,name).__wrapped__
            assert actual.__code__.co_filename.startswith("<f2k5d:6b2d2a-U:")
        assert set(reach)=={"GraphTraversalEngine._build_adjacency:legacy",
            "GraphTraversalEngine._build_adjacency:trusted",
            "GraphTraversalEngine._candidate_edges:legacy",
            "GraphTraversalEngine._candidate_edges:trusted"}
    emit(record_testsuite_property,"source",{"producer_bodies_P":10,"producer_bodies_U":5,
        "source_sha256":{p:mut.sha(s.encode()) for p,s in sources.items()},
        "unchanged_nonproducer_AST":True,"exact_source_reversal":True,"reach":reach,
        "representation":"same measured P classes", "historical_dispatch":False})


def procedures():
    for row in comp.char.OPERATIONS:
        yield "container_"+row[0],comp.test_legacy_container_operations,row
        yield "override_"+row[0],comp.test_actual_legacy_override,row
    for cap in (2,3):
        yield "cap_"+str(cap),comp.test_step_refusal,(cap,)
    yield "adjacency_append",comp.test_adjacency_override,()
    yield "legacy_alias_reverse",comp.test_legacy_aliased_reversal,()
    for kind in ("list","tuple","slice","copy","iterator"):
        yield "untagged_"+kind,comp.test_untagged_provider,(kind,)
    for label,fn in (("sort_fault",comp.test_legacy_sort_key_exception),
                     ("sort_visibility",comp.test_legacy_sort_visibility),
                     ("exact_list",comp.test_legacy_exact_type)):
        yield label,fn,()
    for label,case in obs.CASES:
        for backend in obs.BACKENDS:
            yield "native_"+backend+"_"+label,comp.test_trusted_actual_correspondence,(backend,label,case)
        yield "igraph_"+label,comp.test_real_igraph,(label,case)
    for label,fn in (("trusted_alias",comp.test_trusted_alias_positive),
                     ("trusted_bypass",comp.test_trusted_base_list_bypass_discriminator),
                     ("trusted_growth",comp.test_trusted_growth_discriminator),
                     ("forced_fallback",comp.test_forced_native_fallback_scope),
                     ("association_storage",comp.test_trusted_association_storage_discriminator)):
        yield label,fn,()
    for backend in ("networkx","scipy","igraph"):
        yield "native_legacy_"+backend,comp.test_native_legacy_subclass_override,(backend,)


PROCEDURES=tuple(procedures())
assert len(PROCEDURES)==len({r[0] for r in PROCEDURES})==84


@pytest.mark.parametrize("label,procedure,args",PROCEDURES,ids=[r[0] for r in PROCEDURES])
def test_u_reapply_comparative_controls(label,procedure,args,record_testsuite_property):
    measured.pin()
    baseline,actual=[],[]
    # Run same original positive procedure against P and U in separate,
    # fully restored contexts. Do not label U evidence as a measured P receipt.
    assert comp.installed is P_INSTALLED
    procedure("P",*args,record_testsuite_property=lambda k,v:baseline.append((k,v)))
    with patch.object(comp,"installed",installed):
        procedure("P",*args,record_testsuite_property=lambda k,v:actual.append((k,v)))
    assert len(baseline)==len(actual)==1
    assert baseline[0][0]==actual[0][0]=="f2k6b2_P_"+label
    assert actual==baseline,label
    payload=json.loads(actual[0][1])
    for key in ("architecture","baseline_commit","baseline_report_sha256"):
        del payload[key]
    emit(record_testsuite_property,"control_"+label,{"procedure":procedure.__name__,
        "live_P_receipt_sha256":mut.sha(baseline[0][1].encode()),
        "U_procedure_receipt_equal":True,"observations":payload})


def finite_run(label,procedure,arg,count,record):
    receipts=[]
    with patch.object(comp,"installed",installed):
        P_FINITE(label,procedure,arg,count,lambda k,v:receipts.append((k,json.loads(v))))
    assert len(receipts)==1 and receipts[0][0]=="f2k6b2d_P_"+label
    data=receipts[0][1]
    assert data["actual_carried_trace_sha256"]==TRACES[label]
    assert data["carried_trace_equal"] and data["walks"]==count
    for key in ("candidate_sha256","baseline_commit","baseline_report_sha256"):
        del data[key]
    emit(record,"finite_"+label,{"measured_P_trace_equal":True,**data})


@pytest.mark.parametrize("shard",spec.SHARDS,ids=[spec.shard_name(s) for s in spec.SHARDS])
def test_u_finite_shard(shard,record_testsuite_property):
    finite_run("shard_"+spec.shard_name(shard),spec.test_reference_finite_shard,
               shard,len(spec.planned_ids(shard)),record_testsuite_property)


@pytest.mark.parametrize("name",spec.PAIRS)
def test_u_metamorphic_pair(name,record_testsuite_property):
    finite_run("metamorphic_"+name,spec.test_metamorphic_pair,name,2,record_testsuite_property)


@pytest.mark.parametrize("name",spec.DISTINCTIONS)
def test_u_metamorphic_distinction(name,record_testsuite_property):
    finite_run("distinction_"+name,spec.test_metamorphic_distinction,name,2,record_testsuite_property)


def test_legacy_producer_cannot_borrow_sealed_authority(record_testsuite_property):
    class Nested(comp.Legacy):
        pass
    with installed("P") as reach:
        exact=walk.GraphTraversalEngine(comp.graph())
        outgoing,incoming=exact._build_adjacency()
        assert type(outgoing["a"]) is comp.SealedRows
        legacy=Nested(exact.graph)
        rows=legacy._candidate_edges("a",direction=walk.TraversalDirection.OUTGOING,
            relation_types=None,outgoing=outgoing,incoming=incoming)
        assert type(rows) is list
        assert [kernel.token_at(rows,i) for i in range(len(rows))]==[None]*3
        assert [n for _,n in rows]==["b","c","d"]
        assert reach["GraphTraversalEngine._candidate_edges:legacy"]==1
    emit(record_testsuite_property,"mixed_legacy",{"C":"unknown","rows":3,
        "source":"sealed trusted adjacency, exact historical list boundary","reach":reach})


def test_exact_receiver_instance_override_mutation_limit(record_testsuite_property):
    # Characterize, not accept, a remaining private extension limitation:
    # exact-class membership does NOT detect an instance-level override.
    def exercise(context,expect_failure):
        with context("P"):
            engine=walk.GraphTraversalEngine(comp.graph())
            actual=engine._candidate_edges
            reached=[]
            def changed(node,**kwargs):
                rows=actual(node,**kwargs)
                reached.append(type(rows).__name__)
                rows.append(rows[0])
                return rows
            with patch.object(engine,"_candidate_edges",changed):
                if expect_failure:
                    with pytest.raises(AttributeError):
                        engine.walk("a",max_depth=1)
                else:
                    assert engine.walk("a",max_depth=1).examined_edges==4
            return reached
    # Historical A supports this synthetic exact-receiver instance hook.
    with prior.historical_comparison():
        engine=walk.GraphTraversalEngine(comp.graph())
        actual=engine._candidate_edges
        def extend(node,**kwargs):
            rows=actual(node,**kwargs)
            assert type(rows) is list
            rows.append(rows[0])
            return rows
        with patch.object(engine,"_candidate_edges",extend):
            assert engine.walk("a",max_depth=1).examined_edges==4
    p=exercise(P_INSTALLED,True)
    u=exercise(installed,True)
    assert p==u==["SealedRows"]
    emit(record_testsuite_property,"instance_override_limitation",{
        "historical_A":"four examinations","P":"AttributeError","U":"AttributeError",
        "reached":u,"R6":"partial","scope":"synthetic private instance hook, not known production caller"})


def test_exact_receiver_plain_override_remains_admitted(record_testsuite_property):
    expected=walk.GraphTraversalEngine(comp.graph()).walk("a",max_depth=1)
    results=[]
    for context in (P_INSTALLED,installed):
        with context("P"):
            engine=walk.GraphTraversalEngine(comp.graph())
            actual=engine._candidate_edges
            original=kernel.State.begin
            seen=[]
            def begin(state,token,neighbor):
                pending=original(state,token,neighbor)
                if pending is not None:
                    seen.append((pending.token,pending.neighbor))
                return pending
            def plain(node,**kwargs):
                return list(actual(node,**kwargs))
            with patch.object(engine,"_candidate_edges",plain),patch.object(kernel.State,"begin",begin):
                result=engine.walk("a",max_depth=1)
            assert result==expected and seen==[(None,n) for n in ("b","c","d")]
            results.append(seen)
    assert results[0]==results[1]
    emit(record_testsuite_property,"instance_plain",{"public_equal":True,
        "tokens":results[1],"C":"unknown","scope":"explicit conversion before legacy override"})
