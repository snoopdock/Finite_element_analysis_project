"""R4.3b: pinned additional operational regression scope and independent collection.

This does not run an unfiltered tests/ collection. It checks the exact
additional module set and collects its real node IDs in a separate process,
to be matched to the encompassing run's actual JUnit identities at acceptance.
"""
import ast
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import yaml

ROOT=Path(__file__).resolve().parents[2]
ADDITIONAL={
    "tests/semantic_audit_orchestration/test_adaptive_contracts_boundaries.py": [
        "35353360415608c9521bdc758c163aa2f1cd9466",
        4
    ],
    "tests/semantic_audit_orchestration/test_adaptive_replanning.py": [
        "bcc41eee2609ead4dbee2f4e225dbebb0322ffd7",
        8
    ],
    "tests/semantic_audit_orchestration/test_adaptive_session.py": [
        "6d851a55fafeb1afd5f594fb5707e80e5194e176",
        7
    ],
    "tests/semantic_audit_orchestration/test_execution.py": [
        "50397de860fb408daaf01a804df4f3be5bc13c2b",
        7
    ],
    "tests/semantic_audit_orchestration/test_models_profiles.py": [
        "a1e6692d9488e56c143c0159c135a5fb8480e290",
        9
    ],
    "tests/semantic_audit_orchestration/test_planner.py": [
        "6e3e8d556554a0915862330cd53199492c62f19a",
        12
    ],
    "tests/semantic_audit_orchestration/test_registry_boundaries.py": [
        "10baa92a078a5d8e0b746396bdabdbc8b070d92d",
        3
    ],
    "tests/semantic_audit_orchestration/test_serialization_contracts.py": [
        "35f8d5485eb8b575ac30d6f359d212709bbcc9c5",
        2
    ],
    "tests/semantic_domain_verification/test_candidate_promotion.py": [
        "c836758047e186510f5d339a822f54c0efc5ea3d",
        12
    ],
    "tests/semantic_domain_verification/test_domain_rule_loader.py": [
        "2ff34f54b7b7355043b0bc22872e4e4b4cb83930",
        4
    ],
    "tests/semantic_domain_verification/test_g311_architecture_boundaries.py": [
        "660c2fe8cad0739b8eb0d909e2ef9a68c54c78ff",
        3
    ],
    "tests/semantic_verification/test_architecture_boundaries.py": [
        "2b1a35832d9f61eb05f9916af85bb94a7ed86b76",
        4
    ],
    "tests/semantic_verification/test_candidate_knowledge.py": [
        "aae1d5cec6ce6091fdb56cef82d3d316aaf1573a",
        3
    ],
    "tests/semantic_verification/test_contract_verifier.py": [
        "81f32adb53bdc399e337944d9a342aeb9d344833",
        4
    ],
    "tests/semantic_verification/test_corroboration_verifier.py": [
        "bf49f5de2d96d0629dd3dd9e9db7e2d1f9406bff",
        3
    ],
    "tests/semantic_verification/test_findings.py": [
        "cd23eb9d66b00a006b051ab7aae3eaf9e811a2e8",
        6
    ],
    "tests/semantic_verification/test_obligations.py": [
        "15f0085d7e68c916e2938a5122ca2418746ef5ce",
        7
    ],
    "tests/semantic_verification/test_rules.py": [
        "94beede2a3a0569b444ec3bc0ac06ce11afe3d50",
        7
    ],
    "tests/semantic_verification/test_serialization_contracts.py": [
        "f7ce3f2fe4627e3bae4854ce2a914851142c48a5",
        4
    ],
    "tests/semantic_verification/test_verification_service_receipts.py": [
        "80a359fd877cba6c03c617b01380e90e78abb6da",
        9
    ]
}
FIXTURES={
    "tests/semantic_audit_orchestration/conftest.py":"2cf12bd7cd904420cd085592af9d09b81de80e14",
    "tests/semantic_domain_verification/conftest.py":"031490a5207c806273c6fd142459b9b042f9fea3",
    "tests/semantic_verification/conftest.py":"d7cfd217019d5c27a92b243920378058338d1e0c",
    "pyproject.toml":"544652a120410c415c21924aa74bf6bd1e895661",
}
DEFERRED={
    "tests":68,  # Direct children, not only modules in subdirectories.
    "tests/ae01":1,
    "tests/semantic_audit":107,
    "tests/semantic_graph":112,
    "tests/semantic_high_assurance":46,
    "tests/structural_organization":29,
}


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)


def profile(name):
    return yaml.safe_load(git("show","HEAD:validation/profiles/"+name+".yaml"))


def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()


def test_bounded_operational_regression_collection(record_testsuite_property):
    prior=profile("G3.0.72")
    current=profile("G3.0.73")
    target=current["target_tests"]
    own="tests/structural_organization/test_oi09_r4_3b_regression_scope.py"
    assert target==prior["target_tests"]+list(ADDITIONAL)+[own]
    assert len(target)==len(set(target))==108
    assert current["regression"]==prior["regression"] and not current["regression"]["enabled"]
    tree=git("ls-tree","-r","-z","--full-tree","HEAD")
    tracked={}
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        meta,path=entry.split(b"\t",1)
        mode,kind,oid=meta.decode().split()
        if kind=="blob":
            tracked[path.decode()]=oid
    assert all(p in tracked for p in target)
    modules={p for p in tracked if p.startswith("tests/") and p.endswith(".py")
             and (Path(p).name.startswith("test_") or Path(p).name.endswith("_test.py"))}
    # Retain exact R4.3b inventory while explicitly accounting for the next gate.
    added_gate="tests/structural_organization/test_oi10_r1_path_frontier_characterization.py"
    next_profile=profile("G3.0.74")
    assert next_profile["target_tests"]==target+[added_gate]
    conservative_gate="tests/structural_organization/test_oi10_r2_conservative_path.py"
    conservative_profile=profile("G3.0.75")
    assert conservative_profile["target_tests"]==next_profile["target_tests"]+[conservative_gate]
    certificate_gate="tests/structural_organization/test_oi10_r3a_frontier_certificate.py"
    certificate_profile=profile("G3.0.76")
    assert certificate_profile["target_tests"]==conservative_profile["target_tests"]+[certificate_gate]
    transition_gate="tests/structural_organization/test_oi10_r3b_frontier_transition.py"
    transition_profile=profile("G3.0.77")
    assert transition_profile["target_tests"]==certificate_profile["target_tests"]+[transition_gate]
    order_gate="tests/structural_organization/test_oi10_r3c1_identity_order.py"
    order_profile=profile("G3.0.78")
    assert order_profile["target_tests"]==transition_profile["target_tests"]+[order_gate]
    contract_gate="tests/structural_organization/test_oi10_r3c2_identity_contract.py"
    contract_profile=profile("G3.0.79")
    assert contract_profile["target_tests"]==order_profile["target_tests"]+[contract_gate]
    decision_gate="tests/structural_organization/test_oi10_r3c3_remediation_decision.py"
    decision_profile=profile("G3.0.80")
    assert decision_profile["target_tests"]==contract_profile["target_tests"]+[decision_gate]
    ordered_gate="tests/structural_organization/test_oi10_r3c4a_ordered_capture.py"
    ordered_profile=profile("G3.0.81")
    assert ordered_profile["target_tests"]==decision_profile["target_tests"]+[ordered_gate]
    correction_profile=profile("G3.0.82")
    assert correction_profile["target_tests"]==ordered_profile["target_tests"]
    assert correction_profile["regression"]==ordered_profile["regression"]
    canonical_gate="tests/structural_organization/test_oi10_r3c4b_canonical_capture.py"
    canonical_profile=profile("G3.0.83")
    assert canonical_profile["target_tests"]==correction_profile["target_tests"]+[canonical_gate]
    assert canonical_profile["regression"]==correction_profile["regression"]
    qualification_gate="tests/structural_organization/test_oi10_r3c5_system_qualification.py"
    qualification_profile=profile("G3.0.84")
    assert qualification_profile["target_tests"]==canonical_profile["target_tests"]+[qualification_gate]
    assert qualification_profile["regression"]==canonical_profile["regression"]
    catalog_gate="tests/structural_organization/test_oi10_r3d1_envelope_catalog.py"
    catalog_profile=profile("G3.0.85")
    assert catalog_profile["target_tests"]==qualification_profile["target_tests"]+[catalog_gate]
    assert catalog_profile["regression"]==qualification_profile["regression"]
    replay_gate="tests/structural_organization/test_oi10_r3d2_envelope_replay.py"
    replay_profile=profile("G3.0.86")
    assert replay_profile["target_tests"]==catalog_profile["target_tests"]+[replay_gate]
    assert replay_profile["regression"]==catalog_profile["regression"]
    archive_gate="tests/structural_organization/test_oi10_r3d3_envelope_archive.py"
    archive_profile=profile("G3.0.87")
    assert archive_profile["target_tests"]==replay_profile["target_tests"]+[archive_gate]
    assert archive_profile["regression"]==replay_profile["regression"]
    planning_gate="tests/structural_organization/test_oi10_r3d4_envelope_planning.py"
    planning_profile=profile("G3.0.88")
    assert planning_profile["target_tests"]==archive_profile["target_tests"]+[planning_gate]
    assert planning_profile["regression"]==archive_profile["regression"]
    integration_gate="tests/structural_organization/test_oi10_r3d5_integration_qualification.py"
    integration_profile=profile("G3.0.89")
    assert integration_profile["target_tests"]==planning_profile["target_tests"]+[integration_gate]
    assert integration_profile["regression"]==planning_profile["regression"]
    consumer_gate="tests/structural_organization/test_oi10_r3e1_consumer_boundary.py"
    consumer_profile=profile("G3.0.90")
    assert consumer_profile["target_tests"]==integration_profile["target_tests"]+[consumer_gate]
    assert consumer_profile["regression"]==integration_profile["regression"]
    admission_gate="tests/structural_organization/test_oi10_r3e2_envelope_admission.py"
    admission_profile=profile("G3.0.91")
    assert admission_profile["target_tests"]==consumer_profile["target_tests"]+[admission_gate]
    assert admission_profile["regression"]==consumer_profile["regression"]
    preparation_gate="tests/structural_organization/test_oi10_r3e3_envelope_preparation.py"
    preparation_profile=profile("G3.0.92")
    assert preparation_profile["target_tests"]==admission_profile["target_tests"]+[preparation_gate]
    assert preparation_profile["regression"]==admission_profile["regression"]
    lifecycle_gate="tests/structural_organization/test_oi10_r3e4_envelope_lifecycle.py"
    lifecycle_profile=profile("G3.0.93")
    assert lifecycle_profile["target_tests"]==preparation_profile["target_tests"]+[lifecycle_gate]
    assert lifecycle_profile["regression"]==preparation_profile["regression"]
    detached_gate="tests/structural_organization/test_oi10_r3e5_installed_lifecycle.py"
    detached_profile=profile("G3.0.94")
    assert detached_profile["target_tests"]==lifecycle_profile["target_tests"]+[detached_gate]
    assert detached_profile["regression"]==lifecycle_profile["regression"]
    route_gate="tests/structural_organization/test_oi10_r4b_envelope_route_assessment.py"
    route_profile=profile("G3.0.95")
    assert route_profile["target_tests"]==detached_profile["target_tests"]+[route_gate]
    assert route_profile["regression"]==detached_profile["regression"]
    model_gate="tests/structural_organization/test_oi10_r4c1_approval_reservation_model.py"
    model_profile=profile("G3.0.96")
    assert model_profile["target_tests"]==route_profile["target_tests"]+[model_gate]
    assert model_profile["regression"]==route_profile["regression"]
    journal_gate="tests/structural_organization/test_oi10_r4c2a_sqlite_journal.py"
    journal_profile=profile("G3.0.97")
    assert journal_profile["target_tests"]==model_profile["target_tests"]+[journal_gate]
    assert journal_profile["regression"]==model_profile["regression"]
    bound_gate="tests/structural_organization/test_oi10_r4c2b1_envelope_journal_admission.py"
    bound_profile=profile("G3.0.98")
    assert bound_profile["target_tests"]==journal_profile["target_tests"]+[bound_gate]
    assert bound_profile["regression"]==journal_profile["regression"]
    terminal_gate="tests/structural_organization/test_oi10_r4c2b2_terminal_evidence.py"
    terminal_profile=profile("G3.0.99")
    assert terminal_profile["target_tests"]==bound_profile["target_tests"]+[terminal_gate]
    assert terminal_profile["regression"]==bound_profile["regression"]
    checkpoint_gate="tests/structural_organization/test_oi10_r4c2c1_checkpoint_intent.py"
    checkpoint_profile=profile("G3.0.100")
    assert checkpoint_profile["target_tests"]==terminal_profile["target_tests"]+[checkpoint_gate]
    assert checkpoint_profile["regression"]==terminal_profile["regression"]
    full_checkpoint_gate="tests/structural_organization/test_oi10_r4c2c2_full_checkpoint.py"
    full_checkpoint_profile=profile("G3.0.101")
    assert full_checkpoint_profile["target_tests"]==checkpoint_profile["target_tests"]+[full_checkpoint_gate]
    assert full_checkpoint_profile["regression"]==checkpoint_profile["regression"]
    promotion_profile=profile("G3.0.102")
    assert promotion_profile["target_tests"]==full_checkpoint_profile["target_tests"]
    assert promotion_profile["regression"]=={"enabled": True,"path":"tests/"}
    p6c_gate="tests/structural_organization/test_oi10_r4c3p6c_construction_index.py"
    p6c_profile=profile("G3.0.106")
    assert p6c_profile["target_tests"]==profile("G3.0.105")["target_tests"]+[p6c_gate]
    assert p6c_profile["regression"]==profile("G3.0.105")["regression"]
    p6d_gate="tests/structural_organization/test_oi10_r4c3p6d_fingerprint_ordering.py"
    p6d_profile=profile("G3.0.107")
    assert p6d_profile["target_tests"]==p6c_profile["target_tests"]+[p6d_gate]
    assert p6d_profile["regression"]==p6c_profile["regression"]
    p6e_gate="tests/structural_organization/test_oi10_r4c3p6e_migration_and_guards.py"
    p6e_profile=profile("G3.0.108")
    assert p6e_profile["target_tests"]==p6d_profile["target_tests"]+[p6e_gate]
    assert p6e_profile["regression"]==p6d_profile["regression"]
    p6e3_gate="tests/structural_organization/test_oi10_r4c3p6e3_snapshot_witness.py"
    p6e3_profile=profile("G3.0.109")
    assert p6e3_profile["target_tests"]==p6e_profile["target_tests"]+[p6e3_gate]
    assert p6e3_profile["regression"]==p6e_profile["regression"]
    p6f3_gate="tests/structural_organization/test_oi10_r4c3p6f3_neutral_integrity.py"
    p6f3_profile=profile("G3.0.110")
    assert p6f3_profile["target_tests"]==p6e3_profile["target_tests"]+[p6f3_gate]
    assert p6f3_profile["regression"]==p6e3_profile["regression"]
    p6f3a_gate="tests/structural_organization/test_oi10_r4c3p6f3a_packaging_contract.py"
    p6f3a_profile=profile("G3.0.111")
    assert p6f3a_profile["target_tests"]==p6f3_profile["target_tests"]+[p6f3a_gate]
    assert p6f3a_profile["regression"]==p6f3_profile["regression"]
    p6f4b_gate="tests/structural_organization/test_oi10_r4c3p6f4b_outer_integrity.py"
    p6f4b_profile=profile("G3.0.112")
    assert p6f4b_profile["target_tests"]==p6f3a_profile["target_tests"]+[p6f4b_gate]
    assert p6f4b_profile["regression"]==p6f3a_profile["regression"]
    p6f4b1_gate="tests/structural_organization/test_oi10_r4c3p6f4b1_consumer_ledger.py"
    p6f4b1_profile=profile("G3.0.113")
    assert p6f4b1_profile["target_tests"]==p6f4b_profile["target_tests"]+[p6f4b1_gate]
    assert p6f4b1_profile["regression"]==p6f4b_profile["regression"]
    p6f4c_gate="tests/structural_organization/test_oi10_r4c3p6f4c_native_integrity.py"
    p6f4c_profile=profile("G3.0.114")
    assert p6f4c_profile["target_tests"]==p6f4b1_profile["target_tests"]+[p6f4c_gate]
    assert p6f4c_profile["regression"]==p6f4b1_profile["regression"]
    # P7.1a extends the current scope by exactly one declared targeted module.
    # Reconstruct the original P6f scope before executing its unchanged checks.
    p7_1a_gate="tests/structural_organization/test_oi10_p7_1a_constructor_census.py"
    p7_1a_profile=profile("G3.0.115")
    assert p7_1a_profile["target_tests"]==p6f4c_profile["target_tests"]+[p7_1a_gate]
    assert p7_1a_profile["regression"]==p6f4c_profile["regression"]
    assert p7_1a_gate not in p6f4c_profile["target_tests"]
    # P8.2b's dedicated live test does not belong to the historic central
    # regression campaign. Bind both populations to the exact predecessor.
    import importlib.util
    gate_path=ROOT/"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py"
    spec=importlib.util.spec_from_file_location("p8_2b1_regression_gate",gate_path)
    gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)
    _,_,live_modules,historical_modules=gate.p8_2b1_population_projection(gate.tree_rows())
    _,_,current_modules,accepted_modules=gate.p8_2c_population_projection(gate.tree_rows())
    assert modules==current_modules and accepted_modules==live_modules
    new_dedicated=current_modules-accepted_modules
    assert len(new_dedicated)==1 and new_dedicated.isdisjoint(p7_1a_profile["target_tests"])
    gate.p10_7a1_check_dedicated(tracked, new_dedicated, gate.P8_2C_PYTHON_ADDITIONS)
    newest_deferred=current_modules-set(p7_1a_profile["target_tests"])
    assert len(newest_deferred)==365
    dedicated=live_modules-historical_modules
    assert len(dedicated)==1 and dedicated.isdisjoint(p7_1a_profile["target_tests"])
    gate.p10_7a1_check_dedicated(tracked, dedicated, gate.P8_2B1_PYTHON_ADDITIONS)
    actual_deferred=live_modules-set(p7_1a_profile["target_tests"])
    assert len(actual_deferred)==364
    modules=historical_modules
    assert len(modules)==508 and len(set(p7_1a_profile["target_tests"]))==145
    assert set(p7_1a_profile["target_tests"])<=modules
    current_deferred=modules-set(p7_1a_profile["target_tests"])
    modules=modules-{p7_1a_gate}
    assert current_deferred==modules-set(p6f4c_profile["target_tests"])
    assert len(current_deferred)==363
    assert actual_deferred==current_deferred|dedicated
    assert newest_deferred==actual_deferred|new_dedicated
    assert len(modules)==507 and set(p6f4c_profile["target_tests"])<=modules
    assert len(modules-set(p6f4c_profile["target_tests"]))==363
    modules=modules-{p6f4c_gate}
    assert len(modules)==506 and set(p6f4b1_profile["target_tests"])<=modules
    assert len(modules-set(p6f4b1_profile["target_tests"]))==363
    modules=modules-{p6f4b1_gate}
    assert len(modules)==505 and set(p6f4b_profile["target_tests"])<=modules
    assert len(modules-set(p6f4b_profile["target_tests"]))==363
    modules=modules-{p6f4b_gate}
    assert len(modules)==504 and set(p6f3a_profile["target_tests"])<=modules
    assert len(modules-set(p6f3a_profile["target_tests"]))==363
    modules=modules-{p6f3a_gate}
    assert len(modules)==503 and set(p6f3_profile["target_tests"])<=modules
    assert len(modules-set(p6f3_profile["target_tests"]))==363
    modules=modules-{p6f3_gate}
    assert len(modules)==502 and set(p6e3_profile["target_tests"])<=modules
    assert len(modules-set(p6e3_profile["target_tests"]))==363
    modules=modules-{p6e3_gate}
    assert len(modules)==501 and set(p6e_profile["target_tests"])<=modules
    assert len(modules-set(p6e_profile["target_tests"]))==363
    modules=modules-{p6e_gate}
    assert len(modules)==500 and set(p6d_profile["target_tests"])<=modules
    assert len(modules-set(p6d_profile["target_tests"]))==363
    modules=modules-{p6d_gate}
    assert len(modules)==499 and set(p6c_profile["target_tests"])<=modules
    assert len(modules-set(p6c_profile["target_tests"]))==363
    modules=modules-{p6c_gate}
    assert len(modules)==498 and set(promotion_profile["target_tests"])<=modules
    assert len(modules-set(promotion_profile["target_tests"]))==363
    p6_profile=profile("G3.0.103")
    assert p6_profile["target_tests"]==promotion_profile["target_tests"]
    assert p6_profile["regression"]=={"enabled":False,"path":"tests/"}
    p6a_profile=profile("G3.0.104")
    assert p6a_profile["target_tests"]==p6_profile["target_tests"]
    assert p6a_profile["regression"]==p6_profile["regression"]
    p6b_profile=profile("G3.0.105")
    assert p6b_profile["target_tests"]==p6a_profile["target_tests"]
    assert p6b_profile["regression"]==p6a_profile["regression"]
    p6=json.loads(git("show","HEAD:docs/audit-engine/regression-campaign/p6-paired-plan.json"))
    assert p6["schema"]=="oi10-r4c3-p6-paired/v1"
    p6_batches=p6["deferred_batches"]
    assert len(p6_batches)==13
    p6b=json.loads(git("show","HEAD:docs/audit-engine/regression-campaign/p6b-graph2-plan.json"))
    assert p6b["schema"]=="oi10-r4c3-p6b-graph2/v1"
    assert p6b["original_plan_sha256"]==hashlib.sha256(git("show","HEAD:docs/audit-engine/regression-campaign/p6-paired-plan.json")).hexdigest()
    split=p6b["batches"]
    workload=p6b["workload_module"]
    backends=("networkx","scipy","igraph","graph-tool","snap")
    assert set(split)=={"before","after",*backends}
    assert split["before"]["paths"]+[workload]+split["after"]["paths"]==p6_batches["graph-2"]
    assert len(split["before"]["paths"])==14 and len(split["after"]["paths"])==22
    assert split["before"]["expected_count"]==343 and split["after"]["expected_count"]==381
    assert all(split[b]["paths"]==[workload] and split[b]["expected_count"]==1 and
               split[b]["nodeid"]==workload+"::test_m74_full_repository_source_derived_task_campaign["+b+"]"
               for b in backends)
    assert sum(x["expected_count"] for x in split.values())==729==p6b["original_collection_count"]
    assert tracked[workload]==p6b["workload_blob"]
    assert all(len(x["nodeids_sha256"])==64 for x in split.values())
    p6_paths=[p for batch in p6_batches.values() for p in batch]
    assert len(p6_paths)==len(set(p6_paths))==363
    assert set(p6_paths)==modules-set(promotion_profile["target_tests"])
    assert p6["sources"]["candidate"]["commit"]=="929e7e5a216656c86e4fa91547118b21e954642a"
    assert p6["sources"]["baseline"]["commit"]=="6c16834ceb8bf293cb40b3078d307482350f36e1"
    for variant, declared in (("candidate",promotion_profile["target_tests"]),("baseline",detached_profile["target_tests"])):
        src=p6["sources"][variant]
        assert src["targets"]==declared
        assert set(src["modules"])==set(declared)|set(p6_paths)
        assert not set(declared)&set(p6_paths)
    verify_p6_retention_sources(p6, p6_paths, tracked, gate)
    assert len(modules)==498 and set(full_checkpoint_profile["target_tests"])<=modules
    modules=modules-{full_checkpoint_gate}
    assert len(modules)==497 and set(checkpoint_profile["target_tests"])<=modules
    modules=modules-{checkpoint_gate}
    assert len(modules)==496 and set(terminal_profile["target_tests"])<=modules
    modules=modules-{terminal_gate}
    assert len(modules)==495 and set(bound_profile["target_tests"])<=modules
    modules=modules-{bound_gate}
    assert len(modules)==494 and set(journal_profile["target_tests"])<=modules
    modules=modules-{journal_gate}
    assert len(modules)==493 and set(model_profile["target_tests"])<=modules
    modules=modules-{model_gate}
    assert len(modules)==492 and set(route_profile["target_tests"])<=modules
    modules=modules-{route_gate}
    assert len(modules)==491 and set(detached_profile["target_tests"])<=modules
    modules=modules-{detached_gate}
    assert len(modules)==490 and set(lifecycle_profile["target_tests"])<=modules
    modules=modules-{lifecycle_gate}
    assert len(modules)==489 and set(preparation_profile["target_tests"])<=modules
    modules=modules-{preparation_gate}
    assert len(modules)==488 and set(admission_profile["target_tests"])<=modules
    modules=modules-{admission_gate}
    assert len(modules)==487 and set(consumer_profile["target_tests"])<=modules
    modules=modules-{consumer_gate}
    assert len(modules)==486 and set(integration_profile["target_tests"])<=modules
    modules=modules-{integration_gate}
    assert len(modules)==485 and set(planning_profile["target_tests"])<=modules
    modules=modules-{planning_gate}
    assert len(modules)==484 and set(archive_profile["target_tests"])<=modules
    modules=modules-{archive_gate}
    assert len(modules)==483 and set(replay_profile["target_tests"])<=modules
    modules=modules-{replay_gate}
    assert len(modules)==482 and set(catalog_profile["target_tests"])<=modules
    modules=modules-{catalog_gate}
    assert len(modules)==481 and set(qualification_profile["target_tests"])<=modules
    modules=modules-{qualification_gate}
    assert len(modules)==480 and set(canonical_profile["target_tests"])<=modules
    modules=modules-{canonical_gate}
    assert len(modules)==479 and set(ordered_profile["target_tests"])<=modules
    modules=modules-{ordered_gate}
    assert len(modules)==478 and set(decision_profile["target_tests"])<=modules
    modules=modules-{decision_gate}
    assert len(modules)==477 and set(contract_profile["target_tests"])<=modules
    modules=modules-{contract_gate}
    assert len(modules)==476 and set(order_profile["target_tests"])<=modules
    modules=modules-{order_gate}
    assert len(modules)==475 and set(transition_profile["target_tests"])<=modules
    modules=modules-{transition_gate}
    assert len(modules)==474 and set(certificate_profile["target_tests"])<=modules
    modules=modules-{certificate_gate}
    assert len(modules)==473 and set(conservative_profile["target_tests"])<=modules
    modules=modules-{conservative_gate}
    assert len(modules)==472 and set(next_profile["target_tests"])<=modules
    modules=modules-{added_gate}
    assert len(modules)==471 and set(target)<=modules
    root_modules={p for p in modules if Path(p).parent==Path("tests")}
    assert len(root_modules)==68 and root_modules.isdisjoint(target)
    deferred=modules-set(target)
    assert Counter(str(Path(p).parent) for p in deferred)==DEFERRED
    assert len(deferred)==363 and root_modules<=deferred
    expected=set()
    for path,(oid,count) in ADDITIONAL.items():
        raw=(ROOT/path).read_bytes()
        assert blob(raw)==tracked[path]==oid
        parsed=ast.parse(raw)
        funcs=[n for n in parsed.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))
               and n.name.startswith("test_")]
        assert len(funcs)==count and all(not n.decorator_list for n in funcs)
        expected.update(path+"::"+n.name for n in funcs)
    for path,oid in FIXTURES.items():
        assert tracked[path]==oid==blob((ROOT/path).read_bytes())
    assert len(expected)==118
    env=dict(os.environ)
    env.pop("PYTEST_ADDOPTS",None)
    result=subprocess.run([sys.executable,"-m","pytest","--collect-only","-q",
                           *ADDITIONAL],cwd=ROOT,env=env,text=True,capture_output=True,timeout=120)
    assert result.returncode==0,result.stdout+"\n"+result.stderr
    nodeids=[line.strip() for line in result.stdout.splitlines()
             if line.startswith("tests/") and "::" in line]
    assert len(nodeids)==len(set(nodeids))==118
    assert set(nodeids)==expected,(sorted(expected-set(nodeids)),sorted(set(nodeids)-expected))
    accepted_receipt=gate.p8_2c_load_manifest()["accepted_inventory_receipts"]["p8_2b1_current_regression_population"]
    historical_receipt=json.loads(accepted_receipt)
    assert historical_receipt["current_test_modules"]==len(live_modules)
    assert historical_receipt["current_noncentral_modules"]==len(actual_deferred)
    assert historical_receipt["separately_qualified_modules"]==sorted(dedicated)
    record_testsuite_property("p8_2b1_current_regression_population",accepted_receipt)
    record_testsuite_property("p8_2c_current_regression_population",json.dumps({
        "source":git("rev-parse","HEAD").decode().strip(),
        "current_test_modules":len(current_modules),"central_target_modules":145,
        "current_noncentral_modules":len(newest_deferred),"historical_test_modules":508,
        "historical_deferred_modules":363,"dedicated_modules":sorted(dedicated|new_dedicated),
        "accepted_predecessor_receipt_replayed":True},sort_keys=True))
    record_testsuite_property("oi09_r4_3b_collection",json.dumps({
        "source":git("rev-parse","HEAD").decode().strip(),
        "baseline_modules":87,"added_existing_modules":20,"scope_gate_modules":1,
        "tracked_test_modules":471,"target_modules":108,"deferred_modules":363,
        "current_tracked_test_modules":508,"current_target_modules":145,"p7_1a_profile":"G3.0.115","p7_1a_gate":p7_1a_gate,"p6f4c_tracked_test_modules":507,"p6f4c_target_modules":144,"p6f4c_profile":"G3.0.114","p6f4c_gate":p6f4c_gate,"p6f4b1_profile":"G3.0.113","p6f4b1_gate":p6f4b1_gate,"p6f4b_profile":"G3.0.112","p6f4b_gate":p6f4b_gate,"p6f3a_profile":"G3.0.111","p6f3a_gate":p6f3a_gate,"p6f3_profile":"G3.0.110","p6f3_gate":p6f3_gate,"p6e3_profile":"G3.0.109","p6e3_gate":p6e3_gate,"p6e_profile":"G3.0.108","p6e_gate":p6e_gate,"p6d_profile":"G3.0.107","p6d_gate":p6d_gate,"p6c_profile":"G3.0.106","p6c_gate":p6c_gate,"promotion_profile":"G3.0.102","promotion_regression_requested_by_profile":True,"p6_profile":"G3.0.103","p6a_profile":"G3.0.104","p6b_profile":"G3.0.105","p6b_graph2_expected_nodes":729,"p6_batch_count":13,"p6_deferred_paths":363,"model_gate":model_gate,"journal_gate":journal_gate,"bound_gate":bound_gate,"terminal_gate":terminal_gate,"checkpoint_gate":checkpoint_gate,"full_checkpoint_gate":full_checkpoint_gate,
        "next_gate":added_gate,"conservative_gate":conservative_gate,"certificate_gate":certificate_gate,
        "transition_gate":transition_gate,"order_gate":order_gate,"contract_gate":contract_gate,"decision_gate":decision_gate,"ordered_gate":ordered_gate,"canonical_gate":canonical_gate,"qualification_gate":qualification_gate,"catalog_gate":catalog_gate,"replay_gate":replay_gate,"archive_gate":archive_gate,"planning_gate":planning_gate,"integration_gate":integration_gate,"consumer_gate":consumer_gate,"admission_gate":admission_gate,"preparation_gate":preparation_gate,"lifecycle_gate":lifecycle_gate,"detached_lifecycle_gate":detached_gate,"route_gate":route_gate,
        "root_test_modules":68,"root_deferred_paths":sorted(root_modules),
        "deferred_by_directory":DEFERRED,"deferred_paths":sorted(deferred),
        "additional_nodeids":sorted(nodeids),"additional_node_count":118,
        "additional_blob_pins":ADDITIONAL,"fixture_pins":FIXTURES,
        "collection_returncode":result.returncode,
        "scope":"explicit bounded regression; no repository-wide coverage claim"
    },sort_keys=True))



def verify_p6_retention_sources(plan, paths, tracked, gate):
    """Bind all six reviewed successors to both original P6 source maps."""
    migrated = {"tests/structural_organization/test_f2f1_witness_boundary.py",
                "tests/structural_organization/test_f2g2_binding_contract.py"}
    paired = {p for p in gate.p10_7b_manifest()["pins"] if p.startswith("tests/")}
    assert len(paired) == 4 and paired.isdisjoint(migrated)
    candidate = plan["sources"]["candidate"]["modules"]
    baseline = plan["sources"]["baseline"]["modules"]
    assert {p for p in paths if tracked[p] != candidate[p]} == migrated | paired
    earlier = gate.p10_2h1_manifest()["after"]
    adopted = gate.p10_7d_manifest()["after"]
    for path in paths:
        assert candidate[path] == baseline[path], path
        if path in migrated or path in paired:
            expected = adopted[path] if path in paired else earlier[path]
            assert tracked[path] == expected == gate.blob_id((ROOT/path).read_bytes()), path
            assert gate.blob_id(gate.p10_2h1_prior(path)) == candidate[path], path
