"""R3d.1: actual envelope retention and rechecked correspondence, never freshness."""
from dataclasses import FrozenInstanceError
import ast
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.evolution.envelope_catalog import EnvelopeEvidenceCatalog
from audit_engine.semantic_audit.evolution.canonical_admission import read_canonical
from audit_engine.semantic_audit.evolution.intent_replay import encode_bundle

import test_oi10_r1_path_frontier_characterization as r1
import test_oi10_r3c1_identity_order as r3c

REV = "a597f91a5dc5eb09806ac5c749e237cccfb940dd"
ROOT = Path(__file__).resolve().parents[2]


def scope(graph, query, backend="reference"):
    return dict(graph=graph, query=query, semantic_context=r1.CTX,
                backend=backend, producer_revision=REV)


def capture(mode, args):
    fn = canonical.capture_canonical if mode == "canonical" else ordered.capture_ordered
    return fn(**args)


def admit(catalog, raw, mode, args):
    entry = catalog.admit(raw, expected_sha256=v2.sha256(raw), mode=mode, **args)
    assert entry.raw == raw and entry.envelope_sha256 == v2.sha256(raw)
    assert not entry.publication_authorized and not entry.reuse_authorized
    assert not entry.producer_authenticated and not entry.planning_authorized
    return entry


def retrieve(catalog, raw, mode, args):
    return catalog.read(expected_sha256=v2.sha256(raw), mode=mode, **args)


def emit(record, name, **values):
    record("oi10_r3d1_" + name, json.dumps({"planning_authorized": False,
           "reuse_authorized": False, "publication_authorized": False, **values}, sort_keys=True))


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("mode", ("ordered", "canonical"))
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_genuine_catalog_roundtrip(kind, mode, backend, record_testsuite_property):
    left, right = r3c.pair(kind)
    q = r3c.query("path", "catalog-roundtrip-" + kind)
    args = scope(right,q,backend)
    raw = capture(mode,args)
    approved = [v2.sha256(raw)]
    catalog = EnvelopeEvidenceCatalog(approved)
    approved.clear()  # immutable constructor-time policy snapshot
    entry = admit(catalog,raw,mode,args)
    assert admit(catalog,raw,mode,args) is entry and len(catalog)==1
    # Reading checks actual bytes and expected scope without computing.
    with patch.object(ordered,"capture_ordered",side_effect=AssertionError("unexpected execution")), \
         patch.object(canonical,"capture_canonical",side_effect=AssertionError("unexpected execution")), \
         patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected execution")):
        assert retrieve(catalog,raw,mode,args) is entry
        with pytest.raises(ordered.OrderedBindingError):
            retrieve(catalog,raw,mode,scope(left,q,backend))
    with pytest.raises(FrozenInstanceError):
        entry.raw = b"changed"
    assert catalog.digests_for_analysis_alias(entry.analysis_alias)==(entry.envelope_sha256,)
    assert len(catalog)==1 and retrieve(catalog,raw,mode,args)==entry
    nested=json.loads(raw)
    if mode=="canonical":
        assert entry.computation_sha256==nested["computation_sha256"]
        assert entry.source_binding_sha256==nested["source_binding_sha256"]
        nested=nested["ordered_capture"]
    else:
        assert entry.computation_sha256==entry.source_binding_sha256==nested["binding_sha256"]
    receipt=nested["capture"]["receipt"]
    assert entry.receipt_sha256==v2.sha256(v2._wire(receipt))
    assert entry.result_sha256==v2.sha256(v2._wire(nested["capture"]["result"]))
    assert entry.attempt_id==receipt["attempt_id"]
    field="edge_attributes" if kind=="attributes" else "edge_metadata"
    assert nested["capture"]["result"]["evidence"][0]["provenance"][field]=={
        "variant":1 if mode=="canonical" else 2}
    emit(record_testsuite_property,kind+"_"+mode+"_"+backend,
         mode=mode, envelope=entry.envelope_sha256, computation=entry.computation_sha256,
         source=entry.source_binding_sha256, receipt=entry.receipt_sha256,
         result=entry.result_sha256, immutable=True, exact_read=True, wrong_source_refused=True)


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("mode", ("ordered","canonical"))
def test_same_alias_distinct_source_and_attempt(mode,backend,record_testsuite_property):
    left,right=r3c.pair("attributes")
    q=r3c.query("path","catalog-alias")
    args=[scope(g,q,backend) for g in (left,right)]
    raws=[capture(mode,a) for a in args]
    cat=EnvelopeEvidenceCatalog([v2.sha256(raw) for raw in raws])
    a,b=[admit(cat,raw,mode,s) for raw,s in zip(raws,args)]
    assert a.analysis_alias==b.analysis_alias
    assert a.source_binding_sha256!=b.source_binding_sha256
    assert a.attempt_id!=b.attempt_id and a.receipt_sha256!=b.receipt_sha256
    assert (a.computation_sha256==b.computation_sha256) is (mode=="canonical")
    assert (a.result_sha256==b.result_sha256) is (mode=="canonical")
    assert cat.digests_for_analysis_alias(a.analysis_alias)==tuple(sorted([a.envelope_sha256,b.envelope_sha256]))
    assert len(cat)==2
    for raw,s,entry in zip(raws,args,(a,b)):
        assert retrieve(cat,raw,mode,s)==entry
    with pytest.raises(ordered.OrderedBindingError,match="catalog_unapproved"):
        cat.read(expected_sha256=a.analysis_alias,mode=mode,**args[0])
    emit(record_testsuite_property,"alias_"+mode+"_"+backend, entries=2,
         same_alias=True, computation_equal=mode=="canonical", result_equal=mode=="canonical",
         distinct_source=True, alias_selects_no_artifact=True)


@pytest.mark.parametrize("kind", ("wrong_mode","wrong_source","wrong_query","wrong_context",
                                  "wrong_backend","wrong_revision","unapproved","unknown","tamper","v2_only"))
def test_refusal_is_nonmutating(kind,record_testsuite_property):
    left,right=r3c.pair("attributes")
    q=r3c.query("path","catalog-refusal")
    args=scope(right,q)
    raw=capture("canonical",args)
    key=v2.sha256(raw)
    cat=EnvelopeEvidenceCatalog([key])
    mode="canonical"
    bad=dict(args)
    if kind=="unknown":
        with pytest.raises(ordered.OrderedBindingError,match="catalog_unknown"):
            retrieve(cat,raw,mode,args)
    elif kind=="v2_only":
        inner=v2.capture_analysis(right,q,semantic_context=r1.CTX,backend="reference")
        old=encode_bundle(inner)
        cat=EnvelopeEvidenceCatalog([v2.sha256(old)])
        with pytest.raises(ordered.OrderedBindingError,match="canonical_envelope_schema"):
            admit(cat,old,mode,args)
    else:
        if kind=="wrong_mode":
            mode="ordered"
        elif kind=="wrong_source":
            bad["graph"]=left
        elif kind=="wrong_query":
            bad["query"]=r3c.query("path","other-catalog-query")
        elif kind=="wrong_context":
            bad["semantic_context"]=SemanticContext(analysis_contract_version="custom/v3")
        elif kind=="wrong_backend":
            bad["backend"]="networkx"
        elif kind=="wrong_revision":
            bad["producer_revision"]="f"*40
        elif kind=="unapproved":
            cat=EnvelopeEvidenceCatalog([])
        elif kind=="tamper":
            raw+=b" "
        with pytest.raises(ordered.OrderedBindingError):
            cat.admit(raw,expected_sha256=key,mode=mode,**bad)
    assert len(cat)==0 and cat.digests_for_analysis_alias("anything")==()
    emit(record_testsuite_property,"refusal_"+kind, refused=True, retained_entries=0)


@pytest.mark.parametrize("backend",r3c.BACKENDS)
def test_label_only_ordered_wrapper_not_canonical_evidence(backend,record_testsuite_property):
    left,right=r3c.pair("attributes")
    q=r3c.query("path","catalog-label")
    args=scope(right,q,backend)
    good=capture("canonical",args)
    label_args=dict(args,semantic_context=canonical.canonical_context(r1.CTX))
    label=ordered.capture_ordered(**label_args)
    assert json.loads(label)["capture"]["result"]["evidence"][0]["provenance"]["edge_attributes"]=={"variant":2}
    assert json.loads(good)["ordered_capture"]["capture"]["result"]["analysis_id"]==json.loads(label)["capture"]["result"]["analysis_id"]
    cat=EnvelopeEvidenceCatalog([v2.sha256(good),v2.sha256(label)])
    entry=admit(cat,good,"canonical",args)
    with pytest.raises(ordered.OrderedBindingError,match="catalog_context_scope"):
        admit(cat,label,"ordered",label_args)
    with pytest.raises(ordered.OrderedBindingError,match="canonical_envelope_schema"):
        admit(cat,label,"canonical",args)
    assert len(cat)==1 and retrieve(cat,good,"canonical",args)==entry
    emit(record_testsuite_property,"label_"+backend, genuine_retained=True,
         label_only_refused=True, same_legacy_alias=True)


@pytest.mark.parametrize("backend",r3c.BACKENDS)
def test_independently_approved_reframing_same_attempt_refused(backend,record_testsuite_property):
    left,right=r3c.pair("attributes")
    q=r3c.query("path","catalog-reframing")
    a,b=scope(left,q,backend),scope(right,q,backend)
    raw=capture("canonical",a)
    other=capture("canonical",b)
    av,bv=json.loads(raw),json.loads(other)
    bv["ordered_capture"]=av["ordered_capture"]
    bv["ordered_capture_sha256"]=av["ordered_capture_sha256"]
    reframed=v2._wire(bv)
    # Independent approval is intentionally synthetic: the existing reader
    # checks correspondence, not historical source authentication.
    read_canonical(reframed,expected_sha256=v2.sha256(reframed),**b)
    cat=EnvelopeEvidenceCatalog([v2.sha256(raw),v2.sha256(reframed),v2.sha256(other)])
    original=admit(cat,raw,"canonical",a)
    with pytest.raises(ordered.OrderedBindingError,match="catalog_attempt_collision"):
        admit(cat,reframed,"canonical",b)
    assert len(cat)==1
    second=admit(cat,other,"canonical",b)
    assert second.attempt_id!=original.attempt_id and len(cat)==2
    assert retrieve(cat,raw,"canonical",a)==original
    emit(record_testsuite_property,"attempt_"+backend, synthetic_approval=True,
         standalone_correspondence_accepted=True, duplicate_attempt_refused=True, genuine_attempts=2)


@pytest.mark.parametrize("limit",("entries","bytes"))
def test_capacity_refuses_without_discarding_history(limit,record_testsuite_property):
    left,right=r3c.pair("attributes")
    q=r3c.query("path","catalog-capacity")
    a,b=scope(left,q),scope(right,q)
    raw,other=capture("canonical",a),capture("canonical",b)
    bounds={"max_entries":1} if limit=="entries" else {"max_bytes":max(len(raw),len(other))}
    cat=EnvelopeEvidenceCatalog([v2.sha256(raw),v2.sha256(other)],**bounds)
    first=admit(cat,raw,"canonical",a)
    assert admit(cat,raw,"canonical",a)==first
    with pytest.raises(ordered.OrderedBindingError,match="catalog_"+("entry" if limit=="entries" else "byte")+"_limit"):
        admit(cat,other,"canonical",b)
    assert len(cat)==1 and retrieve(cat,raw,"canonical",a)==first
    emit(record_testsuite_property,"capacity_"+limit, refused=True, history_retained=True)


def test_catalog_structure_and_configuration_boundary():
    for approvals in ("a"*64, b"a"*64, iter(["a"*64]), [1], ["A"*64]):
        with pytest.raises(ordered.OrderedBindingError):
            EnvelopeEvidenceCatalog(approvals)
    for limits in ({"max_entries":True},{"max_entries":0},{"max_bytes":False},{"max_bytes":2**31}):
        with pytest.raises(ordered.OrderedBindingError):
            EnvelopeEvidenceCatalog([],**limits)
    tree=ast.parse((ROOT / "audit_engine/semantic_audit/evolution/envelope_catalog.py").read_bytes())
    imports=[n.module or "" for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
    assert not any(any(token in name for token in ("reverification","propagation","intent_execution","memory","replay")) for name in imports)
    calls={n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
    assert not calls & {"capture_analysis","capture_ordered","capture_canonical","execute","analyze"}
    assert not hasattr(EnvelopeEvidenceCatalog,"get")
