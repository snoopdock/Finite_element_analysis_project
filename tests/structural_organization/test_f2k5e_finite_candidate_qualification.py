"""F2k.5e: full finite candidate qualification, not production extraction.

Reapply unchanged independent P1-P4 procedures to actual B/E source
variants. Reconcile each receipt to measured Alternative A on G3.0.45,
with per-call reach and examination accounting. P5-P8 remain in the
cumulative profile; distinct-object reference P1-P4 is not full native C.
"""
import hashlib
import json
from unittest.mock import patch

import pytest

import test_f2k5a_reference_qualification as spec
import test_f2k5d_comparative_feasibility as candidate

BASELINE_RUN = "47543634323"
BASELINE_REPORT = "bce00ff39b2eb8d5f56a89960c25ec3c2bf8422d2d763f70269ec1976d1bb358"
VARIANTS = {
    "B": "f4603cafe1c11281c28b5ca1b830144307114f6a1f44c0c86ca37609e928c750",
    "E": "c9be4028aa1c5c1c7e47caa669a9acdb29f3c79dabac70e2c9039474d0071b97",
}
# SHA-256 of exact canonical reference suite-property text from artifact
# 15942332706, not generated from the candidate or its current output.
BASELINE = dict(line.split() for line in """shard_P1-1-0-2 4e448ce1bb40d9850f5a08da812c8f858ae98cb0c1c846356150edc0cd5519c1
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


def exercise(architecture, label, procedure, argument, expected_walks, record):
    original = spec.qualify
    receipts = []
    calls = 0
    with candidate.installed(architecture) as (sources, reach):
        assert candidate.variant_id(sources) == VARIANTS[architecture]

        def qualified(case):
            nonlocal calls
            before = {k: reach[k] for k in ("state", "driver_B", "begins", "commits")}
            result, trace, classification = original(case)
            after = {k: reach[k] - before[k] for k in before}
            assert after["state"] == 1, case.identity()
            assert after["driver_B"] == int(architecture == "B"), case.identity()
            assert after["commits"] == result.examined_edges, case.identity()
            assert after["begins"] == result.examined_edges + int(
                result.stop_reason == "max_traversal_steps"), case.identity()
            calls += 1
            return result, trace, classification

        with patch.object(spec, "qualify", qualified):
            procedure(argument, lambda key, value: receipts.append((key, value)))
        assert calls == expected_walks == reach["state"]
        candidate.assert_reach(architecture, reach)
        assert reach["methods"]["GraphTraversalEngine.walk"] == calls
        assert len(receipts) == 1 and receipts[0][0] == "f2k5a_" + label
        value = receipts[0][1]
        measured = hashlib.sha256(value.encode("utf-8")).hexdigest()
        assert measured == BASELINE[label], label
        evidence = json.loads(value)
    assert spec.qualify is original
    record("f2k5e_" + architecture + "_" + label, spec.wire({
        "architecture": architecture, "variant_id": VARIANTS[architecture],
        "baseline_run": BASELINE_RUN, "baseline_report_sha256": BASELINE_REPORT,
        "baseline_property_sha256": measured, "walks": calls, "reach": reach,
        "independent_reference_procedure": evidence,
        "scope": "actual reference variant, distinct-object finite P1-P4",
    }))


@pytest.mark.parametrize("architecture", candidate.ARCHITECTURES)
@pytest.mark.parametrize("shard", spec.SHARDS, ids=[spec.shard_name(s) for s in spec.SHARDS])
def test_candidate_finite_shard(architecture, shard, record_testsuite_property):
    exercise(architecture, "shard_" + spec.shard_name(shard),
             spec.test_reference_finite_shard, shard, len(spec.planned_ids(shard)),
             record_testsuite_property)


@pytest.mark.parametrize("architecture", candidate.ARCHITECTURES)
@pytest.mark.parametrize("name", spec.PAIRS)
def test_candidate_metamorphic_pair(architecture, name, record_testsuite_property):
    exercise(architecture, "metamorphic_" + name, spec.test_metamorphic_pair,
             name, 2, record_testsuite_property)


@pytest.mark.parametrize("architecture", candidate.ARCHITECTURES)
@pytest.mark.parametrize("name", spec.DISTINCTIONS)
def test_candidate_metamorphic_distinction(architecture, name, record_testsuite_property):
    exercise(architecture, "distinction_" + name, spec.test_metamorphic_distinction,
             name, 2, record_testsuite_property)
