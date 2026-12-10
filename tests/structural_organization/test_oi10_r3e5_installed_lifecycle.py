"""Parent-side independent byte checks for the R3e.5 installed campaign."""
import copy
import hashlib
import json

import pytest

FLAGS = ("publication_authorized", "reuse_authorized", "producer_authenticated",
         "planning_authorized", "incremental_coverage_established", "execution_authorized",
         "currentness_established")


def wire(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False).encode("ascii")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(wire(value))


def check_approval(a, archive, raw):
    assert a["archive"] == archive
    assert sha(raw) == archive["archive_sha256"] and len(raw) == archive["size"]
    obj = json.loads(raw)
    assert digest(obj["link"]) == archive["expected_link_sha256"]
    assert digest(obj["predecessor"]) == archive["expected_predecessor_sha256"]
    for key in ("admission_request", "admission", "preparation_request", "preparation", "lifecycle_request"):
        assert digest(a[key]) == a[key + "_sha256"]
        assert all(a[key][f] is False for f in FLAGS)
    ar, ad, pr, pv, lr = (a[k] for k in ("admission_request", "admission", "preparation_request",
                                         "preparation", "lifecycle_request"))
    assert ar["expected_archive_sha256"] == ad["archive_sha256"] == pr["archive_sha256"] == archive["archive_sha256"]
    assert ar["expected_link_sha256"] == ad["link_sha256"] == pr["link_sha256"] == archive["expected_link_sha256"]
    assert ar["expected_predecessor_sha256"] == ad["predecessor_sha256"] == pr["predecessor_sha256"] == archive["expected_predecessor_sha256"]
    assert ar["selection_mode"] == pr["selection_mode"] == pv["selection_mode"] == a["selection"]
    assert ad["request_sha256"] == pr["admission_request_sha256"] == pv["admission_request_sha256"] == a["admission_request_sha256"]
    assert pr["admission_sha256"] == pv["admission_sha256"] == a["admission_sha256"]
    assert ar["expected_requirements_sha256"] == ad["requirements_sha256"] == pr["requirements_sha256"] == a["requirements_sha256"]
    assert ad["requirements"] == pv["requirements"]
    assert digest(ad["requirements"]) == a["requirements_sha256"]
    assert pv["request_sha256"] == lr["preparation_request_sha256"] == a["preparation_request_sha256"]
    assert lr["preparation_sha256"] == a["preparation_sha256"] and lr["preparation_request"] == pr
    assert lr["max_verifier_invocations"] == 1 and lr["historical_lifecycle_mutation_permitted"] is False
    assert ad["predecessor_descriptor"] == obj["link"]["predecessor"]
    assert ad["successor_descriptor"] == pv["successor_descriptor"] == obj["link"]["successor"]
    predecessor = obj["predecessor"]
    if archive["mode"] == "canonical":
        predecessor = predecessor["ordered_capture"]
    assert predecessor["capture"]["result"] == ar["artifacts"][0]
    successor = obj["successor"]
    if successor is None:
        assert pr["successor_envelope_sha256"] is pr["successor_result_sha256"] is pv["successor_result"] is None
    else:
        assert digest(successor) == pr["successor_envelope_sha256"]
        if archive["mode"] == "canonical":
            successor = successor["ordered_capture"]
        assert successor["capture"]["result"] == pv["successor_result"]
        assert digest(pv["successor_result"]) == pr["successor_result_sha256"]
    candidate = pv["candidate_obligation"]
    assert pv["candidate_obligation_sha256"] == (None if candidate is None else digest(candidate))
    ids = {x[k] for x, k in zip(ar["artifacts"], ("analysis_id", "receipt_id", "finding_id"))}
    assert len(ids) == 3 and set(pv["unresolved_artifact_ids"]) == ids
    assert {row["artifact_id"] for row in pv["responsibilities"]} == ids
    assert all(row["responsibility_discharged"] is False for row in pv["responsibilities"])


def check_readback(row, anchor):
    v = row["record"]
    assert digest(v) == row["evidence_sha256"]
    assert v["request_sha256"] == anchor["lifecycle_request_sha256"]
    assert v["preparation_sha256"] == anchor["preparation_sha256"]
    assert v["preparation_request_sha256"] == anchor["preparation_request_sha256"]
    assert v["preparation"] == anchor["preparation"]
    assert all(v[f] is False for f in FLAGS)
    assert v["historical_lifecycle_mutated"] is False
    assert row["calls"][0] == v["verification_service_invocations"] in (0,1)
    assert v["unresolved_artifact_ids"] == anchor["preparation"]["unresolved_artifact_ids"]
    assert v["unresolved_local_execution_ids"] == [
        r["artifact_id"] for r in v["responsibilities"] if not r["local_execution_resolved"]]
    extra = {"local_execution_resolved", "local_execution_status", "local_execution_reason", "reconciliation"}
    assert [{k: val for k,val in r.items() if k not in extra} for r in v["responsibilities"]] == anchor["preparation"]["responsibilities"]
    assert all(not r["responsibility_discharged"] for r in v["responsibilities"])
    assert v["successor_result_sha256"] == anchor["preparation_request"]["successor_result_sha256"]
    assert v["candidate_obligation_sha256"] == anchor["preparation"]["candidate_obligation_sha256"]
    for key in ("receipt","finding"):
        assert v[key + "_sha256"] == (None if v[key] is None else digest(v[key]))
    assert len(v["invocation_id"]) == 32 and int(v["invocation_id"],16) >= 0


def same_archive_projection(row):
    """Only invocation ID and the digest containing it may differ."""
    return {**{k:v for k,v in row.items() if k not in ("record","evidence_sha256")},
            "record": {k:v for k,v in row["record"].items() if k!="invocation_id"}}


def independent_writer_projection(row):
    """Explicit semantic projection; archive/approval identities are not equal.

    Preserve exact result and candidate, all review rows and both baseline
    plans, actual receipt/rule/finding bytes and all reconciliation outcomes.
    """
    v = row["record"]
    pv = v["preparation"]
    return {
        **{k:row[k] for k in ("mode","backend","case","selection","calls")},
        **{k:v[k] for k in ("status","reason","last_stage","verification_service_invocations",
            "runtime_descriptor_verified","working_graph_sha256","successor_result_sha256",
            "candidate_obligation_sha256","receipt","receipt_sha256","rule_evaluation",
            "finding","finding_sha256","responsibilities","unresolved_local_execution_ids",
            "unresolved_artifact_ids","historical_lifecycle_mutated","downstream_provenance",*FLAGS)},
        "successor_result":pv["successor_result"], "candidate_obligation":pv["candidate_obligation"],
        "verifier_descriptor":pv["verifier_descriptor"], "transition_status":pv["transition_status"],
        "successor_analysis_status":pv["successor_analysis_status"],
        "baseline":pv["requirements"]["baseline"], "review_rows":pv["requirements"]["requirements"],
    }


@pytest.mark.parametrize("fault", ("none","rehashed_request","rehashed_successor","rehashed_responsibility"))
def test_parent_anchor_and_readback_checks(fault, tmp_path):
    # Source-side independent controls for the parent predicates. The installed
    # campaign itself runs outside the checkout without importing pytest.
    import oi10_r3d5_installed_probe as prior
    import oi10_r3e5_installed_probe as probe
    commit = "25b2d0eb8fbf7888eea4a229fcbd00c7c6e91a04"
    archive = prior.produce_one(tmp_path,"canonical","reference","order",commit)
    raw = (tmp_path / (archive["archive_sha256"]+".json")).read_bytes()
    a = probe.propose(tmp_path,archive,commit,probe.replay.ReplaySelectionMode.EXACT_IDS)
    check_approval(a,archive,raw)
    row = probe.read_case(tmp_path,a,commit)
    check_readback(row,a)
    if fault == "none":
        again = probe.read_case(tmp_path,a,commit)
        check_readback(again,a)
        assert row["record"]["invocation_id"] != again["record"]["invocation_id"]
        assert row["evidence_sha256"] != again["evidence_sha256"]
        assert same_archive_projection(row) == same_archive_projection(again)
        assert independent_writer_projection(row) == independent_writer_projection(again)
    elif fault == "rehashed_request":
        bad = copy.deepcopy(a)
        bad["lifecycle_request"]["max_verifier_invocations"] = 2
        bad["lifecycle_request_sha256"] = digest(bad["lifecycle_request"])
        with pytest.raises(AssertionError):
            check_approval(bad,archive,raw)
    elif fault == "rehashed_successor":
        bad = copy.deepcopy(a)
        bad["preparation"]["successor_result"]["metadata"]["substituted"] = True
        bad["preparation_sha256"] = digest(bad["preparation"])
        bad["lifecycle_request"]["preparation_sha256"] = bad["preparation_sha256"]
        bad["lifecycle_request_sha256"] = digest(bad["lifecycle_request"])
        with pytest.raises(AssertionError):
            check_approval(bad,archive,raw)
    else:
        bad = copy.deepcopy(row)
        bad["record"]["responsibilities"].pop()
        bad["evidence_sha256"] = digest(bad["record"])
        with pytest.raises(AssertionError):
            check_readback(bad,a)
