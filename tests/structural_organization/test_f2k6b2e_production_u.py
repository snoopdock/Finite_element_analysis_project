"""F2k.6B.2e — actual U production qualification, no overlay."""
import ast
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch
import zipfile

import pytest
import test_f1_packaging_baseline as f1
import test_f2k5a_reference_qualification as spec
from graph_engine.algorithms import bounded_traversal as k

ROOT, w = spec.ROOT, spec.walk
BASE = "1a169dfbd543458676b499a22d96b5e1cbeccfa2"
REPORT = "2e915a23b4c0492cff8c256fcf27423b9bcd4fda1d5e03f5f38f641bfae06b8c"
SOURCE = {
    "audit_engine/semantic_audit/graph/analysis/traversal.py": "0b4c047eca3b230736f498b48f71f605ebd26ae744d869dc0991c40db8a4562f",
    # R4.2a candidate lifecycle revision; the measured U hash remains in
    # the historical inverse ledger and the R4.2a specification.
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": "07291bdf723ac8ab64da143ce014a512f335650fa9f82a252afcc9c3f09c606f",
    # P6f.3 candidate: original P6e.3 bytes reconstructed by the migration gate.
    "audit_engine/semantic_audit/graph/backend/networkx_traversal.py": "f35d48a2f2b893a165d2efe0ce554082254a7f56f2c9cd8837d2d084c6a53451",
    "graph_engine/model/snapshot_integrity.py": "8413251cb74b3b585d7282ae15637ad73c38d06df214e296acbf575344a126e3",
    "graph_engine/algorithms/bounded_traversal.py": "ca4e006e85222f5174d66ab6d03116b32b42dc7cf73d9d566fac09d48e1b5fbc"
}
# Keep the intermediate R4.2a SOURCE literal above. This is the explicit
# current disposition, not a replacement of historical evidence.
P6F4C_ADAPTER_PATH = "audit_engine/semantic_audit/graph/backend/adapter_traversal.py"
P6F4C_HISTORICAL_ADAPTER_SHA256 = SOURCE[P6F4C_ADAPTER_PATH]
SOURCE = {**SOURCE, P6F4C_ADAPTER_PATH: "1b569e6e93b480400a0200cf2491b2a147681cee1376d88faf975ae1909a7301"}
# Keep the intermediate source mapping for the original inverse. The same
# live hashes apply to checkout, wheel members and installed modules.
P10_2K_PREVIOUS_SOURCE = SOURCE
P10_2K_NATIVE = {'audit_engine/semantic_audit/graph/backend/adapter_traversal.py': 'd09d2f30a77330138b3f90c7f4c65c5d85c0fa5fcd82512850906ceb367a6439', 'audit_engine/semantic_audit/graph/backend/networkx_traversal.py': '403688f37a132b71cfb39cef3e8aa853cf84d669c3268e1cf0d0ef2c5dbfd849'}
SOURCE = {**SOURCE, **P10_2K_NATIVE}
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
A_RECEIPTS = dict(line.split() for line in """shard_P1-1-0-2 4e448ce1bb40d9850f5a08da812c8f858ae98cb0c1c846356150edc0cd5519c1
shard_P1-2-0-16 a173a68493f71c6461891552d982218bfa2b421c2aee122a8e90553be0a52890
shard_P1-3-0-64 a761fe349048e44b11b2e4210e33d50553f1a32d0488d0f67f5ecfebd8c4b29e
shard_P1-3-64-128 d59d07fc9dbcb7fb08ed6f5353ce63c2ef726ccb335d77c0cd67d7ce0fd25461
shard_P1-3-128-192 b71cc7f459a6296d9c428621122b4435cf565732f98b137309e5e43c82156e1a
shard_P1-3-192-256 8458ae6a0291063316e36bfd6f30115a6a6da5c03f23b97f311455dcb62bcedb
shard_P1-3-256-320 7d905c03c7ab219a1a299fbc8702832dcdb265defea8194993ce92fe771248f3
shard_P1-3-320-384 730dfb3f7b6e12fcb148df440fa31b77b256b5537ec7d7e76c0ac00f94ec9844
shard_P1-3-384-448 8ea76065d52fa83092c7853d3bd743c2034475cab2b9dca4d67296f0792aa91f
shard_P1-3-448-512 30ac8d3d359416986e110004a0c370ba5015ece3a972c27ef0e2cc24e69567c1
shard_P2-1-0-2 35a219d3ca0020fb9ecb2cc1165c8222fe11349bde14cea58ccc582a7777de06
shard_P2-2-0-4 6c99614b194930d9c50a74fcc9d143f4db763f096b26323d7806a8afb4fff1c7
shard_P2-2-4-8 ab2bf38aad3c26b78e7df84ab3f42809e3c3348c094aede932f1ffa7e48ea07f
shard_P2-2-8-12 e432890956ffb26a2cd1f64493b4038e316a0eb5e1238bb2cff8568d8d6536cf
shard_P2-2-12-16 19328a22c72799681902c3331628605be4d0512fbd4136d0598580b77dcb81b5
shard_P3-M1-0-1 228b85a5e60de09c092efb6e7ea0b51714e5c94f31d2f09c6fe6f6b14d65d42b
shard_P3-M2-0-1 0c53ce848da39ec80bece9732356f454471d0ad32aa3038fd18d09f5dff71c08
shard_P3-M3-0-1 fbec90612bb2eb7080b929bb886bafac0869b8e7e2653652bbcbd6e47cd0558b
shard_P3-M4-0-1 4e2f2b3a7bcc7be2dfc080cbc8aa8860c405d786ebdab66ef41746ee60fd1953
shard_P3-M5-0-1 071db90b1d1f5c90037b2e1fd8e1f9e341e25e2b026be8e8b587dee43491fa17
shard_P3-M6-0-1 87fb056f44c69984227992ffffb6cb6b3960460a7e3b50e492c15ccc7bded1da
shard_P3-M7-0-1 e1f82dfd11b1dce6548c09c2c3af8a5d1eaf79bf5e1631b51b05ebb9973f04b7
shard_P3-M8-0-1 7fbe467753847f3eb23e2d3e0a78c0030e5b320509e765c0e449ab7c1799536c
metamorphic_rename a7fea0f00fbd9a5cc8711f6d9860086b94c97bae7b9a8f8ca80168bd92556c20
metamorphic_reorder 74be5d61f90115476074c1a587b5d5618753e58e195d97018fb79970034f5e17
metamorphic_duplicate aeebaa0f716d9795475c9e3743d60be532b216307c3451bf2cd8c2d9b9773a61
metamorphic_transpose 9414fef08a127e3bf8e29a3289e34158c30c5857f94545289e1c34f3b7d9de51
metamorphic_depth 9e970f8ee1685c4a69b76ed390d209c632257c94d152ee8885bb3f0073fc903b
metamorphic_isolate 30b5bd2da608a24afc44146ea1d0117f6454d9e3a9e5741e32d054ed35a36c51
metamorphic_ineligible 9414fef08a127e3bf8e29a3289e34158c30c5857f94545289e1c34f3b7d9de51
metamorphic_extend_step a17421b96ad4f48017d783efce7e55ce5a5ed57e1f3356f533e33e4990ddcadb
metamorphic_extend_visited b75cee28f457ac6861855a2dcff9b302e4e5e33b0dd8634735c1907c4cac355b
distinction_tie_parent ee2aca513e7028da173c37252ecd33c29c2df108ed725013cdff2868b91be44f
distinction_duplicate_cap ee2aca513e7028da173c37252ecd33c29c2df108ed725013cdff2868b91be44f
distinction_renamed_parent ee2aca513e7028da173c37252ecd33c29c2df108ed725013cdff2868b91be44f
distinction_transpose_orientation ee2aca513e7028da173c37252ecd33c29c2df108ed725013cdff2868b91be44f
distinction_ineligible_raw_index ee2aca513e7028da173c37252ecd33c29c2df108ed725013cdff2868b91be44f
distinction_isolated_identity ee2aca513e7028da173c37252ecd33c29c2df108ed725013cdff2868b91be44f""".splitlines())
assert len(TRACES) == len(A_RECEIPTS) == 38


def emit(record,label,value):
    record("f2k6b2e_"+label,spec.wire({"baseline":BASE,
        "baseline_report_sha256":REPORT,"production_source_sha256":SOURCE,**value}))


def _assert_current_sources(read):
    from test_oi10_r4c3p6f4c_native_integrity import inverse_source
    raw = {p: read(p) for p in SOURCE}
    assert {p: hashlib.sha256(value).hexdigest() for p, value in raw.items()} == SOURCE
    import test_f2b6_cumulative_extraction_gate as ledger
    for path in P10_2K_NATIVE:
        assert hashlib.sha256(ledger.p10_2k_prior(path)).hexdigest() == P10_2K_PREVIOUS_SOURCE[path]
    previous = inverse_source(P6F4C_ADAPTER_PATH, raw[P6F4C_ADAPTER_PATH])
    assert hashlib.sha256(previous).hexdigest() == P6F4C_HISTORICAL_ADAPTER_SHA256


def pin():
    _assert_current_sources(lambda p: (ROOT/p).read_bytes())


def test_actual_production_source(record_testsuite_property):
    pin()
    from audit_engine.semantic_audit.graph.backend import networkx_traversal as nx
    from audit_engine.semantic_audit.graph.backend import adapter_traversal as ad
    for module,cls,methods in (
        (w,w.GraphTraversalEngine,("_build_adjacency","_candidate_edges","walk")),
        (nx,nx.NetworkXGraphTraversalEngine,("_candidate_edges","walk")),
        (ad,ad.NativeAdapterGraphTraversalEngine,("_build_adjacency","_candidate_edges","walk"))):
        assert module._traversal_kernel is k
        assert Path(module.__file__).resolve().is_relative_to(ROOT)
        for name in methods:
            assert Path(getattr(cls,name).__code__.co_filename).resolve() == Path(module.__file__).resolve()
    assert len(w._binding_policy.expected) == 3 and not hasattr(k,"IndexedRows")
    parsed = ast.parse((ROOT/"graph_engine/algorithms/bounded_traversal.py").read_text())
    assert {n.module for n in ast.walk(parsed) if isinstance(n,ast.ImportFrom)} == {"collections","dataclasses"}
    assert not any(isinstance(n,ast.Import) for n in ast.walk(parsed))
    emit(record_testsuite_property,"actual_source",{"actual_class_bodies":True,"no_overlay":True})


def finite(label,procedure,arg,expected,record):
    pin()
    digest = hashlib.sha256()
    calls = 0
    receipts = []
    def observe(case):
        nonlocal calls
        graph = spec.build_graph(case)
        engine = w.GraphTraversalEngine(graph)
        positions = {id(edge):i for i,edge in enumerate(graph.edges)}
        assert len(positions) == len(case.edges)
        independent,carried,raw,pending = [],[],[],[]
        original_admit,original_finish = w._binding_admit,w._f2k6b_finish_map
        original_effect,original_begin = w.EvidenceRecord.from_edge,k.State.begin

        def finish(mapping):
            result = original_finish(mapping)
            raw.append(tuple(sorted((v,len(rows)) for v,rows in result.items())))
            return result

        def admit(receiver,node,rows):
            assert receiver is engine and w._binding_policy(receiver)
            result = original_admit(receiver,node,rows)
            assert result is rows and type(rows) is k.SealedRows
            expected_rows = tuple((positions[id(e)],n) for e,n in rows)
            actual_rows = tuple((k.token_at(rows,i),n) for i,(e,n) in enumerate(rows))
            assert expected_rows == actual_rows
            independent.append(("candidates",node,expected_rows))
            carried.append(("candidates",node,actual_rows))
            return result

        def begin(state,token,neighbor):
            p = original_begin(state,token,neighbor)
            if p is not None:
                pending.append((state,p))
            return p

        def effect(cls,edge):
            assert len(pending) == 1
            state,p = pending.pop()
            assert state.pending is p and p.token == positions[id(edge)]
            assert engine.graph.edges[p.token] is edge
            value = original_effect(edge)
            independent.append(("effect",positions[id(edge)],value.evidence_id))
            carried.append(("effect",p.token,p.neighbor))
            return value

        with patch.object(w,"_binding_admit",admit),patch.object(
                w,"_f2k6b_finish_map",finish),patch.object(
                k.State,"begin",begin),patch.object(w.EvidenceRecord,"from_edge",classmethod(effect)),patch.object(
                k,"drive",wraps=k.drive) as driver:
            result = engine.walk(case.root,direction=case.direction,relation_types=case.selector,
                max_depth=case.depth,max_steps=case.K,max_visited_nodes=case.B)
        assert not pending and len(raw) == 2 and w._binding_policy(engine)
        assert driver.call_count == 1
        digest.update(spec.wire((case.identity(),carried)).encode()+b"\n")
        calls += 1
        return result,spec.Observation(tuple(independent),*raw)

    with patch.object(spec,"observe",observe):
        procedure(arg,lambda key,value:receipts.append((key,value)))
    assert calls == expected and len(receipts) == 1
    assert receipts[0][0] == "f2k5a_"+label
    actual = hashlib.sha256(receipts[0][1].encode()).hexdigest()
    assert actual == A_RECEIPTS[label] and digest.hexdigest() == TRACES[label]
    emit(record,label,{"walks":calls,"independent_receipt":actual,
        "carried_trace_sha256":digest.hexdigest(),"actual_production":True})


@pytest.mark.parametrize("shard",spec.SHARDS,ids=[spec.shard_name(s) for s in spec.SHARDS])
def test_actual_finite_shard(shard,record_testsuite_property):
    finite("shard_"+spec.shard_name(shard),spec.test_reference_finite_shard,
        shard,len(spec.planned_ids(shard)),record_testsuite_property)


@pytest.mark.parametrize("name",spec.PAIRS)
def test_actual_pair(name,record_testsuite_property):
    finite("metamorphic_"+name,spec.test_metamorphic_pair,name,2,record_testsuite_property)


@pytest.mark.parametrize("name",spec.DISTINCTIONS)
def test_actual_distinction(name,record_testsuite_property):
    finite("distinction_"+name,spec.test_metamorphic_distinction,name,2,record_testsuite_property)


def scripts():
    raw = (ROOT/"tests/structural_organization/test_f2k6b2d2d_operational_qualification.py").read_bytes()
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() == "b830f8587d7d706057e996bee0e9a30b9b367bc7"
    return {n.targets[0].id:ast.literal_eval(n.value) for n in ast.parse(raw).body
        if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)
        and n.targets[0].id in {"NEUTRAL","AUDIT"}}


@pytest.fixture(scope="module")
def installed(tmp_path_factory):
    pin()
    tmp = tmp_path_factory.mktemp("actual-u")
    archive,source = tmp/"source.tar",tmp/"source"
    archive.write_bytes(f1.git("archive","--format=tar","HEAD"))
    f1.unpack_tar(archive,source)
    wheel = f1.build(source,tmp/"wheel","build_wheel")
    with zipfile.ZipFile(wheel) as z:
        assert z.testzip() is None
        assert not any(p.startswith("tests/") for p in z.namelist())
        _assert_current_sources(z.read)
    target,outside = tmp/"installed",tmp/"outside"
    outside.mkdir()
    f1.command([sys.executable,"-I","-m","pip","--isolated","install",
        "--no-index","--no-deps","--target",target,wheel],outside,timeout=240)
    _assert_current_sources(lambda p: (target/p).read_bytes())
    return target,outside,f1.digest(wheel)


def test_installed_identity(installed,record_testsuite_property):
    emit(record_testsuite_property,"installed_identity",{"wheel_sha256":installed[2],
        "committed_members_equal":True,"overlay":False})


def probe(installed,code,args,neutral=True,timeout=60):
    target,outside,_ = installed
    flags = ["-I","-S"] if neutral else ["-I"]
    return json.loads(f1.command([sys.executable,*flags,"-c",scripts()[code],
        target,*args],outside,timeout=timeout))


@pytest.mark.parametrize("family",("chain","star","parallel"))
@pytest.mark.parametrize("n",(64,128,256))
def test_growth(installed,family,n,record_testsuite_property):
    emit(record_testsuite_property,f"growth_{family}_{n}",
        probe(installed,"NEUTRAL",("growth",family,str(n))))


@pytest.mark.parametrize("name",("depth_zero","step_one","visited_one","exact_steps"))
def test_bounds(installed,name,record_testsuite_property):
    emit(record_testsuite_property,"bound_"+name,probe(installed,"NEUTRAL",("bounds",name)))


@pytest.mark.parametrize("name",("provider","sort","seal","effect","finish"))
def test_injected_fault(installed,name,record_testsuite_property):
    emit(record_testsuite_property,"fault_"+name,probe(installed,"NEUTRAL",("fault",name)))


def test_lifetime(installed,record_testsuite_property):
    emit(record_testsuite_property,"retention",probe(installed,"NEUTRAL",("retention",)))


def test_exhaustion(installed,record_testsuite_property):
    emit(record_testsuite_property,"exhaustion",probe(installed,"NEUTRAL",("exhaustion",),timeout=40))


@pytest.mark.parametrize("name",("reference","networkx","scipy","igraph"))
def test_native_boundary(installed,name,record_testsuite_property):
    emit(record_testsuite_property,"audit_"+name,probe(installed,"AUDIT",(name,),neutral=False,timeout=120))


def test_legacy_and_alias(record_testsuite_property):
    from graph_engine.model.semantic_graph import SemanticGraph,SemanticNode,SemanticEdge
    edge = SemanticEdge("a","b","R")
    graph = SemanticGraph(nodes=[SemanticNode("a","N"),SemanticNode("b","N")],edges=[edge,edge])
    engine = w.GraphTraversalEngine(graph)
    tokens = []
    original = k.State.begin
    def begin(state,token,neighbor):
        p = original(state,token,neighbor)
        if p is not None:
            tokens.append(p.token)
        return p
    with patch.object(k.State,"begin",begin):
        answer = engine.walk("a",max_depth=1)
    assert tokens == [0,1] and answer.examined_edges == 2 and len(answer.evidence) == 1
    actual = engine._candidate_edges
    def changed(node,**kwargs):
        rows = actual(node,**kwargs)
        assert type(rows) is list
        rows.append(rows[0])
        return rows
    tokens.clear()
    with patch.object(engine,"_candidate_edges",changed),patch.object(k.State,"begin",begin):
        legacy = engine.walk("a",max_depth=1)
    assert tokens == [None,None,None] and legacy.examined_edges == 3
    assert w._binding_policy(engine)
    emit(record_testsuite_property,"alias_legacy",{"trusted_tokens":[0,1],
        "legacy_tokens":tokens,"legacy_examinations":3})
