"""F2c successor to the exact F2b.6 pre-move gate (G3.0.12).

Reconstruct the pre-extraction Git tree from the authorized delta without
depending on parent objects in shallow CI. Historical pre-move assertions
remain at 7ae94bca8c32ce2e67b284361ceb76359305d29b.
"""
from __future__ import annotations

import ast
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import pytest
import yaml

from tools.scan_f1_compatibility import git, scan

ROOT = Path(__file__).resolve().parents[2]
BASELINE = "9887337fb2b5339ad2faf9532e31af211f9b6211"
BASELINE_TREE = "a293381b445e8508bf7f2c0760e3de3595a83bc5"
LEGACY = "audit_engine/semantic_audit/graph/queries/results.py"
LEGACY_MODULE = "audit_engine.semantic_audit.graph.queries.results"
LEGACY_PACKAGE = "audit_engine.semantic_audit.graph.queries"
NEUTRAL = "graph_engine/queries/results.py"
NEUTRAL_MODULE = "graph_engine.queries.results"
RESULT_BLOB = "1f8999a867e9cafa2e61477866f356462d99a1b3"
ORIGINALS = {
    "audit_engine/semantic_audit/graph/queries/results.py": "1f8999a867e9cafa2e61477866f356462d99a1b3",
    "pyproject.toml": "547fd8fc01499b65abc862261aa54909a211a65e",
    "tests/structural_organization/test_f1_packaging_baseline.py": "d160bc04070477e1ad5faa4dfd58c0eb524be0cb",
    "tests/structural_organization/test_f2a_query_contract_census.py": "592b1ce5aced5219fabad790a233988f537db301",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "7d60cdf3cc2e94cf6fc45d628c50e9e97bce1bfb",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "6d8bdcdc572761d6b0b5d71cb15461f9713229e7",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "711e2ecd87c4f13303ac0699fc8c3b1f0af50c2e",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "45b93f0f2eb8123a9ec1769ef6e5cb7191e1b786"
}
ADDITIONS = set(["graph_engine/queries/results.py","graph_engine/queries/__init__.py","docs/audit-engine/AE-46-S1.20-F2c-Neutral-Query-Result-Extraction.md","validation/profiles/G3.0.13.yaml"])
NEW_TEST = "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py"
# F2d.1 is an investigation-only extension. Recover accepted F2c HEAD,
# then its tested tree, then the original pre-relocation tree.
F2D_BASE = "a9dc8064fc3a46bde944345a2973e9eb3e430931"
F2D_BASE_TREE = "66a45b3f8786f8108c9d8353c6dd8c31095bf466"
F2D_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "aa7acb05fc365c2ea2064e1ac8ad2c953d5298df",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "0cb911473085d60ca1114605d6d9b337481e76e2",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "93a048aa28b422bf332b448accf73694612d36fb"
}
F2D_ADDITIONS = set(["tests/structural_organization/test_f2d1_query_boundary.py","docs/audit-engine/AE-46-S1.20-F2d.1-Query-Intent-and-Admission-Boundary-Investigation.md","validation/profiles/G3.0.14.yaml"])
F2C_ACCEPTANCE_ORIGINALS = {
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "02c6579e4297ddf43d366515f1c3c7bd8b893866",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "752ecde0a2b1d8910f8e120103543d030ccdc853",
}
F2C_ACCEPTANCE_ADDITIONS = {"docs/audit-engine/AE-46-S1.20-F2c-Validation-Acceptance-46895233503.md"}
F2C_TESTED_TREE = "26da705560c1ab427d239058e2a4a2a02650747d"
F2D1_TESTED_TREE = "d1031f89f86c78117f6b034c64373bece7e0ade3"
F2D2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7eb813c520d8fe6408fb74cfe1135e53d6752af6",
    "tests/structural_organization/test_f2d1_query_boundary.py": "8ee09a7b4f0a488cf552cd0bc046c03c193ef8c4",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d47c6d9712f268a296a3068879586e8e8a9bd02e",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "4c2cdee23a96b2a48707e83f2ac0e5ba64faa037",
}
F2D2_ADDITIONS = {
    "docs/audit-engine/AE-46-S1.20-F2d.2-Responsibility-and-Policy-Separation.md",
    "docs/audit-engine/AE-46-S1.20-F2d.1-Validation-Acceptance-46903634485.md",
}
F2D2_TREE = "e9a0359477add31c8f18fa2126b46d77d49ca1a1"
F2D3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7a35f2345ab0f768468bfa0d7339707dd56b19a0",
    "tests/structural_organization/test_f2d1_query_boundary.py": "9ef4b7de1051e4db167834260c4edb108f827928",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "87f2419c47ddb020a8b6916334098437212a629a",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b46a07bec2edbd7b4d3b3f158ea93452d705f2a2",
}
F2D3_ADDITIONS = {
    "docs/audit-engine/AE-46-S1.20-F2d.3-Effective-Intent-and-Reader-Contracts.md",
}
F2D3_TREE = "1228ad1d5053d6ccaca490acc0daad762e717f58"
F2D4_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "38004aa97ba24458aa4337398326a914a1763d49",
    "tests/structural_organization/test_f2d1_query_boundary.py": "3463bb08ca1ef1f26044dfd18ecb88f211510073",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "def919c388d2497328125822b3a3e8c2038ed5fc",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b8b802561d8da7e74c663a7184c8d8ea6288650b",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "064aefaebdbd0237a6b15ff272562ecc5b8e9b36",
}
F2D4_ADDITIONS = {
    "docs/audit-engine/AE-46-S1.20-F2d.4-Experimental-Qualification.md",
    "validation/profiles/G3.0.15.yaml",
    "tests/structural_organization/test_f2d4_qualification.py",
    "tests/structural_organization/f2d4_experiment.py",
}
F2D5_ORIGINALS = {
    "audit_engine/semantic_audit/graph/queries/validation.py": "f6da1a2c0bfd315d364d4182a5de2034fa4458ba",
    "audit_engine/semantic_audit/evolution/replay.py": "cd3ab948fcb2a8aad5de01f786f2b164ae828e2a",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "34b779a078fe7abe8825c9570bbb7d48a53b0541",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "af60956cdc6d95a3f2a7f5914de2da5b06fca796",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "9e5a3ca792e4cfe42e63d3eeca691c5e444100ff",
    "tests/structural_organization/test_f2a_query_contract_census.py": "d50c6244bd4de2118320efe542e96653f7b1c66d",
    "tests/structural_organization/test_f2d1_query_boundary.py": "259ec6a8bd25aa0c14c6af5a533effbf14944fc0",
    "tests/structural_organization/test_f1_packaging_baseline.py": "9cd26ea40a7fb9396f3afdc9526aa8b92d742013",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "bbc4dd28404164294b637434434f44cbe8a5537d",
}
F2D5_ADDITIONS = {
    "graph_engine/queries/membership.py",
    "tests/structural_organization/test_f2d5_membership.py",
    "validation/profiles/G3.0.16.yaml",
    "docs/audit-engine/AE-46-S1.20-F2d.5-Membership-Extraction.md",
}
F2D4_TREE = "9184dc58b8cf644f68faf4f94896b8a5f65785bd"
F2D5_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "3c6976367e57f6475c8b6928493dac2f6648ad16",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "830e9ac4fdc9be5c9f2214c2141876ac3fe0d7c8",
    "docs/audit-engine/AE-46-S1.20-F2d.5-Membership-Extraction.md": "d0b1b619755a4f5a01244cb6905bdfa2640e2af2",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "cbe62c695d6deff8bfb91001cdf5b3fb96d16f05",
}
F2D5_FAILED_TREE = "addb60b7a884535779be9cef0b7a02f10c615301"
F2D5_ACCEPTANCE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f166b148f21a136d5724b8b328f0c405d81374b1",
    "docs/audit-engine/AE-46-S1.20-F2d.5-Membership-Extraction.md": "fbc04d4d65195cbb2a5ad2a5d9c9923f736a0769",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "3db9fbd772a92586ed09c8cd737ef4e6b3321e66",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f9313e7d5f49be594f6b6520d2df1ac2c63ae5bf",
}
F2D5_TESTED_TREE = "3249e282b58a31c91ff1cd04c6c73871edf0ab47"
F2E1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "1da13f343c809cad7d10ea7e57140a52c7798634",
    "tests/structural_organization/test_f2d1_query_boundary.py": "1963cccf0a408ac875aeee4fec1383ab9baa2827",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5494cd5ef72edd2b25624da195536bb1676c090c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b9f5e895429355711c740a86561159e558979887",
}
F2E1_ADDITIONS = {
    "docs/audit-engine/AE-46-S1.20-F2e.1-Identity-and-Computational-Boundary-Reconciliation.md",
    "tests/structural_organization/test_f2e1_identity_boundary.py",
    "validation/profiles/G3.0.17.yaml",
}
F2D5_ACCEPTED_TREE = "f57ba0b95d98aeeeb74fb6d976127c699bd220e9"
F2E2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f793b5a9a8c6d4886d87b5603133ce7831ad02f4",
    "tests/structural_organization/test_f2d1_query_boundary.py": "3fbd95dfc4dc0e93998f6ddb40687d1397abf5e7",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "3c7c574eb799515bf09ce67011272fdf8386bc23",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f08cf2c10354b5f1bf73e7473574d3e7b1c3daee",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b896d4cc8ae68ca93a5ce031bff90cc82cd520dc",
    "docs/audit-engine/AE-46-S1.20-F2e.1-Identity-and-Computational-Boundary-Reconciliation.md": "16022935ed200753ac1ae16b7bd436155b4c2c28",
}
F2E2_ADDITIONS = {
    "docs/audit-engine/AE-46-S1.20-F2e.2-Identity-Contract-and-Consumer-Ledger.md",
    "tests/structural_organization/test_f2e2_identity_contract.py",
    "validation/profiles/G3.0.18.yaml",
}
F2E1_TESTED_TREE = "6e8472d370122b582fa2f488d46d3dc60331749d"
F2E2_ACCEPTANCE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "dba9fc1bde375747f33477987b65ec1f18e72c40",
    "docs/audit-engine/AE-46-S1.20-F2e.2-Identity-Contract-and-Consumer-Ledger.md": "48d4f5bbcb6bca3cb39e693ea0100d51f24c2ee5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "2da4eff24f7eb9a07e369c22a3c132c153ce2136",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "550198533ce52fc639a1552f755393297ce32ca9",
}
F2E2_TESTED_TREE = "269d4c9b53ffcf4f71ebf349e0fbfebd55d28ef1"
F2E3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "5ff553fc0c12a725bc1f5e25e0b8449418ec4b7a",
    "tests/structural_organization/test_f2d1_query_boundary.py": "5ca4a0cadd050d350a2513a5adef78e5784bddea",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "0f760112ed508b672def491c3838fea6f28047f3",
    "tests/structural_organization/test_f2e2_identity_contract.py": "78bb1e29ac22dc97db16e64e891ef83fe0ba21a3",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "1191bd53ae7f944e6272b54938d772b2723badaa",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d73c39c1382379468f7f89c2aae579353eafd9db",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "7fa64e756bca99ba0ec36a97e409e6f97e2bb091",
}
F2E3_ADDITIONS = {
    "docs/audit-engine/AE-46-S1.20-F2e.3-Experimental-Identity-Qualification.md",
    "tests/structural_organization/test_f2e3_identity_qualification.py",
    "tests/structural_organization/f2e3_experiment.py",
    "validation/profiles/G3.0.19.yaml",
}
F2E2_ACCEPTED_TREE = "f96da34940c4875840c618fd9d7c381af485502e"
F2E3_REFINEMENT_ORIGINALS = {
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "8f7e2fc0404f6d8c5a6b00e771e0f6f1e3545c1f",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "73648844766a1ede4d7993ff5d73ac3d4a1cd01b",
    "docs/audit-engine/AE-46-S1.20-F2e.3-Experimental-Identity-Qualification.md": "d431537d7c672625c13f02f937b12628e0ba2c63",
}
F2E3_PRE_REFINEMENT_TREE = "dc7e75143cb16a11628c2e69141fec8a9be3c47f"
F2E3_CORRECTION_ORIGINALS = {
    "tests/structural_organization/f2e3_experiment.py": "5f9594859455e68c0456b43d1d5001f6f0f7ae14",
    "tests/structural_organization/test_f2e3_identity_qualification.py": "0e0944c0302ef868716a11c69b9be9039a14a507",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "aa8b373d3a7c7b82b4e0615a15ce846c563bcad4",
    "docs/audit-engine/AE-46-S1.20-F2e.3-Experimental-Identity-Qualification.md": "47081e7d1000fffda194360a2496e532cd1e1f8a",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "778985af8dc2788b6f467a477dd9bfcf2b3eb0ea",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "76f8785802e3c86b651fbba83211e010777ce513",
}
F2E3_FAILED_TREE = "13d9e955714cdfb47824dbfec13f19cac5ba9346"
F2E3_ACCEPTANCE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "03cbb0bc8b1069b4fc2f06a952743ea479855d57",
    "docs/audit-engine/AE-46-S1.20-F2e.3-Experimental-Identity-Qualification.md": "8a19f68b15bec6a5a37370c08dced9dcf00410b7",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ab62e439a0afd88bdc82ab37655436d1747764cd",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "4dbf4dbeb6095e00646e64908c5f3fcea79f5d16",
}
F2E3_TESTED_TREE = "112d40501a78dae0c861065542cbf8e7bfd79e80"
F2E4_ORIGINALS = {
    "audit_engine/semantic_audit/graph/analysis/identity.py": "cba61758a5727d24f7494b79c1616b9947c2fa0a",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "58bc4654adc46ffd45408092a27d7acebcd72da0",
    "tests/structural_organization/test_f2d1_query_boundary.py": "7b2835ab53a176a6d50ed50b03a763ecca32bbf0",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "cf67894242a8426ec49afe375ca9ea07dd3e78c7",
    "tests/structural_organization/test_f2e2_identity_contract.py": "9065c66db77dedd2b1877f45dc57d4b832785728",
    "tests/structural_organization/test_f1_packaging_baseline.py": "bc74a5f2aeb5d03d9e1f2e98e531106245dd6c28",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "d905310058a70bbcd571b072fd117c3a99c16115",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "2d858e088f75833b913426262e723b80180b2b68",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "adef87685b3299080bfa5967fb1f27bbde06386c",
}
F2E4_ADDITIONS = {
    "graph_engine/model/edge_projection.py",
    "docs/audit-engine/AE-46-S1.20-F2e.4-Edge-Projection-Extraction.md",
    "tests/structural_organization/test_f2e4_edge_projection.py",
    "validation/profiles/G3.0.20.yaml",
}
F2E3_ACCEPTED_TREE = "135aace47297f56730376e379bef9130bc8e687e"
F2E4_ACCEPTANCE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b9fda4b534a599fcbcd9d898a9e077d523e97c58",
    "docs/audit-engine/AE-46-S1.20-F2e.4-Edge-Projection-Extraction.md": "7e8bf37162904e0587ab96584ddc7d4c57a3083d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f5ae40c797f7ab9818b134a7de0c0eaf08a79584",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "0939ae078f957e60af5f7e2e6d0668e0e923815f",
}
F2E4_TESTED_TREE = "f37e83674d6d77fc69787a7dcdc9dacd14226cd4"
F2E5_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "2bc754b9b0101d82708bdf4d4073bfb31eac8d97",
    "docs/audit-engine/AE-46-S1.20-F2e.4-Edge-Projection-Extraction.md": "20425b70cd710e52b5fb8b5336c473f1af0a6998",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "fc1ec1600835bc0c0be2a2d1cead2b8b46fe4e24",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "9d9f39f29076b8b7a53fa6584817b65a9df46d83",
}
F2E4_ACCEPTED_TREE = "8197c690dd69064008e681401a07c15500648026"
F2F1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e58c5fcf9db1e05581be45db69d033950db1d462",
    "tests/structural_organization/test_f2d1_query_boundary.py": "5a5a0dafc07d9121dbce9f00f2fb1601e87306c4",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "b3a05effa4c15d7821ea216a5deb28dba0f02e89",
    "tests/structural_organization/test_f2e2_identity_contract.py": "c92ffaff6385c4470d899248c54815dbb3f208fe",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b447202ac79d0201ee018f41f4a5ade201bc5905",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5c5e62630a6fc6f440273ea7e7bc440fb09ab51f",
}
F2F1_ADDITIONS = {
    "docs/audit-engine/AE-46-S1.20-F2f.1-Context-Witness-and-Evidence-Boundary.md",
    "tests/structural_organization/test_f2f1_witness_boundary.py",
    "validation/profiles/G3.0.21.yaml",
}
F2E5_ACCEPTED_TREE = "db4d02dec8bb295b4f631b7248ce07ca44a2c26a"
F2F1_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e88acb0b3e806c2cd446b98ccfaa4f41825ffb00",
    "docs/audit-engine/AE-46-S1.20-F2f.1-Context-Witness-and-Evidence-Boundary.md": "b7e99c8eaf9833e3222475df2e323d3094804a4d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d8401ccd5c089a94fae3944eadb3c5a926786bd2",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "c2baff87c04b394e61b9fd6ccd8a63af801575a6"
}
F2F1_FAILED_TREE = "59790314c0683613cbbb3acd04eeba01348339dc"
F2F1_ACCEPTANCE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b92c5e43c8a04a739fe9d60cc5076d0af57f9c5b",
    "docs/audit-engine/AE-46-S1.20-F2f.1-Context-Witness-and-Evidence-Boundary.md": "7a9878c0cfdba40ce9e3497c39f66e75e7f3a358",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "50b686403e2afe8bc397cc1d47681f505ed1f5c5",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "e960c507f95d0838aefec8ba05ccf109fb5e496c"
}
F2F1_TESTED_TREE = "0ddbdd34a53084ce50cf44cbd16d043e6e0ad5f4"
F2F2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "22fd0e35a548b24bc8a1d1ce96392f5fa5bbdd7a",
    "tests/structural_organization/test_f2d1_query_boundary.py": "b9f57ae17adb85520089189db398a7b96bfd781f",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "3b2db07d727df8323b25b4d2e493cc0668e3e7d7",
    "tests/structural_organization/test_f2e2_identity_contract.py": "e702dc61679e9204cc84cac545759b1aa321e9ce",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "bd6e66dd82a111933251fa9f68a04f282e899a6b",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "7cf6e4c9d614370f1ed1aeff47c9724c222cf5b9",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "22a56bb14ba04ceda62e04c4a33e8ea2c9d244e0"
}
F2F2_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2f.2-Neutral-Witness-and-Consumer-Projection-Specification.md",
    "tests/structural_organization/test_f2f2_witness_contract.py",
    "validation/profiles/G3.0.22.yaml"
])
F2F1_ACCEPTED_TREE = "ed5b9a33a37185f2ae71ac8cb81fcfb8f3222156"
F2F2_TESTED_TREE = "1ea136f2c5ecff459ad9dd9ce7a864814eed497b"
F2F2_ACCEPTANCE_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2f.2-Neutral-Witness-and-Consumer-Projection-Specification.md": "4e43a3f861c38eec5d25fe45ddd96f33482ae2aa",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "55622c787bf925c7eee2b86bde40b2adf88032e6",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "49751ea49f225c3c0f8d60205551e1dc3ed00bee",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "c3b5ea4902d98c29c14053b20a6129514cc2c7da"
}
F2F2_ACCEPTED_TREE = "b5e7d8c6a5dda69c1062738fa46e39e01dc2aa4f"
F2F3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ef47b8ab30f49ffdc21c1fb4d2db2f464835f8b4",
    "tests/structural_organization/test_f2d1_query_boundary.py": "b150decf50fc583716c8bef22578e9ff806f85bd",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "7989657f6c4f355fa74c5b3ee0a8d35cd3a36995",
    "tests/structural_organization/test_f2e2_identity_contract.py": "33192a1de0d05f62be4a367d843ca8700b82c121",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "d6c870c5fedd1a79d05ee1f866b712351c95d209",
    "tests/structural_organization/test_f2f2_witness_contract.py": "401145765aaf7223ad7dde15d26ea2ae6a73d211",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "e16c31e8264e3799335406cc60127694aa7d2f76",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "20bf91bbbf8d09a9b2cf785becb0090e3ae39d2c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "827e8e36ccb72881303e80a95aef9261057e58b5"
}
F2F3_ADDITIONS = set([
    "tests/structural_organization/f2f3_experiment.py",
    "tests/structural_organization/f2f3_legacy_probe.py",
    "tests/structural_organization/test_f2f3_witness_qualification.py",
    "docs/audit-engine/AE-46-S1.20-F2f.3-Detached-Witness-Qualification.md",
    "validation/profiles/G3.0.23.yaml"
])
F2F3_TESTED_TREE = "8925a8699db3d8b34bc5546b91a188e2897a3d73"
F2F4_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "274b592ec27d49ac5e11d4bd576ab03d1ed721bd",
    "tests/structural_organization/test_f2d1_query_boundary.py": "8192debc3c1b8b4e385ded5360d867f5d5551073",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "3547dc6f696792bfb71a7a2b78f110699b29e8e9",
    "tests/structural_organization/test_f2e2_identity_contract.py": "f877a58dc0d20c254a235d477dfd76e3c8928fe5",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "077b37fbe85b37d801bb2414d074279a46aebb58",
    "tests/structural_organization/test_f2f2_witness_contract.py": "3c63db9823c8fa0fdee0dc2f333345c54b8075c8",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3124751cb9a0674f7a517850ee7570d5bce51e1d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "cbe3376c696cfb1ac5d4c39965fb07e851de73b7",
    "docs/audit-engine/AE-46-S1.20-F2f.3-Detached-Witness-Qualification.md": "3c2329607b3a789e251d0b48b81c0ce351f8f9cd"
}
F2F4_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2f.4-Witness-Extraction-Adjudication.md",
    "tests/structural_organization/test_f2f4_extraction_boundary.py",
    "validation/profiles/G3.0.24.yaml"
])
F2F4_TESTED_TREE = "e0dd57035b851a3a40078f843154fb9a4d46f61c"
F2G1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "aa7fb6172970d7bd7aab80bc7bc947cfbb2e0c96",
    "tests/structural_organization/test_f2d1_query_boundary.py": "06b37f2221653570ceb5c1d79cc29decf950eb23",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "100765c6902d6b51167d669ae76caf7f5173dca6",
    "tests/structural_organization/test_f2e2_identity_contract.py": "e8746094e8219c51fa864feba781ffe9b63a92c4",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "ed7942e1e10ef5ff3396d8418a2fdc41cdb1d97e",
    "tests/structural_organization/test_f2f2_witness_contract.py": "11f952ad1df293cb7124662c6f38580627d95a60",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "775a9efb8b46a3a006f7cdad0379d329fc10ef13",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "379e1b84ee304d4eb54ae9fa066568b1f9b4df9e",
    "docs/audit-engine/AE-46-S1.20-F2f.4-Witness-Extraction-Adjudication.md": "2c761722ed6390afe66d3a9e46caea88dfd11479"
}
F2G1_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2g.1-Analyzer-Binding-and-Autonomy-Boundary.md",
    "tests/structural_organization/test_f2g1_analyzer_binding.py",
    "validation/profiles/G3.0.25.yaml"
])
F2G1_TESTED_TREE = "f300f17edc2357d03e1ea09906ac87ee38c1e536"
F2G2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "bcb94d13c785a385ab9f764bbbb848939282436d",
    "tests/structural_organization/test_f2d1_query_boundary.py": "80df6436a24207be3a0f61055a9c5fad1efb88b5",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "39430afcb0d5c3c5107a48cad8ceb5ef531ce250",
    "tests/structural_organization/test_f2e2_identity_contract.py": "9d8344b4c5ab46f5e8bd1f4115ae8ffad9549d03",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "12df44ff97a36a3cdc75a14527cf6ec55c7f76cc",
    "tests/structural_organization/test_f2f2_witness_contract.py": "78b2560da02ce2d0e86d5531d277ac6615ddd316",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3d0138637d0fc3a096417f8e5ca49049f296f004",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "7d366bd162649203fa69e02896d3fcbd5950ed96",
    "docs/audit-engine/AE-46-S1.20-F2g.1-Analyzer-Binding-and-Autonomy-Boundary.md": "11a55ad50a2b79f371839a03166e8c33fb7c6543"
}
F2G2_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2g.2-Per-Call-Analyzer-Binding-Contract.md",
    "tests/structural_organization/test_f2g2_binding_contract.py",
    "validation/profiles/G3.0.26.yaml"
])
F2G2_FAILED_TREE = "0858b7197215a25924e6264a6cd46b04ca757513"
F2G2_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "53e16491044bd8f665c967089b933298d5f4ca94",
    "tests/structural_organization/test_f2g2_binding_contract.py": "fb84d9655a0b3639786ec14e378de220caccf4f8",
    "docs/audit-engine/AE-46-S1.20-F2g.2-Per-Call-Analyzer-Binding-Contract.md": "d85488e5ec391b48bfc8a91a99836cf79e2f6332",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b5b8a1f1f1a57dca479dc9d54c7c1e6c37aeb063",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "2993c5e55cdf9e148cdeb9e611b4cd3db48b50bd"
}
F2G2_SECOND_FAILED_TREE = "99c7304c4f3dae2556d578863ce4c249d932b242"
F2G2_SECOND_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8e2cb28922e05c6cdebaa316ba6c76d7d4967bc5",
    "tests/structural_organization/test_f2e2_identity_contract.py": "67beb8d86be97225d79d557ef5f283d2519bdc62",
    "docs/audit-engine/AE-46-S1.20-F2g.2-Per-Call-Analyzer-Binding-Contract.md": "73987c5b39f58b0fed969e037da4dcf1498912b3",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b403e0c84d83b7e4ddd6cfdb626efbb93ea20f39",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ca93ee755b324598e2a65f91293bb00740b63579"
}
F2G2_TESTED_TREE = "029c6f68f2b194b381bc1a639c24d5e1d83a89a8"
F2G3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "1ce04f5cdf64ed086a86dd81ab49fab3b547bd8f",
    "tests/structural_organization/test_f2d1_query_boundary.py": "5a40766190ee3ea6e45a35184d76a9a03515aa59",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "6ba10ab90174db38b26d138fff92bbfb2819a174",
    "tests/structural_organization/test_f2e2_identity_contract.py": "ac6610309fd6a312372dca219a2387e0e70a966d",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "b92421f116915667e0f67e2fb8a19bdf094db27a",
    "tests/structural_organization/test_f2f2_witness_contract.py": "3eeb4b227fbfb1c8800caa0c7649a4009a89e4a1",
    "tests/structural_organization/test_f2g2_binding_contract.py": "f6b18f690728fe294e4849d02645af90d939113e",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3a2a816bfff6d55cb87cc6ed452b2276cd64404d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "315c84a851107b3e6cb396ae7dd12caca1bb00af",
    "docs/audit-engine/AE-46-S1.20-F2g.2-Per-Call-Analyzer-Binding-Contract.md": "638bd13844fe7804f836b729147872ca89391217"
}
F2G3_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2g.3-Detached-Analyzer-Binding-Qualification.md",
    "tests/structural_organization/test_f2g3_detached_binding.py",
    "validation/profiles/G3.0.27.yaml"
])
F2G3_TESTED_TREE = "8f7a69a07ee18d0dde0db3e782fdd7c31c87d67a"
F2G3R2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ab57e89cdef4761c593c6ce23fc0eae26f2d80ea",
    "tests/structural_organization/test_f2d1_query_boundary.py": "0b8bf59683030b73a3c961a184b48c104e569f1a",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "812b4fb50a8ad3f8739fb2842e00c99eb673f30a",
    "tests/structural_organization/test_f2e2_identity_contract.py": "017c7f562a0d692bc77dd818e502be9f551fe69e",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "c15a6157b30d1724a56049d4b04966c7e3080a68",
    "tests/structural_organization/test_f2f2_witness_contract.py": "a697467dae7e9aa0a059944739e207b8157e8595",
    "tests/structural_organization/test_f2g2_binding_contract.py": "3a57118ca24523411ad64ab72f15fedf29f7eeac",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b55dacaa11b9d28e1d30a21dac89abe612bcb7f9",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ecd8b11f26a4b41c83ee353e9ae2b805ead77e96",
    "docs/audit-engine/AE-46-S1.20-F2g.3-Detached-Analyzer-Binding-Qualification.md": "9c46223650f67e3ad2532619365e47fe5bd510a3"
}
F2G3R2_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2g.3-R2-Technical-Review-and-Verification-Boundary.md",
    "tests/structural_organization/test_f2g3_r2_verification_boundary.py",
    "validation/profiles/G3.0.28.yaml"
])
F2G3R2_TESTED_TREE = "24c85b28cc8dba01d690f062a10e4f6bf47e05fc"
F2G3R3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "72b2d29d2af29eafdf01ad5caac33544ffe7b105",
    "tests/structural_organization/test_f2d1_query_boundary.py": "96547c39dbea0714ad895806083318efa28a8d29",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "4b78ef42c89bbc0dc1495626b660b7ca3a742f25",
    "tests/structural_organization/test_f2e2_identity_contract.py": "200f393d7c56192049d185ec5f24b3adc0a62107",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "dbcc88d76fbca65e4c4b18d6d9ccaab45d383ee0",
    "tests/structural_organization/test_f2f2_witness_contract.py": "e1e4d36c617a5f67a4b7c7daa90f638814365c93",
    "tests/structural_organization/test_f2g2_binding_contract.py": "3d71d0674a8d8698918f11480ff806cd45ee8783",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6d5fb0dbe1323caf3f7c55a96563bb76326f5fcf",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5e7aa6a4c14b438c969f168331d863c8e2a48bb1",
    "docs/audit-engine/AE-46-S1.20-F2g.3-R2-Technical-Review-and-Verification-Boundary.md": "95b19edb4b1ae195e1377a6ea9f67dcf1fd8d59e"
}
F2G3R3_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2g.3-R3-Recoverable-Evidence-Bundle.md",
    "tests/structural_organization/test_f2g3_r3_evidence_bundle.py",
    "validation/profiles/G3.0.29.yaml"
])
F2G3R3_FAILED_TREE = "7351d53a5d1b397cb8a7ab0274fa4463bbd96e88"
F2G3R3_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2g3_r3_evidence_bundle.py": "85ff985a195f47e9b72480dc76e425d7f179d1be",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "695448237e6eb92c9de82ec7d28f4e4caac30a2a",
    "docs/audit-engine/AE-46-S1.20-F2g.3-R3-Recoverable-Evidence-Bundle.md": "dad5d5e1f6e1cf8147f9e05be95a760898614605",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "deab3f65165564a585ae7aaa67d1d20d36567c3f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "edb96e017dc1930f12b770417bfaca84c75ab06c"
}
F2G3R3_TESTED_TREE = "0e826b66299713876bae3d7cf93c07449dbb93e1"
F2G3R4_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "1e9a513542f9d575488bb6128d2ff362e8c65db8",
    "tests/structural_organization/test_f2d1_query_boundary.py": "bff05e31f0fac954243929d3ca0868d98ee58ff7",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "b0e0c1d3538db63495fc9f9cf884d8b20a38d689",
    "tests/structural_organization/test_f2e2_identity_contract.py": "91fc5d8d87222c414455cd51a9b1905f3b859b81",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "b7176f48243f78d4ecf64137d639f3c9810269be",
    "tests/structural_organization/test_f2f2_witness_contract.py": "e993f161d9e19bc5ebe3d78f3bff1d687698e531",
    "tests/structural_organization/test_f2g2_binding_contract.py": "0259a98963be3909a65147d25ac319adcf0548a4",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "96df523816a3e1ea67ead12c54e225268ea8eade",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "69422f19c8d8e7fcf2e9726d32ac6066d910ade8",
    "docs/audit-engine/AE-46-S1.20-F2g.3-R3-Recoverable-Evidence-Bundle.md": "3105e4cc11470dd931a3b64c8e004546f99e48f3"
}
F2G3R4_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2g.3-R4-Independent-and-Metamorphic-Qualification.md",
    "tests/structural_organization/test_f2g3_r4_independent_qualification.py",
    "validation/profiles/G3.0.30.yaml"
])
F2G3R4_TESTED_TREE = "8d80e0c6e4b5625e16de5ca2462309fb7192b24e"
F2G4_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "6a34b0570faddc97b05f8b1192ce7ca0d3243499",
    "tests/structural_organization/test_f2d1_query_boundary.py": "fdead89f83d8f8c660c7e52369a51c0039ebfc4a",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "a84429afeaec48a0a1ec13c88959776c78ce69c2",
    "tests/structural_organization/test_f2e2_identity_contract.py": "1ca51400e865c390e2dfc8973e3c57d61c09e43f",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "b23aa14aa08f212007e4b131bdaf3d4eb2630bf7",
    "tests/structural_organization/test_f2f2_witness_contract.py": "c226654e03433447040a5a3d27123d8f220d4fbf",
    "tests/structural_organization/test_f2g2_binding_contract.py": "a6336b9f03189e5d464aa54cff3f4c887f8faed2",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f2fb4640ed53a09d4fe888ef5faa4eb393a6a8f5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b689e4bf094063e65f676fc463354ac6b31d13e8",
    "docs/audit-engine/AE-46-S1.20-F2g.3-R4-Independent-and-Metamorphic-Qualification.md": "e8fde425126438238bbcdf104ffea8f6b391946d"
}
F2G4_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2g.4-Integration-Adjudication.md",
    "tests/structural_organization/test_f2g4_integration_boundary.py",
    "validation/profiles/G3.0.31.yaml"
])
F2G4_TESTED_TREE = "dcf44ca92481f6995d48cd31ed2fd7cbcc4d5f09"
F2G5_CLOSURE_TREE = "f305cef0378f046b116f1cfcc7cd6114052288c4"
F2G5_CLOSURE_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2g.4-Integration-Adjudication.md": "42a6d38e7e29319a91aec6b5a98e382db6dcd09c",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "0a423df261a84503661e4571c3b52ac484912c06",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "03c83dd4ef3126d8ed7c31db604edc300aa7f20a"
}
F2H1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7a4f650c51f4196999bfd707252f00d26dc3db38",
    "tests/structural_organization/test_f2d1_query_boundary.py": "6454eadb36a189005f9ff149954fa860bf909498",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "473e594b3b1ab780391e5bb20c6301ce2545d5c2",
    "tests/structural_organization/test_f2e2_identity_contract.py": "9c60b2430753e39d4708058524b203215005c168",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "a058e61dc380e6ff824f38be796cb26c768bf3d1",
    "tests/structural_organization/test_f2f2_witness_contract.py": "1bc515dcf22a258fd91e73910f7efd6713c940eb",
    "tests/structural_organization/test_f2g2_binding_contract.py": "2fd5e535277956fb31d411afd81c9e8c400d51ac",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d8c0165023902d6a082df33f860b5d57abbc794b",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5ab8b2c29c41d4b768034dd0e60eb3ff2cf072c1"
}
F2H1_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2h.1-Public-Request-and-Effective-Operation-Boundary.md",
    "tests/structural_organization/test_f2h1_public_operation_boundary.py",
    "validation/profiles/G3.0.32.yaml"
])
F2H1_TESTED_TREE = "96ff96b08a96ccc0880ac2a7b3e0fcd4b6d2c346"
F2H2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "859cb07d7cf7c13a5679b859b5a52e7d7207b228",
    "tests/structural_organization/test_f2d1_query_boundary.py": "f0a813e3b462d1b555eb210c3f8f7ba6b35e95ec",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "af861facfc8ef16816443b7b02e3db53b40454b6",
    "tests/structural_organization/test_f2e2_identity_contract.py": "0e571c8c5d4adf98a622c63315680edfe543f5b5",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "bdc999e0df6e9e3e04e9483770db87a9b03a1988",
    "tests/structural_organization/test_f2f2_witness_contract.py": "7a87b40388d651e61f767492c70681e19ead9298",
    "tests/structural_organization/test_f2g2_binding_contract.py": "022ebba17883bc2b4ff459f398f6b102f69dd8da",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "651c22f5592e2ee2deb77d89d05717905f98aac5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "c2173641eda16e40b1f930ad1691c7b41d4677d2",
    "docs/audit-engine/AE-46-S1.20-F2h.1-Public-Request-and-Effective-Operation-Boundary.md": "61449540b58d75727fbf84ae6c413de1f6deebda"
}
F2H2_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2h.2-Minimal-Computational-Operation-Contract.md",
    "tests/structural_organization/test_f2h2_operation_contract.py",
    "validation/profiles/G3.0.33.yaml"
])
F2H2_TESTED_TREE = "2882bc6f8c831b1fa196dd8145137b9a9b9a923f"
F2H3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8577f491db02629a1e475e57b45d7d2704a3b1ee",
    "tests/structural_organization/test_f2d1_query_boundary.py": "8ccfd73b7a9d93f11e3eb39da9f239a88b156bf2",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "77c8bdebd3f5321f82bb883d56437290e04007a3",
    "tests/structural_organization/test_f2e2_identity_contract.py": "343152b929229689fc0b9fb1ea0df18291788d62",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "f6beba538b2a9a94bf1e8c81854bee915a491d42",
    "tests/structural_organization/test_f2f2_witness_contract.py": "cd3c5422afb1d04480966729cd331de3558e901b",
    "tests/structural_organization/test_f2g2_binding_contract.py": "110bec63c51a759d94bbc9eb0a5797575aa9da9d",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "89e71ca34d0a4c07db0fa01c4bca56b506c22b4f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f0b336174da70560ea73c7728fa298a961ff583d",
    "docs/audit-engine/AE-46-S1.20-F2h.2-Minimal-Computational-Operation-Contract.md": "f9578bb251d93d0fdfe0f17b457a195ab8054533"
}
F2H3_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2h.3-Actual-Consumer-Operation-Bridge-Qualification.md",
    "tests/structural_organization/test_f2h3_operation_bridge.py",
    "validation/profiles/G3.0.34.yaml"
])
F2H3_TESTED_TREE = "19a28c3b15df30dfbfb124b57aec3fc31b50083b"
F2H5_CLOSURE_TREE = "b419c93348ea98fcb124ad3c648610a797a94068"
F2H5_CLOSURE_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2h.3-Actual-Consumer-Operation-Bridge-Qualification.md": "9dc49ce171b126178ffc9cdcd0292e0d942c56a2",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "524cc2d26ac193f84b72fdc4752dcfca1bb788bd",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "178f02dba9702bb81a5dd55f95701708d17a9a0d"
}
F2I1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "37ad153bac0aa62681f9a97cb0099cc517f0ebb8",
    "tests/structural_organization/test_f2d1_query_boundary.py": "3bca1d57c05601e411ec372fad011d7aacf2564e",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "29fb0101205f1b2926a80e0e42f06ae50a69aa7d",
    "tests/structural_organization/test_f2e2_identity_contract.py": "77e18eb9dbca92929c5f7af4df63d0a27d5c5f4c",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "77b0823ec7ef360edcc8c1276515da77b236ce85",
    "tests/structural_organization/test_f2f2_witness_contract.py": "468333f558c7250b409b42eeac174d3a79a9a605",
    "tests/structural_organization/test_f2g2_binding_contract.py": "0f052d0c1b606792588d067a2ef5f7aba0e6d116",
    "tests/structural_organization/test_f2g3_r3_evidence_bundle.py": "2dbfcafdf7b342311b97a2eb92928639072eb112",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "da20b59881a285c79a77df079b76d09b9b420b20",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "bef945820a1c9c55b9cc304d78419404d7c54546"
}
F2I1_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2i.1-Shared-Traversal-Admission-Characterization.md",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py",
    "validation/profiles/G3.0.35.yaml"
])
F2I1_FAILED_TREE = "390d5d40ac6fa6267301cfa2ece974c943b0da45"
F2I1_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "00bde357aa3b27c2611c4d53d35e35991f7e3a8e",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "4645ba5fc0105687e323a558b998af0f62c4e0ab",
    "docs/audit-engine/AE-46-S1.20-F2i.1-Shared-Traversal-Admission-Characterization.md": "e30c4cc88b8bd447e16f01c2831a6bfd689a9c05",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f8464342fa02c3001328b8b612ee00ee6264ab2a",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b9c96a3742b8a467518417d8143a15a5b49cadfe"
}
F2I1_TESTED_TREE = "0c2684379fb86afa3aca5b4b954b38995d0d15f8"
F2I2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "3c29a4f9749a6d383bc932160266bd347dff15c9",
    "tests/structural_organization/test_f2d1_query_boundary.py": "7b0bc5eb3796a5c0922b78e1470d3f406a8a29c4",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "34964be2d4b6596ac2e82a6113891c8de9b7cb53",
    "tests/structural_organization/test_f2e2_identity_contract.py": "1fb2ab1ab63f31d854f9faf16fce10dc33955f81",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "6178960b4f2ef11fb843b870fc407f60d57e47cf",
    "tests/structural_organization/test_f2f2_witness_contract.py": "b6404855e24c61cc242dcdf0978317b4a53c183b",
    "tests/structural_organization/test_f2g2_binding_contract.py": "4f10a1fae85dea42a6901311e6bd33bf38f1e1c3",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "0b05872caa7fcfcc80f3da8eb3c289c10f3aacf9",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "937c047bd96e93ea0be3a5f24eb005b51d9226dd",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8ff5d70b713989fa4ce0ea0b739d59987b0ff488",
    "docs/audit-engine/AE-46-S1.20-F2i.1-Shared-Traversal-Admission-Characterization.md": "e21917c63e1f6eaf6b733c39bf96cb91fd0ccd3d"
}
F2I2_ADDITIONS = set([
    "docs/audit-engine/AE-46-S1.20-F2i.2-Neutral-Selector-Preparation-Specification.md",
    "tests/structural_organization/test_f2i2_selector_preparation_contract.py",
    "validation/profiles/G3.0.36.yaml"
])
F2I3A_ORIGINALS = {
    "audit_engine/semantic_audit/graph/analysis/traversal.py": "48e136af7a14f1a3217d4202a6319c4b158912b1",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "99fc4ca32cb55af5c8c7113059ab5b5f461b3b19",
    "tests/structural_organization/test_f1_packaging_baseline.py": "0939f5d1e5baebd19c2c4a959a1b6ff9e305065f",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "abb562845541cbeb5146291aba5b9053b1c7f516",
    "tests/structural_organization/test_f2d1_query_boundary.py": "b1ca03d1c72c07e3d8a172d2d2a47451c1a945f1",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "3110f6e5676880ff9e1136a936a6bb51a70baf0d",
    "tests/structural_organization/test_f2e2_identity_contract.py": "cf9208f6ec414011b6c3cd1fb4dc7463b6c7ccc3",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "5087c78b6559e4007eac8c441df5e015fc17753b",
    "tests/structural_organization/test_f2f2_witness_contract.py": "914c693f01be18d9de450ca539488abae8eaf6eb",
    "tests/structural_organization/test_f2g2_binding_contract.py": "f8aeac754ce6cc31c6bc9d68f6b141ecbcfb1f98",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "0ba678f6b29cf43f7b5d51dbde2586c0ee59c45e",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "ae7582786756649de83ead6f5e9151350cdba6c2",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "bdaa443c956ea704ac3508938327fd4e9becc36e"
}
F2I3A_ADDITIONS = set([
    "graph_engine/contracts/selector_preparation.py",
    "tests/structural_organization/test_f2i3a_selector_extraction.py",
    "validation/profiles/G3.0.37.yaml",
    "docs/audit-engine/AE-46-S1.20-F2i.3A-Neutral-Selector-Extraction.md"
])
F2I3A_BASE_TREE = "83fabe49af1948999000d7bdc358c65215a4473b"
F2I2_TESTED_TREE = "798bdb7930403173a111c89abca38d1ce165b6e1"
F2I2_TESTED_BACKLOG = {"docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "180f1f1ab95ebff92a9a74b0d72a4c665dff79f7"}
F2I3A_FAILED_TREE = "aa7a35fabef30ca41389e4227587dfa49305b5f3"
F2I3A_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2i3a_selector_extraction.py": "8cabab210b8d0c86123ccc5810ee9c0d705b8fd0",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "79eb8cfa02e33aa966cfe94f8959749e715ffdb3",
    "docs/audit-engine/AE-46-S1.20-F2i.3A-Neutral-Selector-Extraction.md": "188c77d36cfbf793a9ac1fa089f5586ae8081373",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "613055ea90fd928fba89d098618712b88e3d9471",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "2faf316045eba9ce3e03d99a383034feb20e4e81"
}
F2I3A_CORRECTED_TESTED_TREE = "59485625396f43828ec7565c948dfa2dd0abbfd4"
F2I3A_DIAGNOSTIC_RECORD_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "361c52ecb52fe6486c21ee29b269c5bb1e7159ad",
    "docs/audit-engine/AE-46-S1.20-F2i.3A-Neutral-Selector-Extraction.md": "cc19cfd05bf2aeae23957b004b288f17d2ab542d",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "06eaf7e2c5383b6be8d0f1cf7c734dd386c360a9",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "604a4244c6ddf1b4f1a4e4ca519de26b66c271cd"
}
F2I3A_PRIOR_DIAGNOSTIC_TREE = "944fb13dbd90c27c9abd5b464b4402ad264ae05f"
F2I3A_RESIDUAL_RECORD_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "4b07718bcaf4ae0e503aee696e70b7bb28d0e948",
    "docs/audit-engine/AE-46-S1.20-F2i.3A-Neutral-Selector-Extraction.md": "5af3515607dc70dd798a24e8d8f7314fb0c8f1f8",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6b7e741cb3c2c946902bff32e4a07564bea0866a",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "c295b1b5559bcdbdbe26c6f70b25dca7e5019747"
}
F2I3A_PRIOR_RESIDUAL_TREE = "b5ddb576be4ec49d4dd8c14053d3e46349513fb7"
F2I3A_PINNED_RECORD_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "703a7e1d3ca238f5108db57c10bb4ee7fb9b3926",
    "docs/audit-engine/AE-46-S1.20-F2i.3A-Neutral-Selector-Extraction.md": "3c8c785a50c2e4ccdafb33a63d9955cc7b788eb7",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "9378f33ccaba780f3db26d70e0ed488554695032",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "886bc3bf7a4c9ca1197e6c439c57f80c56ae5396"
}
F2I3A_PRIOR_PINNED_TREE = "b75c319c24a410b2b1228050052d0347cd8ce152"
F2I3A_CONTRACT_RECORD_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "4acd20cb602a82460d4027d2a652b0f26539868e",
    "docs/audit-engine/AE-46-S1.20-F2i.3A-Neutral-Selector-Extraction.md": "3a1150e723a277334dc204225db9c9c295b77c37",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1ec5b8b71b51c3b97f3119b23a360a428b179906",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "bd2bac7bd482455b0bb04021cb99d8ba24ccf1c6"
}
F2I3A_PRIOR_CONTRACT_TREE = "41ccb3eadf17ba3f14db7d64f251a6ce25a98b96"
F2I4_RECONCILIATION_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f63857c15269f97652933699e713aa9940afbc75",
    "docs/audit-engine/AE-46-S1.20-F2i.3A-Neutral-Selector-Extraction.md": "4a918039910061ddf76ffc9737ead8a43778fb44",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "bddaee6af3ec817cdab7c4adbe4e2eabba9333a1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "e3cca0c5fd5a6e9f56e797e6c8c6c6832884f826"
}
F2I4_TESTED_TREE = "a7947b7c38d2e6d8aec67e65c51d079b6aad8b21"
F2I4_CLOSURE_RECORD_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ed8d2ef377abc556a7e075bc548812b380f9e90b",
    "docs/audit-engine/AE-46-S1.20-F2i.3A-Neutral-Selector-Extraction.md": "ddebe3d7b9ac1cd8a62530b7c1683d58227c66f8",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f18ea19c0174f0138a312c02195bf1794324f3da",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "94af4297507ccdedcabda6e9bddfac9b9ddc6286"
}
F2J1_BASE_TREE = "5495f2e9c7f75cbc2e62e318cbd54582f52c9014"
F2J1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ae41c7bb9d506d0efc7de8aeb3d1d9d8e9db6174",
    "tests/structural_organization/test_f2d1_query_boundary.py": "feb51bf692f579a07b4b00c431ded0a1d00508e0",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "1e9ae70617accf753c658c790cee648a7fea3c2b",
    "tests/structural_organization/test_f2e2_identity_contract.py": "786b51f368ed6a7e5641f13f1271149ec4843568",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "a1eaf1e6a24ba069673dc363d431f11081cd0d7d",
    "tests/structural_organization/test_f2f2_witness_contract.py": "5fbf416f587cfb7f0222dc808f00790877041b1f",
    "tests/structural_organization/test_f2g2_binding_contract.py": "0e25d77c424a1fa423e49d1624e3dd5e28de489f",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "55fadcec7033b474f1f7f60925967ebac19534db",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d7bd2e35b82bf92a7b46fbb71c67108a0dea69bb",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9769547e3f46e67a421c6cacfbe7de6905ce41b6"
}
F2J1_ADDITIONS = set(["docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md","tests/structural_organization/test_f2j1_scc_boundary.py","validation/profiles/G3.0.38.yaml"])
F2J1_TESTED_TREE = "ec4ea365ebcc67d81fa8f1d0b94b659cfa78220f"
F2J2_RESEARCH_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "cd2a2f1ffb5886c73bef4a5b068c35a3baebd218",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "c6f540e484cbb2bf7ae9f02be44c86466cf3f1fd",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "501b42754fdcebb2e775e8c8966563befc55849b",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "35a7f4932d88a45781de3a28fe861df147c4e0f4"
}
F2J2_FIRST_RESEARCH_TREE = "3c221c6f64d8ea02b6850952f0235a1d9ba296e8"
F2J2_EXTENDED_RESEARCH_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b33e645dc529d072b2ac2cfd8999f0f8f684e5e3",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "f450f4e3108bbbda4051b5b11ea84fdb637d0e54",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "494f2899910c76c4e861af9150911f0bc16208b1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "49626013a73ccf7f95b874ce4feb50e1d5b8f739"
}
F2J3_BASE_TREE = "03276c2af810798d5ba2bae78ef9ad564830b284"
F2J3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "241d30171d9fdf370ec9a5dfc71d093ea02e96d1",
    "tests/structural_organization/test_f2d1_query_boundary.py": "483f5a975a20bd05d1d9963d976d1176268de65b",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "06ba208d6814cf1477c5f107d1f80e0d0629fce9",
    "tests/structural_organization/test_f2e2_identity_contract.py": "f97ab59b4298dc11709388ccc52ceba6538bbeb6",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "22611a12a3c166eb46e5ab8c8842626343b3e10a",
    "tests/structural_organization/test_f2f2_witness_contract.py": "e5728a1c8823a8db5258b42764f5a1e736c2a4a2",
    "tests/structural_organization/test_f2g2_binding_contract.py": "9191935d68113d7cb23d80d281bf2124442930be",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "a768aa2a7c27d843c191e7a973002cb9033dcf4c",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "379490a909869a50385e62aca139a0857df5bba6",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "c1656131bfe2b09ca79306f88f26ddad66c9f162",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "0bfe9a46cb020a7f36b5865dbb72bbc98c543523"
}
F2J3_ADDITIONS = set(["tests/structural_organization/test_f2j3_scc_qualification.py","validation/profiles/G3.0.39.yaml"])
F2J3_TESTED_TREE = "da6b619ad55a634d012e7cb0c6f3a3e3f9f90594"
F2J3_ACCEPTANCE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "800c225f6028d7d09f6acb50ccd2f593ebee23d6",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "fc35ef0a3deecec0edad656735426281334cef0d",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "2e28063cfeab3c162d303f7e89420505d8b722ee",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "baeb2fd171903adf716bcffcc4739107ba251e0c"
}
F2J4_BASE_TREE = "f2c24d5871283f76f7a128aac96f7a0fd8f5689e"
F2J4_ORIGINALS = {
    "audit_engine/semantic_audit/graph/analysis/impact.py": "b75f2185d1f8776be644c8a6d84d54f166d80ef7",
    "pyproject.toml": "602fff2dd7b8162858ec52e8e3a048de85b17620",
    "tests/structural_organization/test_f2d1_query_boundary.py": "35e5df8dad3974146c7aab421e8f85c7e2dae6ab",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "ee66119f4dfee33ce73675d36dabb71bcd30698b",
    "tests/structural_organization/test_f2e2_identity_contract.py": "58932ed8b282ea785d0b69d62953962a63db0ae6",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "d18515474079437d1ca1e7dba99eea340c576aef",
    "tests/structural_organization/test_f2f2_witness_contract.py": "56933292ac294b365b3e9e03ac5c11c9ca3bda35",
    "tests/structural_organization/test_f2g2_binding_contract.py": "56d5e5277253fae59cb4d53e193acb799b80e127",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "b97bf47a29dc3a7a1a1c99e7f7244505cdb6c63a",
    "tests/structural_organization/test_f1_packaging_baseline.py": "4ccd5e34477937c2fdc968d603f609777623da8f",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "160b2fc65e00e161cb23f9b8fe578224a1c25efe",
    "tests/structural_organization/test_f2j1_scc_boundary.py": "dfefbcf2727663989535fced64dce5c4100c6460",
    "tests/structural_organization/test_f2j3_scc_qualification.py": "120278b91ffc8ec6bf8d67f6b4a445caa728c5ed",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "aefa621894a4bded6440612418970bdc17466e9f",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "7c698c758285a82ac7a834449121ab5f04fb0997",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "260dbbee2685a4c824987a50a87893c73f6d26f3",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "4e8debc6f895eaf4377cb0b71a51575819848d30"
}
F2J4_ADDITIONS = set(["graph_engine/algorithms/__init__.py","graph_engine/algorithms/strong_components.py","tests/structural_organization/test_f2j4_scc_extraction.py","validation/profiles/G3.0.40.yaml"])
F2J4_FAILED_TREE = "17a90105a0d4cf5c80448c4aac0ed227f74a0dd4"
F2J4_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "aa32b97991b180fb5f6b05fca33ae021a6ac6027",
    "tests/structural_organization/test_f2j4_scc_extraction.py": "930ea2af7810306b9f2761f1c138de29815096c6",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "0629f43d25d500b5071c582cc936a9d703ce70f0",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b6713ef1c5349f0fc1b72b8b5244174aa3f1574f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "02ea47f5ab1baf012974015313cc2fc94b9427f7"
}
F2J4_CORRECTED_TESTED_TREE = "32ab19fe92614a260fa57bb766d219cd3975684f"
F2J4_MEASURED_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "3fb2bc37047f93d5b7b985809a56ec63d5b1389a",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "d9773c5ef19b34270000de70923739363c167d52",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "e8c27f11b2b0edc04e473d465ea62def46b3e985",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "a0b3544f98e408f82c7b76015568d59ca608cba7"
}
F2J4_PRE_PAIRED_RECORD_TREE = "2692a08c981857837c844dd4bc17fd07c6e15601"
F2J4_PAIRED_RECORD_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "cd2202445061d00a93720ac29722a7f642aa230f",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "10259da4de22b5af37f98274611b89d2de917fb8",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "067cab0ab1e56e010b72c179beb788d2c6f54a14",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "7e30cae6c5b14664147ae8041e3b1f4360da5dcc"
}
F2J4_PRE_RESIDUAL_RECORD_TREE = "6fe254f28acdb5dabed4023fad5ec38f7fedbae1"
F2J4_RESIDUAL_RECORD_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "752727645302361c2d476aa1f53757b3513b8f0b",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "f88b0e27a866c0fea034270690737de5b90d5a0f",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "85b902ed64329e1b28fa47f540314e67ef69e015",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9d29b409b074d69af9b6dc6cdcab8bcf23d23004"
}
F2J4_PRE_ORCHESTRATION_DECISION_TREE = "ab9e203f001d7a919cf571c986e92ecada302a00"
F2J4_ORCHESTRATION_DECISION_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "79cf26b1a8f2d52d0e27e7d898659a1dad1a79e1",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "cadfb6791484ac6d3b6c7151692845b4201324f6",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9f4999f652579afc9d88f0c2a8e7f19d5b1ca65b"
}
F2J4_PRE_PINNED_RECORD_TREE = "a06ba18c98e51802fbcdd4b6d83215c65718abd4"
F2J4_PINNED_RECORD_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e64a1c51160928821ea1d30094dc38ed5676868b",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "ed849271acd21e7294e3205744d962a243d2b2a5",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6c68e97639a6a70c6ab1ead7c2d4748fe4cbd81d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "fd0da2d450a5aa0d2375a7524ade0251ffca6369"
}
F2J4_PRE_CONTRACT_RECORD_TREE = "fe8516070eea9b821431006c01ee36df64d09433"
F2J4_CONTRACT_RECORD_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7374f84ad068b3c042c858305f73a69ab8361136",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "52df723fc960ae75f8bb295014102fdea115025c",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "51b9c11e0e6f6ecd2f2a3d8be556177031edc73d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "e626e9af667ba4ab867fb041eb671945f7bf1f06"
}
F2J4_PRE_SPECIALIZED_RECORD_TREE = "2712a4e8a008d182b94ac274018f70060f6572cc"
F2J4_SPECIALIZED_RECORD_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "774bb831b2dfac31004d7dede1774b4ac1dae787",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "fc92c2b44869f058399bba84683738d23cf131bb",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6b9d0de538c863acfce6f31f8534d93061d95951",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d98f21e84b9fbdd6090af9158f6e7cefebf9ccdd"
}
F2J5_PRE_ADJUDICATION_TREE = "af6eb5f6a0be41640ee96894728563042de0762e"
F2J5_ADJUDICATION_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "82667d2a2b2aeb1e3ab11e779305ef1b3f47c609",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "c3e4da10f3d0ea75b647a4ff76be1d3508cf62a4",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "2a0cdf579e57a2dd7e54e8718337591f967aa8f5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "4c61e974d22d9426aad183535e9881947ef1a3cd"
}
F2J5_TESTED_TREE = "b483b100791b58cc025bfdd69dc50f58d9ce4ea2"
F2J5_CLOSURE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "128f8ca18e1e3010bc530425532f8b60b3398159",
    "docs/audit-engine/AE-46-S1.20-F2j.1-SCC-Computational-Boundary.md": "e8d4e40c836100940ae05457fbd2c1f0fe4513de",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "edd7600fff8101de6bc970b20fe9be26cf1754c1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "c070779c1454bbc70b4171ffb6e9f849aad24be3"
}
# R3e.1 is characterization-only; undo the candidate and the separate
# R3d.5 acceptance/decision documentation before historical reconstruction.
# R3e.2 adds one opt-in runtime module, qualification and exact package delta.
# R3e.2 census correction preserves the failed measured tree exactly.
# R3e.3 and post-measurement R3e.2 acceptance documentation.
# R3e.4 candidate and R3e.3 measured acceptance recorded atomically.
# R3e.5 qualification and R3e.4 acceptance recorded atomically.
# OI-10 R4b and prior decision/acceptance documentation deltas.
# P6f acceptance and P7.1a investigation-only documentation.
# Preserve the failed census tree and its regression-scope consumer exactly.
OI10_P7_1C_FIXTURE_PREDECESSOR_TREE = "67043f1ab25b690f32f1eabfd89d247be130d977"
OI10_P7_1C_FIXTURE_ORIGINALS = {
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "d73c9a10d47461c1a895c2dc6ff325dcbd6f53ae",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "1b34d9e9047d3615a36c28247235723146009d76",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "97d6bfa55381bbd30fc2393f31644b69a8e2a82b",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "9ea6a98e95645d4ebecd0c2402c1a91f3c0b9459",
}
OI10_P7_1C_FIXTURE_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1c.5-Residual-Fixture-Ownership-50135204482.md"}
OI10_P7_1C_RESIDUAL_PREDECESSOR_TREE = "f4e0deaf85da428e1be8595c24d720bade998dd9"
OI10_P7_1C_RESIDUAL_ORIGINALS = {
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "1f45bbd329cc119903363cbf5cc8f7e79d991c83",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "48e7e24859938a2f4f771522194e16b2742f4e98",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8eff468f27100fd80c8e38f0ea1e0e363a452a21",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3677244c7d0c6faca8f5db08f6031009534c2c00",
}
OI10_P7_1C_RESIDUAL_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1c.4-Residual-Ownership-Behavior-50115750064.md"}
OI10_P7_1C_BEHAVIOR_PREDECESSOR_TREE = "c1e6766a1486e06f5ff7b2a72cad304a3fd00ed4"
OI10_P7_1C_BEHAVIOR_ORIGINALS = {
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "f02f1e1df126475dcbc4465a5dbb032ebfd844d9",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "6547fff9af20f725d4558ce2d2f3547252d8627f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f908425ed20675e8b290369fb939b5985d9db29f",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "cd1555135a8ec0788e4f014152c351f5e2863185",
}
OI10_P7_1C_BEHAVIOR_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1c.3-Paired-Ownership-Behavior-50110528346.md"}
OI16_C1_PREDECESSOR_TREE = "d6620de636ff6a3bde12fa29afa5badb728d6c47"
OI16_C1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "3822293e396288f622cd4a829cc9c05c915c98ea",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "686581b95e9ea3fe553fa347200a27c15f7d09eb",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "24f55f8d58e864c06c9fe64db9ce1ea8e96cbf82",
}
OI16_C1_ADDITIONS = {"docs/audit-engine/AE-46-OI-16-C1-Separated-Validation-Evidence-50105606791.md"}
OI10_P7_1C_ROUTE_PREDECESSOR_TREE = "81dd08595a4f0b4257ce4fd9c8a138f861adb74f"
OI10_P7_1C_ROUTE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ba8b219d29c89723aaba575630a4f8cdcf8629cb",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "38bb2ed71a6d3d496c7dadbfa362ac0a18a9dadb",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "841aa1e8b6524301fe63038663fa460afd36cb08",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "ba04d472c227e919d117ae27d242815f25b73bde",
}
OI10_P7_1C_ROUTE_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1c.2-Ownership-Route-Cohort-50100916456.md"}
OI10_P7_1C_MEASUREMENT_PREDECESSOR_TREE = "2d6fde22a2a3ce561d152f9a72d56d00d64eadc9"
OI10_P7_1C_MEASUREMENT_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "534b6afe3bd19088e9cedd96cab1e07bdcbb1f29",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "b41a2821a6788e7b4365093231747b24d12a26fc",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "157d973da9e4f180f649d4dd8d00ddc5a92c41b6",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "28d55ca7b745c4524988bb655af39b65ad1cc5bc",
}
OI10_P7_1C_MEASUREMENT_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1c-Alias-Ownership-Census-50080118964.md"}
OI10_P7_1B_CLOSURE_PREDECESSOR_TREE = "43eb9c0bd6673e04752f81b300e43e9e1323635e"
OI10_P7_1B_CLOSURE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "0fbefe0a6bf3ec8c4ffd6a6c478244016a67bcf1",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "28ec96a8765d0b5e8bffbc90faa9e3c8a70ad83f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "4b0ad53d182436dfbad1617ef7578bb92fb09107",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a15556a8f78d270096d83f7347a047b5fd31895e",
}
OI10_P7_1B_CLOSURE_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Consolidated-Technical-Closure-50048390641.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Consolidated-Technical-Closure-50048390641.json"}
OI10_P7_1B_REMAINING_EFFECT_PREDECESSOR_TREE = "95b1b0406a2e1a70ddefdf24a9fe1280e1ff0e45"
OI10_P7_1B_REMAINING_EFFECT_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "dcee282fbfce656190d75ea25a1ab23f4ccc1f78",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "272ac1ce1ba18d4923e87a4f1365c4625f8abf31",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b77ec5b25fd45a864f6e47094c30b1d278436c4a",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "e7b0a798f91b7a11550876573d5fbb3b1ffb088a",
}
OI10_P7_1B_REMAINING_EFFECT_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Remaining-Effect-Routes-50041205696.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Remaining-Effect-Routes-50041205696-other.json", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Remaining-Effect-Routes-50041205696-tools.json", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Remaining-Effect-Routes-50041205696-tests-a.json", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Remaining-Effect-Routes-50041205696-tests-b.json"}
OI10_P7_1B_AUDIT_EFFECT_PREDECESSOR_TREE = "ee384d621c1fdec32af09f6072d922b2e3e179e2"
OI10_P7_1B_AUDIT_EFFECT_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "6db4de8293d4f696802008073e8e0bb3d6b42217",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "df8bc04bcacb2cca6453cf86b8fd8401bf8e89bd",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "fc7f389bc82b857361e9694efc25da3674ca79a7",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "20ddbc19cd84ba40c2e82f666718ac501ba140a3",
}
OI10_P7_1B_AUDIT_EFFECT_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Audit-Effect-Routes-50030716263.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Audit-Effect-Routes-50030716263.json"}
OI10_P7_1B_EFFECT_PREDECESSOR_TREE = "9e0592fd1f7f235303e1f4c8ed8fdeb17ad905d0"
OI10_P7_1B_EFFECT_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "cc9c9face73689145bb6bec9a8d98a13bf4b029e",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "c68e76622ce41b7221c17cc750c6b4142c36b1e5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1d1665cb1ef6da15fd530f34a27567b25b719874",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5a9a123acc420aa46daf81a20de93965fec6c49f",
}
OI10_P7_1B_EFFECT_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Graph-Effect-Routes-50027340657.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Graph-Effect-Routes-50027340657.json"}
OI10_P7_1B_TRIAGE_PREDECESSOR_TREE = "98eb91e72fc1d3c4ba6fbcaae05e89207c9069ce"
OI10_P7_1B_TRIAGE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "57ad8c348e5c5e4a193f688c7e4653f9ea6a2812",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "f6c5840dda0e21e082861542d012d73dd1525959",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "7ccf538c7a7d8f3c4b7d5f4189af3e0873773a87",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b81f051bd278b2cbbce2b659a140a049033be36a",
}
OI10_P7_1B_TRIAGE_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Full-Population-Route-Triage-50020279540.md"}
OI10_P7_1B_TRANSPORT_FAILED_TREE = "4f6ba18f5c59154fcab5ee2971c93e4f5f98f6a6"
OI10_P7_1B_TRANSPORT_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "c518e62ca16022b62c0f01e80cdd57dda89860ff",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "61c53da843e058623656fbdf62f0c8332dd30bc1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5c481a1372a956aa664abd5ebf0f24d87650c68b",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "bbd0f201dae21dfb9f6b3768b81fd38740bc5d19",
}
OI10_P7_1B_TRANSPORT_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Evidence-Transport-Correction-49913042799.md"}
OI10_P7_1B_MEASUREMENT_PREDECESSOR_TREE = "7e39e52547abae15f888f9185cf49bcf314626fc"
OI10_P7_1B_MEASUREMENT_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "177b5507bbf7389d7c81aaf7d3ed9d332979415f",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "09b0908671ec7b4481ec0e1b22741eda0baf67d6",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "154f84d59530e523f4beba771f479eeed66ce29c",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "8ba10a4d39c444aca9e18b13d90f5c1578fd957f",
}
OI10_P7_1B_MEASUREMENT_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Mutation-Route-Census-Measurement-49905785990.md"}
OI10_P7_1A_CLOSURE_PREDECESSOR_TREE = "29714452759217b26df218ed444aec796e29d8aa"
OI10_P7_1A_CLOSURE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8706f02e901f33c8996af08f033168eefaf60676",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f64683f0c7feeec313f059a4a274063737f6e4a8",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "15f5cdb6911c539a4df3488f5c83ea2e05421bc9",
}
OI10_P7_1A_CLOSURE_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Consolidated-Technical-Closure-49897037106.md"}
OI10_P7_1A_DYNAMIC_37_PREDECESSOR_TREE = "7ebb2045080c3de1ec3bab4740342ff1fb8c343a"
OI10_P7_1A_DYNAMIC_37_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "3cc44c6e633d6408b2ca21247127b3506b1b9845",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "818d2b5c20a227dd24d6e2d0a020205b8a88816c",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "0529d1084f1e1733045414a4a28a633a79a05904",
}
OI10_P7_1A_DYNAMIC_37_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Dynamic-37-Remaining-Mechanisms-Classification-Closure-49850138597.md"}
OI10_P7_1A_DYNAMIC_36_PREDECESSOR_TREE = "8c70ae54f583820ba74bd96bc8e404c6e24231b0"
OI10_P7_1A_DYNAMIC_36_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "24160b58acdf9ad95155de9137a7bf880c0d9a71",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "0342c2d86301e64c5202f511507b1e7849fba92f",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "501923305741fa39a19053d065d4add4ecf97f4e",
}
OI10_P7_1A_DYNAMIC_36_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Dynamic-36-Test-Mutation-Dependency-Substitution-49845199705.md"}
OI10_P7_1A_DYNAMIC_35_PREDECESSOR_TREE = "508c7a4aac5c22ff2a119cfeb80a9d9e703e7c66"
OI10_P7_1A_DYNAMIC_35_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "fd3ad77f4bd146a556c1994dc0b450950d4b548e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "082c4e1b2f9ee46650dc63766b3ba3669febd487",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6e6094fdad8105859cf56c6d88fcfd1bf67faacf",
}
OI10_P7_1A_DYNAMIC_35_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Dynamic-35-Reflective-Access-Capability-Boundaries-49840642944.md"}
OI10_P7_1A_DYNAMIC_34_PREDECESSOR_TREE = "52a63a574114db355e7d83a3bf580e065220f4e9"
OI10_P7_1A_DYNAMIC_34_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e27cd92858b0e0963d700dc9015e0bbb9affd6bb",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "dc75013b8bc2ef268f7203af2fa411b48b63d86e",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "806cbd9c47fdbb2de80c6233a4ac2795f0843a69",
}
OI10_P7_1A_DYNAMIC_34_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Dynamic-34-JSON-Deserialization-Reconstruction-49832651661.md"}
OI10_P7_1A_DYNAMIC_33_PREDECESSOR_TREE = "f51e5fbcac3ca04e7578472bc6c962a2f4cf340d"
OI10_P7_1A_DYNAMIC_33_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "42affb467cc63b6217ef4dcdef2be0e510f4feba",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d526a59aa56f5872332d3c9cb46c3204df12ad48",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "31a6f2876e344514895973aa2c8eb894ded4713b",
}
OI10_P7_1A_DYNAMIC_33_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Dynamic-33-Regex-Compilation-49828575607.md"}
OI10_P7_1A_TEST_FACTORY_32_PREDECESSOR_TREE = "50fa9b063cd3ff6c2ab9e485c1e9dbe0fa7e16f4"
OI10_P7_1A_TEST_FACTORY_32_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "c935729170d306313ad4664c6c0e2cfe4c2e4202",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "649eb0a3c8e985ab6face6833052038ef6037e73",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d25a10ed658963b9d21b839514ff60433c316d64",
}
OI10_P7_1A_TEST_FACTORY_32_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-32-Moving-Gate-Closure-Dynamic-Protocol-49817363949.md"}
OI10_P7_1A_TEST_FACTORY_31_PREDECESSOR_TREE = "1edefbad5829ac893f6513e2e56b058955c7d3ca"
OI10_P7_1A_TEST_FACTORY_31_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "3cee87950551869a49f2b17fb5d2de5037a5df09",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ccc4ea8612de25edfd53442cabe244c8082e7dda",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5dc3bbda02d3afda9813fb8879c75f685da7af2b",
}
OI10_P7_1A_TEST_FACTORY_31_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-31-Semantic-Audit-Factory-Closure-49813508980.md"}
OI10_P7_1A_TEST_FACTORY_30_PREDECESSOR_TREE = "35827845f133b8bf9a3fa374b1592b8d3327fd53"
OI10_P7_1A_TEST_FACTORY_30_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "9d10f1e9dacbd88b8b9224ef93809c6bde6d83d6",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "3d09cb5d0c5c719f308420c2d3c11df2b808d3d7",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a1c376a19b22ec9d9f522a282f7ad3e0587d2219",
}
OI10_P7_1A_TEST_FACTORY_30_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-30-Semantic-Evolution-Identity-Replay-49805956965.md"}
OI10_P7_1A_TEST_FACTORY_29_PREDECESSOR_TREE = "18eb1322af3d9dad6735ebabc610615f0b0026d8"
OI10_P7_1A_TEST_FACTORY_29_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "a5b9b70a394a019a7b1abf5ef0427f870dbef4a1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "0d07fa435134730dec70f769c6f122d4936a20e9",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "2aa5096b3f99516b5352c5bbf5162748a2189255",
}
OI10_P7_1A_TEST_FACTORY_29_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-29-Correspondence-History-External-Admission-49794537787.md"}
OI10_P7_1A_TEST_FACTORY_28_PREDECESSOR_TREE = "6d40f184652dbb053edd8f407b70277f2f71a996"
OI10_P7_1A_TEST_FACTORY_28_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "6d4da5281a27b9b323e9b782b32dcd7eb24609b4",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "768c7bc8ec6bc381f94a411eb608fdace2e295f9",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5e6c4f4889f9b17ec2417ea7b94ab23346390f12",
}
OI10_P7_1A_TEST_FACTORY_28_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-28-Semantic-Audit-Release-Provenance-49770535634.md"}
OI10_P7_1A_TEST_FACTORY_27_PREDECESSOR_TREE = "9bc7e5a430805d3f3b6f7d4c58bcc900895f2847"
OI10_P7_1A_TEST_FACTORY_27_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "21134ba6c050a88c41015a08a4cd24d6c6de296c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "54db5ba36eb796f24b6bf50181c61487a0e0dbac",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f83cc8fd96ea04604e0806c89cbcc656f18dd230",
}
OI10_P7_1A_TEST_FACTORY_27_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-27-Packaging-SCC-Envelope-Lifecycle-49738836536.md"}
OI10_P7_1A_TEST_FACTORY_26_PREDECESSOR_TREE = "d26a61c4f885b43b6f05e3825873aff67c143c2d"
OI10_P7_1A_TEST_FACTORY_26_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "2ecca5e34105c0408a5accd2bf9268c9d098359b",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "fd9da3a0ad42cead5803aa6aacbd1af6f5299204",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "bf498c4935d1e068dbf9e40298bb77d2ccbed9fb",
}
OI10_P7_1A_TEST_FACTORY_26_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-26-Intent-Replay-Frontier-Identity-49716712560.md"}
OI10_P7_1A_TEST_FACTORY_25_PREDECESSOR_TREE = "a023b6775b88f78cd0f13272a32e02ece9701fbd"
OI10_P7_1A_TEST_FACTORY_25_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "0e346452e19705c7dae0c257bcbf3d6568a82c13",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "4a86177aa854f3443592a0c8dd388229740b9a95",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "cc55e9382c7dfa2e9a3d688d9465dfc1e41f46cd",
}
OI10_P7_1A_TEST_FACTORY_25_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-25-Detached-Analyzer-Evidence-Binding-49661294879.md"}
OI10_P7_1A_TEST_FACTORY_24_PREDECESSOR_TREE = "d549170402310a709db767fe832a79762cad6fb6"
OI10_P7_1A_TEST_FACTORY_24_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "5084a211ef4a58c9e4e1145667d5b321683eeec4",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "198b6b90e39222bf3c9e0fb33aa0c1b20fd34b21",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f87dc8560ce93fabc4caa5df804ac9d45f674a26",
}
OI10_P7_1A_TEST_FACTORY_24_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-24-Identity-Witness-Contracts-49633163576.md"}
OI10_P7_1A_TEST_FACTORY_23_PREDECESSOR_TREE = "3106bd37a07162353cdfa20275557370005618ec"
OI10_P7_1A_TEST_FACTORY_23_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "6e1f32c719267c9b3c899d08f9484f6b707dfd67",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "7a8e7663897e442392dbaac001d5337bd52491dd",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6238a87d3716f7668639366eae540d667a3e5f9e",
}
OI10_P7_1A_TEST_FACTORY_23_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-23-Query-Operation-Boundaries-49629131303.md"}
OI10_P7_1A_TEST_FACTORY_22_PREDECESSOR_TREE = "0592a987558a82f8b868a025e979d876428b1960"
OI10_P7_1A_TEST_FACTORY_22_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f2a37fc6b858d4ff26c98f5d2b03041192c429d3",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9285804faf94e7ade3f9ff8016153623ac6b285d",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "68cdc90e8e5e35e545151c06cc7e062076148aca",
}
OI10_P7_1A_TEST_FACTORY_22_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-22-Reference-Occurrence-Mutation-49621471660.md"}
OI10_P7_1A_TEST_FACTORY_21_PREDECESSOR_TREE = "a68a75a2952613116f4ebd6bb3885915d53e0380"
OI10_P7_1A_TEST_FACTORY_21_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "75583270a63bbf1a68949d62f6a529e9a34abcfa",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "96124165103fddf17b198ba4fd24bb390de6d2f2",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1cf18f71bc9c8c466e8351ec74c0b1b9020705d2",
}
OI10_P7_1A_TEST_FACTORY_21_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-21-Traversal-Feasibility-Production-Correction-49618163711.md"}
OI10_P7_1A_TEST_FACTORY_20_PREDECESSOR_TREE = "55e4e35445f0b6f47b62e7487ff0abf5fe851cae"
OI10_P7_1A_TEST_FACTORY_20_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "627888aaf7d08aae1dfec9759ae8da00a476995a",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5677df1a824b3dfb606bda17474c5801ecbab776",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3869636be23dbad59d9d3ea8966b1b0de96a3d9a",
}
OI10_P7_1A_TEST_FACTORY_20_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-20-Unified-Producer-Binding-Materialization-49587544479.md"}
OI10_P7_1A_TEST_FACTORY_19_PREDECESSOR_TREE = "aa09c3fcd8a85b79f88bc293e33b111a345f6b55"
OI10_P7_1A_TEST_FACTORY_19_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "10e7da395e0840c220b605fbeda648a68068e086",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "98ef92e46363926d27f200f566e627c855c68107",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "ad42f5ecac1790a3e31c7d6c65182633531020bd",
}
OI10_P7_1A_TEST_FACTORY_19_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-19-Finite-Production-Optional-Native-Consumers-49568797079.md"}
OI10_P7_1A_TEST_FACTORY_18_PREDECESSOR_TREE = "57e04dac20285144fd1167d990ba947884bd1390"
OI10_P7_1A_TEST_FACTORY_18_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "191120147d6e1b06a8c0de98a01b0b5a4ba41ceb",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "a03739f5d9f01b50ad403a580b28267f5d4e1afb",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "96203c278fcf6a09fa82900a47c3e736a518a2e8",
}
OI10_P7_1A_TEST_FACTORY_18_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-18-Historical-Binding-Optional-Native-Integrity-49514387678.md"}
OI10_P7_1A_TEST_FACTORY_17_PREDECESSOR_TREE = "1d24b302529bcd8ec4040cffd7d0746a70c442eb"
OI10_P7_1A_TEST_FACTORY_17_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "16f95a0d10cf42b32e7d4cf30ab33577a33d0020",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "aba316a0e7fbcaf7e711a97cc456dfbb2d588ac4",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "691c4a4d372b3e04bd26258c806a5a098d026f8c",
}
OI10_P7_1A_TEST_FACTORY_17_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-17-Unified-Traversal-Mutation-Consumer-Conformance-49490358900.md"}
OI10_P7_1A_TEST_FACTORY_16_PREDECESSOR_TREE = "ece909482e212a3a8169f4b76cdede5e74805426"
OI10_P7_1A_TEST_FACTORY_16_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "24badc3ad6740ef5c7641dc8b5f56d0f3165105f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b0b78a45e9800539cdfa5179d4e4db75f88cc992",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "510dc9a2bbd482bddbab0d5ee00e45d37e427d6c",
}
OI10_P7_1A_TEST_FACTORY_16_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-16-Construction-Fingerprints-Snapshot-Native-Integrity-49484979566.md"}
OI10_P7_1A_TEST_FACTORY_15_PREDECESSOR_TREE = "f9a3b217e404aa06641df4cff258e28f9315a025"
OI10_P7_1A_TEST_FACTORY_15_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7303004a95b874e54313f9dbb613a96e9c63352f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "353a2a26f98aa77b0e9949c8bc0a074f602d753c",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "74c5083b026edcecf1a34e7465bfce47b769f443",
}
OI10_P7_1A_TEST_FACTORY_15_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-15-Envelope-Lifecycle-Durable-Reservation-Journal-49473758617.md"}
OI10_P7_1A_TEST_FACTORY_14_PREDECESSOR_TREE = "43ac728c41b2a4e43a3819aeadb7f24da5f7d3ff"
OI10_P7_1A_TEST_FACTORY_14_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "2227dc107ff1a9ddd5b5ef5f9d4f2532561cdbf5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "3acb43408a787cb4917126ff27488b2f2f1fcb5a",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "0d1adbedb1415e5dda865ab6fa9adde27d5937d1",
}
OI10_P7_1A_TEST_FACTORY_14_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-14-Ledger-Transactions-Reservation-Consumer-Binding-49385895050.md"}
OI10_P7_1A_TEST_FACTORY_13_PREDECESSOR_TREE = "234dc88747684b320ffea79d9c0f7be4910102d1"
OI10_P7_1A_TEST_FACTORY_13_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "02cdea1dac36f71e608822600c5c66ec03a67782",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "3c61b0b610c54a131ea299770cbe37bc55748a9f",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b10b09d46d72474f5da3fbda8a69697411b52636",
}
OI10_P7_1A_TEST_FACTORY_13_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-13-Approval-Bound-Evidence-Execution-Trust-49383041918.md"}
OI10_P7_1A_TEST_FACTORY_12_PREDECESSOR_TREE = "c5a816c27a69326fe6799c5f4625f3048295dd63"
OI10_P7_1A_TEST_FACTORY_12_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "06c9039f5d1a719bbbadbe6193ceee2d0e238d6a",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8d0dc78069e149210e68e2432d1df900be2a9a0a",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3457a31b604b5a60ea6522011bd985baed4e269d",
}
OI10_P7_1A_TEST_FACTORY_12_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-12-Detached-Native-Conformance-Snapshot-Integrity-49375581493.md"}
OI10_P7_1A_TEST_FACTORY_11_PREDECESSOR_TREE = "2f31f498fb8bb0fb3066579b2adedfd6da5e0615"
OI10_P7_1A_TEST_FACTORY_11_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "c12b8b4b46685f5e3ed3c857bb87e0512e80ee38",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5e978133692fbe22da720713ffd1a173b523bff3",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "53bfea0f696192c76c054452629a979b2311d5a9",
}
OI10_P7_1A_TEST_FACTORY_11_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-11-Native-Backends-Task-Suitability-49372342912.md"}
OI10_P7_1A_TEST_FACTORY_10_PREDECESSOR_TREE = "cfe94b9eea3a09183bb33e41a17f8c5d3945c585"
OI10_P7_1A_TEST_FACTORY_10_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "77bae7de26d28d26765258f988267e44d99b871f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "14598591157a65bfdc8ff704323f1c57b6044990",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "2b8dbffde293d6293988b3af303bd9c0d265e6aa",
}
OI10_P7_1A_TEST_FACTORY_10_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-10-Structural-Reasoning-Coverage-49364003289.md"}
OI10_P7_1A_TEST_FACTORY_9_PREDECESSOR_TREE = "b4f26617116da743389310dd7010effcb2c38b3d"
OI10_P7_1A_TEST_FACTORY_9_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "15c2f752abed8eb9277fa03f81dcc9d021e37a09",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f0e32f17ac0a884a1509608bfea0d1d9457a1e96",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f2b7f09972ded24e76d4542f1991a1f382eb7583",
}
OI10_P7_1A_TEST_FACTORY_9_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-9-Domain-Persistence-RDF-Services-49356484936.md"}
OI10_P7_1A_TEST_FACTORY_8_PREDECESSOR_TREE = "bc8af9b1d02d81163af43607d43d0ddcf53109d1"
OI10_P7_1A_TEST_FACTORY_8_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "a25d49b45b03cd2f5dcfaaec16477c6979b09298",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "2447184dcd881c4980930f320ad135875d7bd7ee",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "fc6dabb4e2e531a45be32d6b88492eaca5dbb80c",
}
OI10_P7_1A_TEST_FACTORY_8_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-8-RDF-OWL-Representation-49342666844.md"}
OI10_P7_1A_TEST_FACTORY_7_PREDECESSOR_TREE = "077f070440c2af9b7567d1bd5a6adbcdde4ed602"
OI10_P7_1A_TEST_FACTORY_7_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "af8ba6842748bada3554d619b1c9bd4f8c1c307c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ff9625dbc2e0ff42837e196e9bf7370940aa1402",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "469b429e8e31fc0772218d2ed74fe687afc79f77",
}
OI10_P7_1A_TEST_FACTORY_7_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-7-Remediation-Decision-49337836531.md"}
OI10_P7_1A_TEST_FACTORY_6_PREDECESSOR_TREE = "d2323259e10c3de55a06371d86d1d5f349ffaab1"
OI10_P7_1A_TEST_FACTORY_6_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "376d1ff682c5221255274e03ef293efca72e2caa",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "cdb2c03b9a0c4ad21b9e2fa27de180fb8ca3adbb",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "e62c87af67dbbb3688a525e82fd105fd257b304e",
}
OI10_P7_1A_TEST_FACTORY_6_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-6-Rule-Assessment-Admission-49329707456.md"}
OI10_P7_1A_TEST_FACTORY_5_PREDECESSOR_TREE = "8881a77ec5821fb2e28da2457fdaca15d873ce87"
OI10_P7_1A_TEST_FACTORY_5_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "de8ecbfdc5be3fe8bc25792b4807c17d24e339d7",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "4b0b008576d72281a62df9c571e606621717221a",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "4faf969c4ffce04227bba4ce3165bb18a9f5e55f",
}
OI10_P7_1A_TEST_FACTORY_5_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-5-Source-Scope-LFS-Orchestration-49322510707.md"}
OI10_P7_1A_TEST_FACTORY_4_PREDECESSOR_TREE = "550d92e1c1c327b1d40aa2823de2b4b2ce0810c0"
OI10_P7_1A_TEST_FACTORY_4_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "c052376d5ecb398783983479880dc65f8ae0c48c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "7247f98624e415c79afa3ec68739888af9fe0ca6",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a172d93d09e77f17285e5f2fb9705137ae7380df",
}
OI10_P7_1A_TEST_FACTORY_4_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-4-Projection-Verification-49304267451.md"}
OI10_P7_1A_TEST_FACTORY_3_PREDECESSOR_TREE = "ed880bde3732d994a78e7f0e7e17f0047cca82b6"
OI10_P7_1A_TEST_FACTORY_3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "5fdd20c50f4d6a3c96391680babb02bb25ab54f7",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "210cfe589b46e44bcd64c923c628e5ac48c0e910",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "674b4161164a0884c2db6b62c7e0ab880bf2fd35",
}
OI10_P7_1A_TEST_FACTORY_3_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-3-Snapshot-Identity-49294950897.md"}
OI10_P7_1A_TEST_FACTORY_2_PREDECESSOR_TREE = "35a82042ea904beba7f371e97138a8c13a8ee03d"
OI10_P7_1A_TEST_FACTORY_2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "4ccc8faaafc198efedc0de42acf8358d0e5ca363",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1ccf91be5942ab815793d0346cb0780ed12fcdfc",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "eb36aa5540477c6a1bd518032450bbedc6a38c16",
}
OI10_P7_1A_TEST_FACTORY_2_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-2-Assurance-Planning-49284019984.md"}
OI10_P7_1A_TEST_FACTORY_1_PREDECESSOR_TREE = "d7355d96e085b0919b65ba6580fca5718c104b60"
OI10_P7_1A_TEST_FACTORY_1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "630a345ccab02a712ee037c3acd21a6d8b9a965f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d415cc8a0ba659ba2fcd90ee12d88a23d97a6c69",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "41f48b970fa5787a28195782fbb899e176879459",
}
OI10_P7_1A_TEST_FACTORY_1_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Test-Factory-1-Evolution-Replay-49278102438.md"}
OI10_P7_1A_TOOLS_RESEARCH_FACTORY_3_PREDECESSOR_TREE = "493490ed538dfd9cea95395eba7542f60e865f60"
OI10_P7_1A_TOOLS_RESEARCH_FACTORY_3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f16edad7e2bb684c3ae3bbfe22eed1140712f5c9",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "de937c2bc6c7ce56581de9cce157087d149a4cce",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3094e018196a394207f6f8110eccdd616d064966",
}
OI10_P7_1A_TOOLS_RESEARCH_FACTORY_3_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Tools-Research-Factory-3-Scripts-49258409801.md"}
OI10_P7_1A_TOOLS_RESEARCH_FACTORY_2_PREDECESSOR_TREE = "4831bf534b36ddee8aea33781c4b3fbb4097d239"
OI10_P7_1A_TOOLS_RESEARCH_FACTORY_2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "a58fa599f8de7f5ca880086131c1bdd74c713890",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "811f300bdb9c04bb19cc3c999a103cb5f9422af4",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "825f12b6363a8877c10635aa4918c61910a2ed4a",
}
OI10_P7_1A_TOOLS_RESEARCH_FACTORY_2_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Tools-Research-Factory-2-Profiling-49247815011.md"}
OI10_P7_1A_TOOLS_RESEARCH_FACTORY_1_PREDECESSOR_TREE = "ab22c40336c5234a873b0f19289ab6e9d8baf6b4"
OI10_P7_1A_TOOLS_RESEARCH_FACTORY_1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "1521ac97389246c18bfee81f12cb092b924e80e5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "0f25ca14d569afa51ada52d59d17f47bafdd6429",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "10bfd65e529e82456e310f8f51631db697a6fbdc",
}
OI10_P7_1A_TOOLS_RESEARCH_FACTORY_1_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Tools-Research-Factory-1-49243309323.md"}
OI10_P7_1A_OPERATIONAL_REPLACEMENT_3_PREDECESSOR_TREE = "e5f348aa775d21e1fd6e04d068423d7daf165e38"
OI10_P7_1A_OPERATIONAL_REPLACEMENT_3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b94c34e45b165eda68157e8167d8268177c52b3e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "68a8df8b2ca041faa4a7f6ed222e09591feb76fe",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1c91b9b6eb5711cf338c45c1ef8f5377338ef0f5",
}
OI10_P7_1A_OPERATIONAL_REPLACEMENT_3_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Operational-Replacement-3-Completion-49241142119.md"}
OI10_P7_1A_OPERATIONAL_REPLACEMENT_2_PREDECESSOR_TREE = "5727159363e6ff1125dbe4ad009480cfea16c750"
OI10_P7_1A_OPERATIONAL_REPLACEMENT_2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "9cd8db61c2c021df9bf07a800eeb7865b3306b53",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "defe948484484ebf53ff5e15bdfc945d2ac1a503",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "57fbaf709a8421acaed443fbe0f2cee04069944b",
}
OI10_P7_1A_OPERATIONAL_REPLACEMENT_2_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Operational-Replacement-2-Publication-49200788816.md"}
OI10_P7_1A_OPERATIONAL_REPLACEMENT_1_PREDECESSOR_TREE = "bff5f9b41cc1f887bc19b8c5a66991d8353b16cf"
OI10_P7_1A_OPERATIONAL_REPLACEMENT_1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7bb14e7f049ac9a5d529bff0567e30f7ec0b98ac",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "55fb609162b45efb94515f436df5b58deddea977",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "fdc61a9b24c4e6f642d38346643e04b1f8233414",
}
OI10_P7_1A_OPERATIONAL_REPLACEMENT_1_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Operational-Replacement-1-49198221210.md"}
OI10_P7_1A_REMAINING_OPERATIONAL_DEEPCOPY_PREDECESSOR_TREE = "ada68460ea372a212dac29c63374ee3284091c7f"
OI10_P7_1A_REMAINING_OPERATIONAL_DEEPCOPY_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "17cf504e6ed61e410c88a25aee00fa6517866471",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "33b9aa756f990fd95074e66c944ca116fb916602",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "24e7bcc1579238f3678c8c0c0f9241eb09ffde74",
}
OI10_P7_1A_REMAINING_OPERATIONAL_DEEPCOPY_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Remaining-Operational-Deepcopy-49196878154.md"}
OI10_P7_1A_AE29_DEEPCOPY_PREDECESSOR_TREE = "84aa4c48b560112925c3487f131596cf3470038a"
OI10_P7_1A_AE29_DEEPCOPY_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "c8d25dced7dfbfbdf3fd431e12bfb1b7e830c6f6",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8e7096b94caa16bda7f92700fe0dc0be1f50fa82",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "e4dce05d3b5c41cc45e283f42dcec9d089b0a33c",
}
OI10_P7_1A_AE29_DEEPCOPY_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-AE29-Remediation-Deepcopy-49194965217.md"}
OI10_P7_1A_DECISION_PROPOSAL_DEEPCOPY_PREDECESSOR_TREE = "2ceefbad13b3c588c6232aa4bd669fc79dedf0b8"
OI10_P7_1A_DECISION_PROPOSAL_DEEPCOPY_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "6c3e02174d3f1640549afe255d6bd920259fa147",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b22a4b2e9a46b99ae8cd581b0379958caa3feefb",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1c1263cb14fda9d1e354582590cacc7d427ef998",
}
OI10_P7_1A_DECISION_PROPOSAL_DEEPCOPY_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Decision-Proposal-Evidence-Deepcopy-49189884650.md"}
OI10_P7_1A_ANALYSIS_EVIDENCE_DEEPCOPY_PREDECESSOR_TREE = "51ac79e5348565ddc3e00ea9b6ca576ccc804ed8"
OI10_P7_1A_ANALYSIS_EVIDENCE_DEEPCOPY_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "d54f3041b811384be25d4674e51033320952c851",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "793fcd34e891333482091e380f9ceff5b6fcd024",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f8be6ee48f8debb898015ee3287a7e14ae674f04",
}
OI10_P7_1A_ANALYSIS_EVIDENCE_DEEPCOPY_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Analysis-Evolution-Evidence-Deepcopy-49188025051.md"}
OI10_P7_1A_BACKEND_DEEPCOPY_PREDECESSOR_TREE = "bbb58547444de6205ef10afbe58e4655ee5b9846"
OI10_P7_1A_BACKEND_DEEPCOPY_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7a058bd065dce97e23dc90aed3ac95584457fa90",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "0a6ff2c18a4f7db1d44871d15157b5e026219289",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "0fa3922744667e258b6ad0635fbcef62ee2f5d35",
}
OI10_P7_1A_BACKEND_DEEPCOPY_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Native-Backend-Deepcopy-49186476798.md"}
OI10_P7_1A_INDIRECT_FACTORY_PREDECESSOR_TREE = "a99bf2c7c98cc9b7405722d6eb2ce7304533a9e8"
OI10_P7_1A_INDIRECT_FACTORY_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "28971ad408682e7b1b10d93040749e856996af7b",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "7e81ef99ef2fd6e5ed2468c3d8a1009f4c79341f",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1380a2d30b75a3bda1c8f4f0304cdf5b0010693c",
}
OI10_P7_1A_INDIRECT_FACTORY_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Indirect-Operational-Factories-49184644620.md"}
OI10_P7_1A_DIRECT_LEDGER_PREDECESSOR_TREE = "db0afd0276529102a301fe4c1d0a4cd1b8c4509f"
OI10_P7_1A_DIRECT_LEDGER_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "d38c5a670cc28a0cb7f8ba2119957fa66d222e67",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "6aafbb01a352e8514a442a7d25e9081aeb412443",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "0bb0073f14c19c04317dee956286c16b3ceed605",
}
OI10_P7_1A_DIRECT_LEDGER_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Consolidated-Direct-Constructor-Ledger-49181242019.md"}
OI10_P7_1A_STRUCTURAL_TEST_PREDECESSOR_TREE = "8376784fefd37eb7997c3c525206b4001d20eddc"
OI10_P7_1A_STRUCTURAL_TEST_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "5b6807267a640051b487223c210246989fcf7a34",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "309216d51d09b8fbdac106173acee63f46f8eb56",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "41ca2ff5c8000638010a411dabe8188ebd170088",
}
OI10_P7_1A_STRUCTURAL_TEST_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Structural-Organization-Direct-Completion-49177521049.md"}
OI10_P7_1A_SEMANTIC_GRAPH_TEST_PREDECESSOR_TREE = "c3f07bf1059891c3c4faf4e4f938bd36284d9f8f"
OI10_P7_1A_SEMANTIC_GRAPH_TEST_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ce8d8f4b7869f9791ce000d335184b596c210247",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5a4c10961bf58ce442915d2aa1407b3bf5086782",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "9afd8d4f0c632d1bd06b197fdb99806ad6fb3f4b",
}
OI10_P7_1A_SEMANTIC_GRAPH_TEST_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Semantic-Graph-Test-Completion-49176653190.md"}
OI10_P7_1A_SCIENTIFIC_TEST_PREDECESSOR_TREE = "fa8a89fe2c6db0e8b245a08d4ff3fe0c0546b019"
OI10_P7_1A_SCIENTIFIC_TEST_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "4fea29c317a59a2961760d0d5e5989057f4ecacb",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "c5c22461e0003754092298a77330ddcacdd89745",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5bf101648abf444bcaf984d272aa53c79e5da61a",
}
OI10_P7_1A_SCIENTIFIC_TEST_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Scientific-Representation-Test-Classification-49173947549.md"}
OI10_P7_1A_NATIVE_TEST_PREDECESSOR_TREE = "d7f4aad349df1fe78583efa3acc53734de253261"
OI10_P7_1A_NATIVE_TEST_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7872ea4ae15fc20cc77e7a2c858836ae67d38874",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "71fda3556520b8fb1f7f46ebfe2fec2d176f6d15",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "01aec59f54e0744ebaeccfc239a6420221ad5a98",
}
OI10_P7_1A_NATIVE_TEST_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Native-Backend-Test-Classification-49170941428.md"}
OI10_P7_1A_AUDIT_TEST_PREDECESSOR_TREE = "b8520073e0c1cb39c8b71b371b35f67820257fa6"
OI10_P7_1A_AUDIT_TEST_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ee0c557050468c7e7be25e2310044f94c90a3133",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "c6ae54d58a342bd6d64e5188067d85c92d10269c",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "055f40634be6b0ac4163e1c6a96843e5c17a04b2",
}
OI10_P7_1A_AUDIT_TEST_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Semantic-Audit-Test-Classification-49169030590.md"}
OI10_P7_1A_VERIFICATION_TEST_PREDECESSOR_TREE = "e9a31f16432d4e10f638b2dbf85cc00a97d302bd"
OI10_P7_1A_VERIFICATION_TEST_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8c5721a033419190c05af98b78d10d404ffeaeaf",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "e7d2ed7020432d0a58f69cb852895e15d70122e1",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6f1f2a3a87053401b8ef61dde9480d5a6d8fe0ec",
}
OI10_P7_1A_VERIFICATION_TEST_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Verification-Test-Classification-49167328843.md"}
OI10_P7_1A_EVOLUTION_TEST_PREDECESSOR_TREE = "f3aeef19ac8415501815231706509e93ddbfecde"
OI10_P7_1A_EVOLUTION_TEST_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b15c6b523669e05f553d7ee53146b77516c098f4",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "42fc356acf1edbb7dbb6ec08add76a55558a63ba",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "0936532921b0f5f3a6a04e9006a29901c0647ebc",
}
OI10_P7_1A_EVOLUTION_TEST_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Evolution-Test-Classification-49164478239.md"}
OI10_P7_1A_TOOL_PREDECESSOR_TREE = "79fd2b588f59e44442113cf8e8bbdc135e7b706a"
OI10_P7_1A_TOOL_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "0b2a6df13b80086237887c42a5b6a3c0ef62e9f9",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "2ce113780db9b133ae00f6a61316f0c557f795bc",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "eb653ef3c136f90f933acd64a0c5a1910c0b7462",
}
OI10_P7_1A_TOOL_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Tool-Research-Classification-49152895619.md"}
OI10_P7_1A_CLASSIFIED_PREDECESSOR_TREE = "e91998c8eaff2c961f330357c4cf3334a1ba004a"
OI10_P7_1A_CLASSIFIED_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b66ce0f0f8450d0a082e53642a70baa0638c8bc5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9a967cb70fec15b3819bea9a0db5a27b6dfe4695",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d6e9f2401dcb85adba6d6ac1ef17a60d952bc9df",
}
OI10_P7_1A_CLASSIFIED_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Ownership-Classification-49132651492.md"}
OI10_P7_1A_SCOPE_FAILED_TREE = "4a7f222ffd0397a65756d50f8abb1b941071ff29"
OI10_P7_1A_SCOPE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "fb517359b26334f22f925c11be23ca5bd8d86638",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "f1f581e61ef9080406b0d2419373f095ec95c8bb",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "351448c84eb7a9d61158aef59055569e3057e446",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3dff36ecd9014f186c0b893e341720b8c703dcd7",
}
OI10_P7_1A_SCOPE_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Census-Decision-49124524238.md"}
OI10_P7_1A_SCAN_PREDECESSOR_TREE = "312334fcb3bf3748ac2a0059c7e70157d4e294ec"
OI10_P7_1A_SCAN_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "05a7a28ddd1f830f918c99950f5a0ed5e3fd4a32",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "493e0280b5004420f95b40f4fb59b56c2b9d1be9",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "fc2e79984377d9d0d8532b8e5ac62fd399d669a1",
}
OI10_P7_1A_SCAN_ADDITIONS = {"tests/structural_organization/test_oi10_p7_1a_constructor_census.py", "validation/profiles/G3.0.115.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Static-Census-Preparation.md"}
OI10_P7_1A_PREDECESSOR_TREE = "62c1b71eab2ef45ff12de7c7ac5236d9c7dd32b7"
OI10_P7_1A_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e61992eeef0cb559e996ab9006d93dd8551661ad",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "25699dbae0810e899cc3ce16aaf48a5a5a73110f",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "18f363f6f21cd6b4d53c3e133da6179e5eaa277b",
}
OI10_P7_1A_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f5c-Validation-Acceptance-49117134998.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1a-Construction-Ownership-Census.md"}
OI10_R4C3P6F5C_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "9c89ba066761638de783b214b0cea52d7178bf11",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "6131b847f697f88612bca7c4e282d8c76ff501ac",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "94547e8241b96fb2f40c2a98ed1fef11ab96c7df",
}
OI10_R4C3P6F5C_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f5b-Decision-49111158274.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f5c-Consolidated-Qualification-Decision.md"}
OI10_R4C3P6F5B_DIAGNOSTIC_TREE = "fc4a9a6fce081d776e8cd8aff5e5ca0b05fdaf9a"
OI10_R4C3P6F5B_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "cfe0066ca8f34d45669f5e7566a26e450c912e23",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "65f9672d99a02f145a6a139ff2eaa4edbef7895c",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d7ac2f3ea9489458a56c09c4d5cb9645a9346e8f",
}
OI10_R4C3P6F5B_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f5a-Native-Decision-49109827698.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f5b-Final-Computational-Campaign.md"}
OI10_R4C3P6F5A_NATIVE_DIAGNOSTIC_TREE = "a4989deb806032c4d1752cb459a6551f7c165189"
OI10_R4C3P6F5A_NATIVE_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "c8205ee1a84595a449f8f1f301e637b3170fba65",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "6f1df4cdc50b3dda98c94461bd19a9755c80fc1b",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "bef2f16ab278042aaaf30e877ed4585a791b6658",
}
OI10_R4C3P6F5A_NATIVE_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f5a-Decision-49107492998.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f5a-Native-Supplement.md", "docs/audit-engine/regression-campaign/p6f5a-native-supplement.json", "docs/audit-engine/regression-campaign/run_p6f5a_native_supplement.py"}
OI10_R4C3P6F5A_DIAGNOSTIC_TREE = "980d9c6d847a73d1d0887068652c0bd2c0a4c022"
OI10_R4C3P6F5A_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "126516cbd82eeea8050a0179534eabbd2fda87c3",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "faec258fe14933a3d6f7dbb48f64d78cd62d3be7",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a8405e33de863b7cbbb6a18a70af6054e4af7a28",
}
OI10_R4C3P6F5A_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f5a-Wider-Regression-Dossier.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f4f-Decision-49106359443.md", "docs/audit-engine/regression-campaign/p6f5a-regression-plan.json", "docs/audit-engine/regression-campaign/p6f5a-graph2-plan.json"}
OI10_R4C3P6F4F_DIAGNOSTIC_TREE = "f10d671a2e922bda68456ff4fed23745393da587"
OI10_R4C3P6F4F_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "21707df66b4a0b0a68fd16d042767ac4fd96e8d9",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "3251553cb77fb38bb80b272e22b0df01f89a85f3",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "9ec3bd5a8e46881ce1091f8014c05565c356e4bb",
}
OI10_R4C3P6F4F_ADDITIONS = {"docs/audit-engine/regression-campaign/profile_p6f4f_reference_products.py", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f4f-Reference-Analyzer-Product-Census.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f4e-Decision-49103121372.md"}
OI10_R4C3P6F4E_DIAGNOSTIC_TREE = "15178fb56e52e52354d5e15753650b54c68314f7"
OI10_R4C3P6F4E_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f6e748de9219bcfbe790c730b8ee30f1a60fe191",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8f94cfa70b3683c2b332b7aa8749fba8ecfa956c",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "885e526b84b3a6564d4f11b3ff467c06a738af97",
}
OI10_R4C3P6F4E_ADDITIONS = {"docs/audit-engine/regression-campaign/profile_p6f4e_representations.py", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f4e-Representation-Comparison.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f4d-Decision-49094467952.md"}
OI10_R4C3P6F4D_DIAGNOSTIC_TREE = "2e7c1061abb622c34b12d3f9943a369cedb87dfd"
OI10_R4C3P6F4D_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "3f8bd8bf7dd53945b4d2b5c2c8efa4eb3db10382",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "48d82726c2a42ef41a3fac9fd55e4b968e6990c9",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "0effac00459cec4bd38a70068f3c95b6f6c8c589",
}
OI10_R4C3P6F4D_ADDITIONS = {"docs/audit-engine/regression-campaign/profile_p6f4d_workload.py", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f4d-Computational-Qualification.md"}
OI10_R4C3P6F4C_QUALIFIED_TREE = "324a97b60c67530726ce1522bb41d4de071cbd42"
OI10_R4C3P6F4C_ORIGINALS = {
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": "2bb6f60d2bf95de788bbd1da74fb52d0c6fa5002",
    "tests/structural_organization/test_f2k6b2e_production_u.py": "0501fd7f92ecdb6d8e3eb3c1a02decbf9c7e96d6",
    "tests/structural_organization/test_oi10_r4c3p6f3_neutral_integrity.py": "61dd683d2eff3b8ef214e9b1b449263aee9e12bb",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b2f46747dc81ee0c1f2244564c1e507b9484eed9",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "acab16d78fdcf32c3d86f45f99690d6350f605e7",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5cb3eb6a76ae9a4c662466486cf13e8a8c348ab6",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a1ece2524f0556d4c5ed0d0c4da2166b9abcc42a",
}
OI10_R4C3P6F4C_ADDITIONS = {"docs/audit-engine/regression-campaign/p6f4c-adapter-migration.json", "tests/structural_organization/test_oi10_r4c3p6f4c_native_integrity.py", "validation/profiles/G3.0.114.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f4c-General-Native-Adapter-Integration.md"}
OI10_R4C3P6F4B1_QUALIFIED_TREE = "8f43bb163adb89180a473c69cfa108bdc759fd23"
OI10_R4C3P6F4B1_ORIGINALS = {
    "tests/structural_organization/test_f2j1_scc_boundary.py": "6df4b9688e64dfd6012c6e284c3e3090d08c7cf7",
    "tests/structural_organization/test_oi09_r2b1_legacy_binding.py": "ff4e652fbf25157fcc345d2fd09bbd2ec7443356",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "9ae05677deef0b5985a509cca675290aa3db8d75",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "b656c6ae4cc91e5f6a0d8750a02945534dedeff1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b1500732e3f81b0293f42b03a0c934bad6d4d539",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a51d6f3b88d6934f47c5c55eead1f0fa0c5cae0c",
}
OI10_R4C3P6F4B1_ADDITIONS = {"docs/audit-engine/regression-campaign/p6f4b1-consumer-ledger-migration.json", "tests/structural_organization/test_oi10_r4c3p6f4b1_consumer_ledger.py", "validation/profiles/G3.0.113.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f4b1-Historical-Consumer-Ledger-Reconciliation.md"}
OI10_R4C3P6F4B_OBSERVED_TREE = "73c035c203ca70f7729c16113e3c57e9605f9311"
OI10_R4C3P6F4B_ORIGINALS = {
    "audit_engine/semantic_audit/graph/analysis/engine.py": "d3b30d6cf52cb8160eb936c9be0f5b8d6679b44c",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "9bb009cf2746ed12bc04bf2aad865d129be8032c",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "c4f06aa3bc16ef76eb3477b4cea33d0b3b93dba1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "57d6c43f7b6b4281455a6a30b5c1ab03e1a19182",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "8c653f32c020de03fcaee660e3f047cc7957edfc",
}
OI10_R4C3P6F4B_ADDITIONS = {"docs/audit-engine/regression-campaign/p6f4b-engine-migration.json", "tests/structural_organization/test_oi10_r4c3p6f4b_outer_integrity.py", "validation/profiles/G3.0.112.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f4b-Outer-Analysis-Integrity-Integration.md"}
OI10_R4C3P6F4A_SPEC_TREE = "e35fdc90881c9cf2232f0a434613b1e888b573fe"
OI10_R4C3P6F4A_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "4d843cbc5081bc3b5c04fd85cd6b7874a3959aa5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5664e0207aa5b6fda24b95e4b24e2e30f905b8e8",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f0c25391dcf7670471ae87cc7677438bcda37f8f",
}
OI10_R4C3P6F4A_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f3c-R-Resource-Attribution-Decision.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f-Literature-Review-and-Finite-Roadmap.md", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f4a-Consumer-Ownership-and-Boundary-Census.md"}
OI10_R4C3P6F3C_OBSERVED_TREE = "3693b91e44b31f08daaf33240c263c02c51b7c27"
OI10_R4C3P6F3C_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "1adad3f17df20991e5c3128f2a18d8d5a6af288b",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ed3426d69e1afb084f471220b8bbda98d19e5e39",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "c28566adcc04f6a6aadf1f504cfefa388ec11187",
}
OI10_R4C3P6F3C_ADDITIONS = {"docs/audit-engine/regression-campaign/profile_p6f3c_workload.py", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f3c-Execution-Variability-and-Resource-Attribution.md"}
OI10_R4C3P6F3B_OBSERVED_TREE = "aff6c335dc1b3ca00e1839b3e76888aa6b86098f"
OI10_R4C3P6F3B_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "2e829cb404abf4a03f7abad9d3d6ec3c202d3be9",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f2742e02980c3826d31276b61d88bfa5ca34abd4",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "902fc987c67fffd5d5bf13d86814d0d2812855d5",
}
OI10_R4C3P6F3B_ADDITIONS = {"docs/audit-engine/regression-campaign/profile_p6f3b_workload.py", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f3b-Computational-Qualification.md"}
OI10_R4C3P6F3A_QUALIFIED_TREE = "06baf8be11b6b319d71112afc9dfea05b34c61e4"
OI10_R4C3P6F3A_ORIGINALS = {
    "tests/structural_organization/test_f1_packaging_baseline.py": "12578ba999346caaf7fd0ed11ec2b7c981f88448",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "ac2f335a4ce355393bc963b65ebb194a49c0cbdc",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "16a2840b2f4ca87ccb20fce8981ebb71d8304f7f",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "39b5cd212800340d18d5f351ec9961c291f00e00",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1b3ca2d170a9edf18476b6e9415f55c7e74ba22e",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6c4b389a4186dbb683b05fb704dd7952ca74be52",
}
OI10_R4C3P6F3A_ADDITIONS = {"docs/audit-engine/regression-campaign/p6f3a-packaging-migration.json", "tests/structural_organization/test_oi10_r4c3p6f3a_packaging_contract.py", "validation/profiles/G3.0.111.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f3a-Packaging-Contract-Reconciliation.md"}
OI10_R4C3P6F3_OBSERVED_TREE = "ae543c9cea9cbb664b01b62a6b9e992b62a1e6bd"
OI10_R4C3P6F3_ORIGINALS = {
    "audit_engine/semantic_audit/graph/backend/networkx_traversal.py": "6e50002a9e428a3af66403dca03129e9099d5297",
    "tests/structural_organization/test_f2k6b2e_production_u.py": "46b1ad7ff27a010748f76e315635ad92085190e1",
    "tests/structural_organization/test_oi10_r4c3p6e3_snapshot_witness.py": "612d39778f92ab7ee323bab6c4884329e1c23e3a",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "bd320fe6341661f33311c3a38ba0cfb2a5451982",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "e5e53b290103c631d78472c213d6295660e79f58",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "89bcbe78274cec87e2bb25057f401eacfa3b5657",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "e2aa75753deaf61f1659239975c770ab9ed41be9",
}
OI10_R4C3P6F3_ADDITIONS = {"graph_engine/model/snapshot_integrity.py", "docs/audit-engine/regression-campaign/p6f3-source-migration.json", "tests/structural_organization/test_oi10_r4c3p6f3_neutral_integrity.py", "validation/profiles/G3.0.110.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f3-Neutral-Integrity-Extraction.md"}
OI10_R4C3P6F2_SPEC_TREE = "124eca5d2c01a3615fb6d51af6be3c5569d38e82"
OI10_R4C3P6F2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "71a64bdbff856ea9adab34f6c92d4e03f8a88b78",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "42e8fb10082332451122af90b5850ca514cdd645",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "32357773bb6d507b13ddea6256681ad6f0a2f78e",
}
OI10_R4C3P6F2_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f2-Shared-Graph-Integrity-Contract.md"}
OI10_R4C3P6F1B_OBSERVED_TREE = "e9351f867fa657678d561411099ed35a7b3bda0e"
OI10_R4C3P6F1B_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b3960636ec562ebebe8dacb0b63a478ee3679309",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b3da1ef3f8bcc2a52d96ed052d08cd47869dc3ef",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b53bf89cfe35a1da4b207bccd1d3da7525a366f8",
}
OI10_R4C3P6F1B_ADDITIONS = {"docs/audit-engine/regression-campaign/profile_p6f1b_workload.py", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f1b-Verification-and-Ownership-Diagnostics.md"}
OI10_R4C3P6F1_OBSERVED_TREE = "a90d431f60bc9022a0acd9b7c56f081ba80883bb"
OI10_R4C3P6F1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7b1fdf5bd632b919bc1d78497ee66aea157c5067",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1442dbab6a0d639db95c4f9e0f189fabeba21c26",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5def4cb614365d1e9d8770850c036e0371a0057c",
}
OI10_R4C3P6F1_ADDITIONS = {"docs/audit-engine/regression-campaign/profile_p6f1_workload.py", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6f1-Guard-Cost-Attribution.md"}
OI10_R4C3P6E3_MEASURED_TREE = "09e1532412248dc316ae1b52df6fc495979433fa"
OI10_R4C3P6E3_ORIGINALS = {
    "audit_engine/semantic_audit/graph/backend/networkx_traversal.py": "a4491dc8b166813c1f9f73aa136620944aff32e0",
    "tests/structural_organization/test_f2k6b2e_production_u.py": "ceca2e7e580ef06650618afcbe8b1c86bc3094e4",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "d505a6375ddfedfbd99e9eae91c614acabf14e00",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "73430a72236432c432f7816a732e03029cadf378",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "817445a2f6d2a0640ea3b5e76a3ea2f24bdd88a0",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "ea198aa745de299d8d5f18dd3f72e59fd0b1a30b",
}
OI10_R4C3P6E3_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6e3-Snapshot-Witness.md", "tests/structural_organization/test_oi10_r4c3p6e3_snapshot_witness.py", "validation/profiles/G3.0.109.yaml"}
OI10_R4C3P6E_MEASURED_TREE = "ae62b64825b57f3f4073d1a1719f2fd42427eab0"
OI10_R4C3P6E_ORIGINALS = {
    "tests/structural_organization/test_f2k6c2_mutation_conformance.py": "faf255f72cd388d47f6d01ee2a8f01e2d5af5022",
    "tests/structural_organization/test_f2k6c3_consumer_conformance.py": "bce93ba7d4fd98c1279f039eaf7a6670d6057d02",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "3028ca7c226e7837016cd9e9e161f416f0becb55",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "2ff12e0ca4e9318878dc5ecb7fd5e9b565d0ed75",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "af3c65c74050fe43df0d1ec6929ae14d913baade",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "9627e2712ee9118b550a9426f9d228842e61dd41",
}
OI10_R4C3P6E_ADDITIONS = {"docs/audit-engine/regression-campaign/p6e-test-migration.json", "docs/audit-engine/regression-campaign/profile_p6e_workload.py", "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6e-Migration-and-Guard-Diagnostics.md", "tests/structural_organization/test_oi10_r4c3p6e_migration_and_guards.py", "validation/profiles/G3.0.108.yaml"}
OI10_R4C3P6D_OBSERVED_TREE = "1f89d857616c4d57389ac20ddbf21d4e9f7d5f74"
OI10_R4C3P6D_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6c-Construction-Index.md": "4f26c6d9b48ab6857b5f5b1b321d30ef87e048ea",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "79436285ffe18808b1df383339d8724863ab6b4d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "09a6b7f37383b8b80700cf35ae508585228e7d2a",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b4f977130684921981f27f3453d7551249ddc9a2",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "2b1287f94f7a7135b7393c1f24a8106d842e2af0",
    "audit_engine/semantic_audit/graph/analysis/identity.py": "6f6e9c5599ecf0cd1523c3b2eebe645d924fbac8",
    "tests/structural_organization/test_f2e4_edge_projection.py": "04cfb7fe5bda05b5fa1fb52f0ae36e2be4e6b565",
}
OI10_R4C3P6D_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6d-Fingerprint-Ordering.md", "tests/structural_organization/test_oi10_r4c3p6d_fingerprint_ordering.py", "validation/profiles/G3.0.107.yaml"}
OI10_R4C3P6C_MEASURED_TREE = "7dd53df082ef7def40d732cfecd5412b95772abe"
OI10_R4C3P6C_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6b-Graph2-Workload-Isolation.md": "4fd3bcc8d9351c1ddd216977ff1295c8e63397c0",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1406014482003d8516bec7e29820142034f58789",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "19b9ee72c8649cfe720beff57f36b0214debfe73",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f0fc5af00b1a4eab1ddfbe5ee3b6fc64abbdc032",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "310dc44f57edc402cdc23ff93b3babe5e91f1226",
    "audit_engine/semantic_audit/ae32b/evidence_tools.py": "34dc75da7339c48bece5e0ac1165a8d0d3425edf",
}
OI10_R4C3P6C_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6c-Construction-Index.md", "tests/structural_organization/test_oi10_r4c3p6c_construction_index.py", "validation/profiles/G3.0.106.yaml"}
OI10_R4C3P6B_MEASURED_TREE = "d1909cf776ebe0a2a0d22d961041885e2890522b"
OI10_R4C3P6B_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6a-Differential-Reconciliation.md": "b37b46ef4f747f94886c8693564d83b209d92626",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "28be24a2b81ec977c082978649094357bdab8810",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "0236b9d4fffe4d547ffe4f97a2a2c67ee64c2a93",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "36f15c9a99fd76559769a87410a24ba8555ece59",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "bbc6667483128639246d26fd65b6db328b4c6f7e",
    "docs/audit-engine/regression-campaign/run_p6_batch.py": "90dd2fb5f0125c9ed2a09a85a1a98dbf7aa3b2fd",
}
OI10_R4C3P6B_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6b-Graph2-Workload-Isolation.md", "docs/audit-engine/regression-campaign/p6b-graph2-plan.json", "validation/profiles/G3.0.105.yaml"}
OI10_R4C3P6A_MEASURED_TREE = "ac597f3917aac0e4a383cf81683dc7f3ea0ea743"
OI10_R4C3P6A_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6-Paired-Regression-Campaign.md": "3b64eef7ce3ab7da1dadc09efa9820f0d7ddda19",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "115aa4610439d4f35ab9cefaca7e2c3b9670b353",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "96649dc500d9d379f1146aa1861727420fec840e",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "2bea295ec7df3b06d5f7b2d4e74b037bf320cdd4",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "7a22077fa9a4a234f173b3e23798ae15619e4880",
}
OI10_R4C3P6A_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6a-Differential-Reconciliation.md", "validation/profiles/G3.0.104.yaml"}
OI10_R4C3P6_MEASURED_TREE = "bb613a2b22f7c50fc12f0ea92740e30f6242f64d"
OI10_R4C3P6_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-Production-Promotion-and-Regression-Decision.md": "7312c0008aa103e775afc37e8630f3e3b0bfe0cd",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "57992914e7cea36ef5a54e2d10d5bd1f7f58dec2",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8ffaacd0f4babfed1576fb85e51a1df6979a736a",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "dc797bea125d8ebde77f9519f03d20ef7ed56f74",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "80fa2410ed5cbc73f624d213762a591db3fb495f",
}
OI10_R4C3P6_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P6-Paired-Regression-Campaign.md", "docs/audit-engine/regression-campaign/p6-paired-plan.json", "docs/audit-engine/regression-campaign/run_p6_batch.py", "validation/profiles/G3.0.103.yaml"}
OI10_R4C3_MEASURED_TREE = "95236136d0a613f47bfb579f2fc45e86f022955e"
OI10_R4C3_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.2c.2-Full-Journal-Checkpoint-Coverage.md": "af6a9d4994fddfcfee19776f960f436ad01105e7",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "51b158644d59b651e4ad1f822842350f90fcbc21",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "a1074a23cf6497593e20f937a26fc6976d2c5dcc",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "d6c3c12b38fce073df9356eb36963c8642b95142",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "b2464a11152f37f8a15d40c2880d7de999d19c06",
}
OI10_R4C3_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-Production-Promotion-and-Regression-Decision.md", "validation/profiles/G3.0.102.yaml"}
OI10_R4C2C2_MEASURED_TREE = "3fad412ed361ca99bfd45a4e62473cd05fa64aa5"
OI10_R4C2C2_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.2c.1-Independent-Checkpoint-Intent.md": "aee45f5920aeafdafb678106fb4520ab6e36222e",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "bd122b1dbfd61c82b48c5d865a4ea866a83a8333",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "02bd5ed4f74dd517a6f3cdbe159eeb714cc94416",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ba83a897c2639104e9e1319cfa11eebe16533470",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "a8091378422b9b549eb845e9cbcc683a37615042",
    "tests/structural_organization/test_oi10_r4c2c1_checkpoint_intent.py": "b277f42b3047e4f85e1ea59cf49f4bcfdd06095d",
}
OI10_R4C2C2_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.2c.2-Full-Journal-Checkpoint-Coverage.md", "tests/structural_organization/test_oi10_r4c2c2_full_checkpoint.py", "validation/profiles/G3.0.101.yaml"}
OI10_R4C2C1_MEASURED_TREE = "3e4038f43e593e82295ceb28c8edff0795de2bdb"
OI10_R4C2C1_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.2b.2-Terminal-Evidence-and-Recovery.md": "293bcfbbe82317c098cffe0d4d89b7cfeeb12af5",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a2becf52676140639436dbc9d8cb9530c99f7917",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9331c0d461ccc9d531aea9b2e30dd7b2d4782c0a",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b952ffaaf5a40c659e2e899d77e3a6f8acefbedb",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "6bec9eafe8297f3f44421dacf61555590d6f8169",
}
OI10_R4C2C1_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.2c.1-Independent-Checkpoint-Intent.md", "tests/structural_organization/test_oi10_r4c2c1_checkpoint_intent.py", "validation/profiles/G3.0.100.yaml"}
OI10_R4C2B2_MEASURED_TREE = "eff122a0aa7f4b656a727acb19cd38fc6e9d427c"
OI10_R4C2B2_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.2b.1-Envelope-Bound-Journal-Admission.md": "601620afb3d2ebcb5580368d9ec58a2df0d3814e",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b8ff54480fe9cfa70de76c25d977d02d02e9b770",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1d70e46dbf2c942953c81b81d1f0fbf51b73927c",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "cd3f7147070003f3d8c60ab4336d05c41315a313",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "50850615087dcebc8a50f32039d545f13b81442e",
    "tests/structural_organization/test_oi10_r4c2a_sqlite_journal.py": "e6f02b7d83eb46780617bf3ccd56f297c03c1e9d",
}
OI10_R4C2B2_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.2b.2-Terminal-Evidence-and-Recovery.md", "tests/structural_organization/test_oi10_r4c2b2_terminal_evidence.py", "validation/profiles/G3.0.99.yaml"}
OI10_R4C2B1_MEASURED_TREE = "d6b76566eb40e5d21e6326b168c85e02ad25a963"
OI10_R4C2B1_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.2a-Transactional-Journal-Pilot.md": "7e4e08fad035421ae66eae54ca38e4d5f6bc58bd",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "ae077f2cc164a5f6424b3f205d09a4cdd3995ea7",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "46482be58ac139198167e34d17de64ae8317c768",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "16e0f6238e2ce02a984f3a738c781257f725ad55",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "98ace4bd9dd1987cc5ebdb4367e6d2f17467e71d",
}
OI10_R4C2B1_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.2b.1-Envelope-Bound-Journal-Admission.md", "tests/structural_organization/test_oi10_r4c2b1_envelope_journal_admission.py", "validation/profiles/G3.0.98.yaml"}
OI10_R4C2A_MEASURED_TREE = "cbdf0f25c0228e83438b77b811459c98511be4d2"
OI10_R4C2A_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.1-Approval-and-Reservation-Model.md": "864a621b8e2b01e297b12f57b0ff6a827d0531f6",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5143d6f428d2f01c751bc0b5ba7490f4d22c1b6c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "cd0e4e8588a0cda79e2d2a0bc6a7208794a94c96",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "3bf2aa5a644fae113ffb78b6e16b9904b9040991",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "5692f9758dcace6d684423e51d33fa1335fcc1fc",
}
OI10_R4C2A_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.2a-Transactional-Journal-Pilot.md", "tests/structural_organization/test_oi10_r4c2a_sqlite_journal.py", "validation/profiles/G3.0.97.yaml"}
OI10_R4C1_MEASURED_TREE = "d3ce85d51b955ba412234f7578b8c0b8eaadc5f5"
OI10_R4C1_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.21-OI-10-R4b-Route-and-Policy-Characterization.md": "b034e625c65230bcb92f319f6e5e21df1229ab28",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "baae9bf6e034765722c0b395ad1c7fe498aa998e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5a1c88296da739524e5083bc0ff083ab36adad33",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "a094c2a770e7e949e1075d89c7e6c3a4bec63075",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "52a07f6557911f62bc82d04ee11f747449dab64b",
}
OI10_R4C1_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.1-Approval-and-Reservation-Model.md", "tests/structural_organization/test_oi10_r4c1_approval_reservation_model.py", "validation/profiles/G3.0.96.yaml"}
OI10_R4B_MEASURED_TREE = "42fb521358e5a3efef8e0a0ce4522131345f9a85"
OI10_R4B_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8d9f75d8af6beabf3a900c02436ffbe18b98a780",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "a45c3045a29bc33ebce30e45cae39b165110606a",
    "tests/structural_organization/test_f1_packaging_baseline.py": "ab20133f5b4f1f647946c080ed783c892076dfd7",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "681bcb1d92366546938b7dc58290aee63ae1f19b",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f8ce86a15e5ba3c26180b6c60445b9b17e4e305c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "2a8ac159237ff8d82571382f5912df531e0bfb4a"
}
OI10_R4B_ADDITIONS = {"audit_engine/semantic_audit/integration/envelope_route_assessment.py", "tests/structural_organization/test_oi10_r4b_envelope_route_assessment.py", "validation/profiles/G3.0.95.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R4b-Route-and-Policy-Characterization.md"}
OI10_R4B_BASE_TREE = "1b1f5c81170ca562ed9262540c445b42090b468a"
OI10_R4A_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "0f1538ec780c86f4f5660ac6867c07a2af80bf77",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ccfc223e35fe9903d24b294f6425a0e078106768",
}
OI10_R4A_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4a-Migration-and-Activation-Decision.md"}
OI10_R3E5_ACCEPTANCE_TREE = "041c11bc42454e586127cabddce27990664f1a5b"
OI10_R3E5_ACCEPTANCE_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d00d6b51eca53d125d39b76ae469b5ec93e3d8fe",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "00232bb1d33b080f5bbe3fb94d10645d106d4c4f",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3e.5-Detached-Installed-Lifecycle-Qualification.md": "e480a0603ec886e99883139bcb5b9d514115f028",
}
OI10_R3E5_MEASURED_TREE = "9041d5b1bde72a5428106be8864da1cc954368a8"

OI10_R3E5_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "19f32a6c43b3901499f405ebcd3d3fc121532713",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "0890bdfb91284a3daee097c53bcf5c71814f18ef",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "f1f1cd7447244cccee0281dbdf4ab38e064d3ebb",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "75561b5dba4bd16287d27a6683709527931a9c06",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "90c860dfc3b4d1e548e85c5c723ff7081d056eeb",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3e.4-Scoped-Lifecycle-and-Reconciliation.md": "6766141a11740e74743c7619b63add54968cb631"
}
OI10_R3E5_ADDITIONS = {"tests/structural_organization/oi10_r3e5_installed_probe.py", "tests/structural_organization/test_oi10_r3e5_installed_lifecycle.py", "validation/profiles/G3.0.94.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3e.5-Detached-Installed-Lifecycle-Qualification.md"}
OI10_R3E4_MEASURED_TREE = "1183223bbb5429521e41245204f153ee9ce5880f"

OI10_R3E4_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "73f624c158f9b5cc7d0841d53c6aca297b4b7739",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "6c3db8b70f2d64a34af165c165e015936bb0c3d5",
    "tests/structural_organization/test_f1_packaging_baseline.py": "4bdb383cfe928be9180e2101529718adca5a7f37",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "3b492c3f74eb496d920fa34d9c5077b1be437ade",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "4fcc5fdf7e0b9399bcb8106d5a332dd81648c056",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "6367c5e3933905d736d24b085b0c070dcf01724f",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3e.3-Policy-Preserving-Dispatch-Preparation.md": "58e78cfac1e1eae92d7530a6011efb5b2cacc41e"
}
OI10_R3E4_ADDITIONS = {"audit_engine/semantic_audit/evolution/envelope_lifecycle.py", "tests/structural_organization/test_oi10_r3e4_envelope_lifecycle.py", "validation/profiles/G3.0.93.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3e.4-Scoped-Lifecycle-and-Reconciliation.md"}
OI10_R3E3_MEASURED_TREE = "9d249ca768cc6e20da7c274abaf7c01e47844fb8"

OI10_R3E3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8a1d54f41e57c63f5c1bf859498fbe5061dd41de",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "77715b34fc948dae407bc9a1ff0b0f6a3f6e8a3f",
    "tests/structural_organization/test_f1_packaging_baseline.py": "313bb5f8b6e4e9ce2dcf60201f69c1f3ce56f2c6",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "22b75b6f174c69df369ae54187a565af29ddfa30",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "fbc524ce8125abef00bce8e29257a6925fa460f6",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "346b4745962f3a8f7cd293386e26e03349ce62cf"
}
OI10_R3E3_ADDITIONS = {"audit_engine/semantic_audit/evolution/envelope_preparation.py", "tests/structural_organization/test_oi10_r3e3_envelope_preparation.py", "validation/profiles/G3.0.92.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3e.3-Policy-Preserving-Dispatch-Preparation.md"}
OI10_R3E3_BASE_TREE = "9531d5aec2f325a46d42fafcf3713111bd77e53d"
OI10_R3E2_ACCEPTANCE_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1d4f9977ef4d2a6c32686230cb454dd87b06142e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "73526cfd5931a56fc2f116226a7a3421272b3d56",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3e.2-Independent-Envelope-Admission.md": "d6363680ef9cfb608ffe4c58c7c7d557b169cc9a",
}
OI10_R3E2_MEASURED_TREE = "6718228e15eacf8f02454db6616f7ca0bfb5a1a4"

OI10_R3E2_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2k6c3_consumer_conformance.py": "7e525e395361c0c962febc15a38f9750a6e75ff4",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ac88a43f087eb8758c73bc31c071ac66669b75a8",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3e.2-Independent-Envelope-Admission.md": "227790ee1fbf3970a6d5a718d546fdd10fc161aa",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "a3717e844dabbdace3bb67a5c3b211bc0c42fc22",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "41f58baad195fcf715ae608cd69e8ddba5103ebd"
}
OI10_R3E2_FAILED_TREE = "3a1139801895d6bee55309b1ce99e108a2361873"

OI10_R3E2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "158d042bc98ce059fc1385fcee398ccb09aa20ac",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "73e652988f472c97723e22781cd07d37c8c1a332",
    "tests/structural_organization/test_f1_packaging_baseline.py": "b0723d1eeebfa19ba3412701ac9409b97ba0d625",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "fa446e5a871d4e9c380e3321e11ffee3530e7ec2",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "bc354cedfaa8326dcf3adc3d39cfb146f5f8fe03",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "61f99903875b46e0c8e32ca5f2696e19d31d5829"
}
OI10_R3E2_ADDITIONS = {"audit_engine/semantic_audit/evolution/envelope_admission.py", "tests/structural_organization/test_oi10_r3e2_envelope_admission.py", "validation/profiles/G3.0.91.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3e.2-Independent-Envelope-Admission.md"}
OI10_R3E2_BASE_TREE = "9d24c06110099342727abf375b3fa5dce582319d"
OI10_R3E1_ACCEPTANCE_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "aa845495675eda0ba30d6e952eef2cdd6212a15c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "3670d495a805cacdef279bf2e92898616afc67d7",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3e.1-Consumer-and-Authority-Boundary.md": "74ea0a16d4b78c60d12c30013e1859ebd028e611",
}
OI10_R3E1_MEASURED_TREE = "550531c1bbd14cab1217e37c3b291d9c677e557f"

OI10_R3E1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "0b18ab19a14caf9661c95fe1afc0f95f77d16815",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "a82f33a6b313c3b04a0fb3dceafbf02811289c4e",
    "tests/structural_organization/test_oi09_r3_3_activation_gate.py": "1810f64976f4b9eadc24703974236a0afec08af4",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5532919fffbfc0f5c704063e5f73bf433c2d831d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "a3e1e5e2bf54b857de51ca34c2807fbeb5cb87dd",
}
OI10_R3E1_ADDITIONS = {"tests/structural_organization/test_oi10_r3e1_consumer_boundary.py", "validation/profiles/G3.0.90.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3e.1-Consumer-and-Authority-Boundary.md"}
OI10_R3E1_BASE_TREE = "5660286b628efb0e6bc12f596aa251b8a9d47c3d"
OI10_R3D5_ACCEPTANCE_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5c023596f840f409b9073ac2f28b4c2c38f16bc6",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1a10c6ad73e5c57826f1be06f4367b28851130a8",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3d.5-Integration-Qualification.md": "359e17594792ea95d6dd894c085a2e169815ad72",
}
OI10_R3D5_ACCEPTANCE_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-Post-R3d-Executor-Admission-Decision.md"}
OI10_R3D5_MEASURED_TREE = "f5d8d5bc0e30af7f4efe63dba91a66741ed1c01a"

OI10_R3D5_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f6b443ea0f3bdccfa52c42e4f4535ccd5c862cf8",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "de32a582d09a8cc89ef92bbbfc48d6da737ba9a2",
    "tests/structural_organization/test_oi09_r3_3_activation_gate.py": "672f78dc4c57a30c79c27f848a3768eeac1bb656",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "4a288ab827ab4dda03551bbf6780ed714fbe9936",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "7e9a4f564a163608eeee5f410e2882fcc85c2b5d",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "288a80c71e9062d2aaf33a1aef2c0c767bf74a80",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3d.4-Planning-Correspondence.md": "b26fa069c5db78bf1b748126e80ceb570c912c6b"
}
OI10_R3D5_ADDITIONS = {"tests/structural_organization/oi10_r3d5_installed_probe.py", "tests/structural_organization/test_oi10_r3d5_integration_qualification.py", "validation/profiles/G3.0.89.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3d.5-Integration-Qualification.md"}
OI10_R3D5_BASE_TREE = "f988059f67e34cd44ce55fe8ccf920927b599c92"
OI10_R3D4_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8843b0be4baa16c9c8254e444c2aec67bccd3e34",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "99fcf184ad45205def9d994fa482d5faa4f35679",
    "tests/structural_organization/test_oi09_r3_3_activation_gate.py": "9d33701450df1c4b55a2665caa655d609d5e9388",
    "tests/structural_organization/test_f1_packaging_baseline.py": "ef344e4b1657f589233145c34dad8333742b2259",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "4330181acd632383a32b1bc2c1f4df3ebe966cc1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "afd91adb14d4b0a075663bb29b089baeded0288c",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d761ee363120642e46d79b7d37fb72797e10beb7",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3d.3-Durable-Envelope-Archive.md": "74648f6c9fa9b5da0af0c06d01c886921728b8a8"
}
OI10_R3D4_ADDITIONS = {"audit_engine/semantic_audit/evolution/envelope_planning.py", "tests/structural_organization/test_oi10_r3d4_envelope_planning.py", "validation/profiles/G3.0.88.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3d.4-Planning-Correspondence.md"}
OI10_R3D4_BASE_TREE = "c08197bf09d3ba7eaf065230fcbcedd56b71f244"
OI10_R3D3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "1d6dde88001fc79255b25611bb8da48243d65e97",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "fbc65399634d1a7f1357aebc7f8e85e24ae8e9eb",
    "tests/structural_organization/test_oi09_r3_3_activation_gate.py": "dfd7000f114e7f297aa10b06ef034ac29c5532f7",
    "tests/structural_organization/test_f1_packaging_baseline.py": "a569d8df153bb6190fb5c18d1186ab7ac7ecea45",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "01aaba76df9c8c3dc2321e103cbf79fea8e20acd",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5cfb6a040d61238cfebeb15453d2e8e836989a7e",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "24008711e832189ba3e5e67edbef016db0b6c180",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3d.2-Policy-Preserving-Replay.md": "8519feffc9a010dd383a59134f6cea51093b15ab"
}
OI10_R3D3_ADDITIONS = {"audit_engine/semantic_audit/evolution/envelope_link.py", "audit_engine/semantic_audit/evolution/envelope_archive.py", "tests/structural_organization/test_oi10_r3d3_envelope_archive.py", "validation/profiles/G3.0.87.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3d.3-Durable-Envelope-Archive.md"}
OI10_R3D3_BASE_TREE = "658782c3032e70d1f3073a2b7e8e71dd3bd55d4e"
OI10_R3D2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7bfdf3b50f6b30b980b979341912cd2f23b28eb7",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "fd48bc08ed6850c7aadecec3bee30f7d4ab97c75",
    "tests/structural_organization/test_oi09_r3_3_activation_gate.py": "f02ee9e71f73485e1213e19a7a4b93e12750ff86",
    "tests/structural_organization/test_f1_packaging_baseline.py": "27b29a719f7f649a88b4bb44c0f8387b29fcad6a",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "2506a089e289af335d8466377265075fe3ee35e8",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8c4116f79a98da629ed178a03799d31c9acbb7cb",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6aac0c0e9bbe039167e900d9b9bf007551569fbb",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3d.1-Envelope-Evidence-Catalog.md": "531df31f2985329ae7b3016d26081d35ed82ee49"
}
OI10_R3D2_ADDITIONS = {"audit_engine/semantic_audit/evolution/envelope_replay.py", "tests/structural_organization/test_oi10_r3d2_envelope_replay.py", "validation/profiles/G3.0.86.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3d.2-Policy-Preserving-Replay.md"}
OI10_R3D2_BASE_TREE = "54d54110bef2236cf2c58a34a5b8ad961cba6ba2"
OI10_R3D1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "9a831f307a155b555d9547c0935d4b973ddec009",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "fe6baa19fece3638dc69f48beb5704cb4da59330",
    "tests/structural_organization/test_oi09_r3_3_activation_gate.py": "05cb862db20dae33fce77339559707ad63751aed",
    "tests/structural_organization/test_f1_packaging_baseline.py": "110c79a461e333edafbf90ab7a26db2b862681fe",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "b65b130d29cd2646d701d31dd85dade1ae240760",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "2c53bc5c97e52cf8e8d79b466024cf52cb02c1e0",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6b8c71109d3ace34806eb1d801bdbfc30ab91494",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3c.5-System-Qualification.md": "afd6fc9465d115e16fad83538d99c6af524e6f3b"
}
OI10_R3D1_ADDITIONS = {"audit_engine/semantic_audit/evolution/envelope_catalog.py", "tests/structural_organization/test_oi10_r3d1_envelope_catalog.py", "validation/profiles/G3.0.85.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3d.1-Envelope-Evidence-Catalog.md"}
OI10_R3D1_BASE_TREE = "5061e137797d3b8e4434a60d5190315c70604ef3"
OI10_R3C5_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "a34b4c002db127a96e14e3e984805d8f0880e510",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "a8128b97072bcd30bf87e54234379c1ddee1278f",
    "tests/structural_organization/test_oi09_r3_3_activation_gate.py": "065cf6e4abc577b3fd564fa35d4b30b49d1cc078",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "ee013d6bbe730e6813e8cbe3b40ed3c3ac70c392",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "22ca682c893594ebce8681924fdaa4afacf683d3",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "563fb1d97470693636b4367e4163bb2e579ad3ea",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3c.4b-Canonical-Computation.md": "8fae1da160b0c3b19b20a7c3db5888450bd9e7c3"
}
OI10_R3C5_ADDITIONS = {"tests/structural_organization/test_oi10_r3c5_system_qualification.py", "tests/structural_organization/oi10_r3c5_installed_probe.py", "validation/profiles/G3.0.84.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3c.5-System-Qualification.md"}
OI10_R3C5_BASE_TREE = "2f2ad4f26be3bfa46e8940345a5a334edcdc2ab0"
OI10_R3C4B_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "616a40e2786533f6a7a9635185ce9335b2292827",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "efb12f7d6a3ddd81df06d99b20493b386c336b7c",
    "tests/structural_organization/test_oi09_r3_3_activation_gate.py": "7d6be453274bfe46331ad72ade989f66e090538b",
    "tests/structural_organization/test_f1_packaging_baseline.py": "876d154304a7d5df046a9638ad7f1a45bc4f3199",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "3805c7e38952d414ceddbf6a857d4b91b908cd3d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d3dadcd1c38c7ce799931cf9a3d5ac63b4cded6f",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d82a343b36c2d514493a74d2b7d92eb3a8c3de95",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3c.4a-C1-Activation-Pin-Reconciliation.md": "0aa54e00fb79253141447c29fc6d24dfc0a9d240",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3c.4a-Ordered-Execution-Binding.md": "bd1d188a39fd2cc81c7d5cae2fb09480e4704c7e"
}
OI10_R3C4B_ADDITIONS = {"audit_engine/semantic_audit/graph/analysis/canonical_capture.py", "audit_engine/semantic_audit/evolution/canonical_admission.py", "tests/structural_organization/test_oi10_r3c4b_canonical_capture.py", "validation/profiles/G3.0.83.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3c.4b-Canonical-Computation.md"}
OI10_R3C4B_BASE_TREE = "4e1d62fd2ae6c1c1b28d057725d24d2216d664aa"
OI10_R3C4A_C1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "834290748955c386543dcce02b91fcdf2ca59e82",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "031b00b0f42d08ec287ff29cbfc12e54c8c83f3d",
    "tests/structural_organization/test_oi09_r3_3_activation_gate.py": "d12ffa65c9963e971741dfa583179b6690ccae00",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "bd5508a0209a12d06b5593c18edffc0b0187493d",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "bf517ed2f6ea78168e5fa58ec6118c939f2471e5",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3c.4a-Ordered-Execution-Binding.md": "7b85713f2f86de2c931377675355d51b0ed6248f"
}
OI10_R3C4A_C1_ADDITIONS = {"validation/profiles/G3.0.82.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3c.4a-C1-Activation-Pin-Reconciliation.md"}
OI10_R3C4A_C1_FAILED_TREE = "7861087953d72d2ad09225b360fa0ed8f9e0b6ba"
OI10_R3C4A_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8eeaeabdf348162d9e81b9ebbc6748f775ddf666",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "f3cdfe3db97b408d0c0b6f67788427a9bb09b85d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "03b6c46b3e2570c122646750d4ee5b894996df81",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b115a5ded422a72b7a9e4bdb2735c7ef05230741",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3c.3-Remediation-Decision.md": "030fda1d35ea960a056bf3ce95a8521308489340",
    "tests/structural_organization/test_f1_packaging_baseline.py": "dded3bdf7aff2579542f15467e70aa02d085dcde",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "a2c9243010a6e1d04bf13a7b9df59db5bf3f9b65",
    "audit_engine/semantic_audit/graph/analysis/intent_capture.py": "6422f87859b2c807f365fd944294b3a4f9bd2bd7"
}
OI10_R3C4A_ADDITIONS = {"audit_engine/semantic_audit/graph/analysis/ordered_capture.py", "audit_engine/semantic_audit/evolution/ordered_admission.py", "tests/structural_organization/test_oi10_r3c4a_ordered_capture.py", "validation/profiles/G3.0.81.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3c.4a-Ordered-Execution-Binding.md"}
OI10_R3C4A_BASE_TREE = "d70a695b43bc4f127d2ed11accb91f8b4bcd9dec"
OI10_R3C3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "69721de429540b83069a06bc7f41fbbe09ec70e7",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "8960bc39d8cc60efa87a2c3c5fdff82669ecd829",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d91806166a7a49b4061bf056521b670c1066f443",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d0b676e42839b6b34493da122b58116db452d691",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3c.2-Formal-Identity-Contracts.md": "ba21587bac3b700512900ed65b291949e6e23e04"
}
OI10_R3C3_ADDITIONS = {"tests/structural_organization/test_oi10_r3c3_remediation_decision.py", "validation/profiles/G3.0.80.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3c.3-Remediation-Decision.md"}
OI10_R3C3_BASE_TREE = "210f5a6dfdd5a0c70f8f35eb7b41f974a013ffb7"
OI10_R3C2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e51a2b643d52e1241774ec10d2c7b200acf3f8a4",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "3a8a932645d274e8f5f186a8da688a71c0e8da41",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "295c83a7f9916fa287daf6f66223533967df5928",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "c266f7d7d88c2a282b51659e58c305583b9f2362",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3c.1-Identity-Order-Characterization.md": "bc0337ec176fefa6fc32b31b4ecc689465d12245"
}
OI10_R3C2_ADDITIONS = {"tests/structural_organization/test_oi10_r3c2_identity_contract.py", "validation/profiles/G3.0.79.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3c.2-Formal-Identity-Contracts.md"}
OI10_R3C2_BASE_TREE = "80b2bd17f4f222189f1909592224a7f7643a8cf8"
OI10_R3C1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "42e534465ab2e630648828ebb0e91ffbb833b48d",
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "9bb4376806899e1098682834f8d45b2486667161",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "84b4158841c07d08b87f01b5efa5a321a947a26b",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "923e1ef49ec9fb9678e6cd25516e694eed0e0678",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3b-Frontier-Transition-Predicate.md": "4f9d20c68158d4e2f4e7a04796d6d69a1d36982a"
}
OI10_R3C1_ADDITIONS = {"tests/structural_organization/test_oi10_r3c1_identity_order.py", "validation/profiles/G3.0.78.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3c.1-Identity-Order-Characterization.md"}
OI10_R3C1_BASE_TREE = "ed8e4197e5e3b8dd37e9a50eab819071a1d46035"
OI10_R3B_ORIGINALS = {
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "13bd9d1080a813ea077ae16b49a3d7e6b1100759",
    "docs/audit-engine/AE-46-S1.21-OI-10-R3a-Frontier-Certificate.md": "57a2baf6461d7077b6f84b567f906546db3a67ea",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "c2a5858da831e93796b4b06ed130ada394f37efe",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "c624cd76ff567ccc74765728595f47685db8fa36",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "66d1f4321538955e113b32979fea36564d562f6e"
}
OI10_R3B_ADDITIONS = {"tests/structural_organization/test_oi10_r3b_frontier_transition.py", "validation/profiles/G3.0.77.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3b-Frontier-Transition-Predicate.md"}
OI10_R3B_BASE_TREE = "17dc823522eb5ea0d83b372fb92709dc7f78bb26"
OI10_R3A_ORIGINALS = {
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "ed489c7abdd86ed43d13e3df8f9ecf7a44f77168",
    "docs/audit-engine/AE-46-S1.21-OI-10-R2-Conservative-Path-Policy.md": "4b721222ee76aa0463ffddae23fc895bc4ab7bad",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ff34b6ef5e53aa3679f513581ce79c4e58b7c842",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "c6803298ecc892fd427440cbbb85cf57998718e2",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "49dc5b6d736c966f5e753e28042e566aeb42b32f"
}
OI10_R3A_ADDITIONS = {"tests/structural_organization/test_oi10_r3a_frontier_certificate.py", "validation/profiles/G3.0.76.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R3a-Frontier-Certificate.md"}
OI10_R3A_BASE_TREE = "14caa3c573d90c2929e49a0a05da8f990f266a0c"
OI10_R2_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f1_packaging_baseline.py": "001cb21a2d83e7f59d960823df023c785577e5bf",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "135f5ba1b2d9e1bb9e3ab2be444d158961bd8b98",
    "docs/audit-engine/AE-46-S1.21-OI-10-R2-Conservative-Path-Policy.md": "acf726837e3515e5c889b8d00a5fc4edd89db36e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "2e98450b22f329789fc43e178e7d14fec73cdc20",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "ea04701e8e19b2d2c9addec0f5f53f3114ef0541",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "168c589b182958a3ffbcb5bd37e8432ff92fd69e"
}
OI10_R2_FAILED_TREE = "cfdd207a71a54989aa241f7a40e3eef65bc6a615"
OI10_R2_ORIGINALS = {
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "556e8d0922644bdfd41d43f0b755050eabceac22",
    "docs/audit-engine/AE-46-S1.21-OI-10-R1-Path-Frontier-Characterization.md": "cc925938aeda56ecd36f56989ad4cd033dd7b483",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "63f8b4f58c3f04c930a3f843924178c636e98741",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f210d91a51ed20915487c53951748aa386a1ca44",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "09ac59713ef7b2d19718992b867728134f479b5a"
}
OI10_R2_ADDITIONS = {"audit_engine/semantic_audit/evolution/conservative_path.py", "tests/structural_organization/test_oi10_r2_conservative_path.py", "validation/profiles/G3.0.75.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R2-Conservative-Path-Policy.md"}
OI10_R2_BASE_TREE = "bef6b48377c305f5e8e2d6a4198bdca4fb324863"
OI10_R1_ORIGINALS = {
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "abbde8752ad80759cd04b59c05a9380afabdcec0",
    "docs/audit-engine/AE-46-S1.20-OI-09-R4.3b-Bounded-Operational-Regression.md": "f60e932a66f0f4509ec0fbafd802886e7bed7539",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8cd8549185b3dbde3836c35930c08976d2492988",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "7a7e70e535b2dc6ad5feb7d798176f08d49e400c",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f54af83e03b5e731b28868939ecb9e37588c3465"
}
OI10_R1_ADDITIONS = {"tests/structural_organization/test_oi10_r1_path_frontier_characterization.py", "validation/profiles/G3.0.74.yaml", "docs/audit-engine/AE-46-S1.21-OI-10-R1-Path-Frontier-Characterization.md"}
OI10_R1_BASE_TREE = "3800d130c16d9f56b9c12b18c9cd157e3ef46a65"
OI09_R4_3B_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_oi09_r4_3b_regression_scope.py": "b18ccf8c3eafe2e5cc1fa6e5116c0d6e021d0e70",
    "docs/audit-engine/AE-46-S1.20-OI-09-R4.3b-Bounded-Operational-Regression.md": "458fcae1c8fba75f68c1fa2a8ef37096d5bf937f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1fd2ccd99ad2ce23d6ec6a2ff96e5323a060cfef",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "ca0dda591e6ee074f8ec7269c215e83de55c3d4d",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "0c373687a73c369337ec89bcc383118145d22512"
}
OI09_R4_3B_FAILED_TREE = "fd7486e4b8cd8bf4ed746fe28949b4a042d78e75"
OI09_R4_3B_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-OI-09-R4.3a-Full-Recomputation-Comparison.md": "54631daad160cadf4573ca80b73d959ef20bf2ea",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "dfe5707e883bf76a062f01e0c62a626f66b1f3a6",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "e67fe155d6da9007db76755407df2b8f7f934d4a",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "501f5de2b6aa9dab5f783cf9f7b2a6469a762962"
}
OI09_R4_3B_ADDITIONS = {"tests/structural_organization/test_oi09_r4_3b_regression_scope.py", "validation/profiles/G3.0.73.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R4.3b-Bounded-Operational-Regression.md"}
OI09_R4_3B_BASE_TREE = "37e4907178760cca19641386136ba35462496c89"
OI09_R4_3A_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_oi09_r2b2_executor_boundary.py": "6437e154ec17324f0ad495f6fd942e7a10f9feba",
    "tests/structural_organization/test_oi09_r4_3a_full_recomputation.py": "97c71c42af43472c0b4078b9b866b3ef4d176da2",
    "docs/audit-engine/AE-46-S1.20-OI-09-R4.3a-Full-Recomputation-Comparison.md": "1a1ae987ecade424d8ec1ed133f98f01c47f770d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ffd1a7fcbf04b37166c58821a6fabcd9d1413022",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "26cc16ad1aa946b8ef0dd9bec9e72ca97b7ca005",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "30eab509258768bfba012cd802e55ab152afca88"
}
OI09_R4_3A_FAILED_TREE = "4cb22fb9f617b71d63d999abdaf6ddfa27034583"
OI09_R4_3A_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-OI-09-R4.2b-Installed-Optional-Native-Qualification.md": "d1b88afc3e44ff034efcd08fa25b7c1e3210b350",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "c485f14f78019e638fb8d92e22b268643e11e931",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5046ccfb7c8c4d132bebb403759f726e1dfcee80",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "59f2f8c3357820f559f8212695bf44a625d1682a"
}
OI09_R4_3A_ADDITIONS = {"tests/structural_organization/test_oi09_r4_3a_full_recomputation.py", "validation/profiles/G3.0.72.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R4.3a-Full-Recomputation-Comparison.md"}
OI09_R4_3A_BASE_TREE = "07fd505eb448590ef8cb00b7e6d70d2b1bdb2178"
OI09_R4_2B_ORIGINALS = {
    "audit_engine/semantic_audit/graph/analysis/intent_capture.py": "a8fc318220eee984b5959f3a746d49a9761740a1",
    "audit_engine/semantic_audit/evolution/intent_replay.py": "897ad5b9884755e9f49d4e6681709df0187fc855",
    "tests/structural_organization/test_oi09_r3_1_intent_capture.py": "ecb79efe224d4e457720bc541c86a28e0f583d10",
    "tests/structural_organization/test_oi09_r3_2a_capture_replay.py": "3ebe33c29a2144de2874aa47cb2b068fdfec6ad7",
    "tests/structural_organization/test_oi09_r4_2a_lifecycle.py": "76bc2ef6cbc76fa633d0e670965c849245cd9511",
    "tests/structural_organization/test_oi09_r3_3_activation_gate.py": "f4823cb5ab71c09d820c802c793650bed7ea007c",
    "tools/qualify_oi09_r4_1_installed.py": "3936f19d2fe85724b4b8cb3bcedb5d0d82d68732",
    "docs/audit-engine/AE-46-S1.20-OI-09-R4.2a-Native-Resource-Lifecycle.md": "4a4b7501dbf88c2b5528478918647b78cdc10110",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "08f82a74f3dbc05c816b47e3523de7d8af4be02a",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3e3e1c60103f20999f60be36404e2a982dac5342",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "aa5390f302ddfe93d9ec5a62e7916767cead5b37"
}
OI09_R4_2B_ADDITIONS = {"tests/structural_organization/test_oi09_r4_2b_native_capture.py", "validation/profiles/G3.0.71.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R4.2b-Installed-Optional-Native-Qualification.md", ".github/workflows/oi09_r4_2b_installed_native.yml", "tools/qualify_oi09_r4_2b_installed.sh"}
OI09_R4_2B_BASE_TREE = "3e9e44f8c63f3acada89c8cdf640ff48b537c514"
OI09_R4_2A_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2j1_scc_boundary.py": "ec09e1f512ad66e53af49035720e36c4eed42333",
    "tests/structural_organization/test_oi09_r2b1_legacy_binding.py": "f54566467ec85e7fd3c3c85ce7fc0e1fb52f2a1b",
    "docs/audit-engine/AE-46-S1.20-OI-09-R4.2a-Native-Resource-Lifecycle.md": "10d84d2baac19d7a9562e2e0466922869dda7226",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "bc555ae9138dab9f4c4993948afe32cdc4dacfcc",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "891476d80d5ba233c251d60e8652312533ce187b",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "9d9581581b310cc3aaa23df4d4bc9c6770eeee7c"
}
OI09_R4_2A_FAILED_TREE = "d31b289a244c935e4a58dfad0d04b63fe05896c4"
OI09_R4_2A_ORIGINALS = {
    "audit_engine/semantic_audit/graph/backend/backend_pipeline.py": "f1e6b630bbe5639aef0ab66ca8d4722f34163586",
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": "1e52884f4f36625a09189f766dd0a1c969cdb842",
    "audit_engine/semantic_audit/graph/analysis/engine.py": "ffd87a826eb67fe40f6a9a25d2b501410bc38511",
    "audit_engine/semantic_audit/graph/analysis/intent_capture.py": "471970c8beb59b2151ab3177d09fd7b7a208cb9d",
    "tests/structural_organization/test_f2k6b2e_production_u.py": "6983d394f6bc738930fbdbb5b822f66cca2e9c14",
    "tests/structural_organization/test_oi09_r3_3_activation_gate.py": "9c706b16cf0d1869fa069899f33984a219a27ff8",
    "docs/audit-engine/AE-46-S1.20-OI-09-R4.1-Installed-Production-Qualification.md": "8796bbe62afb5c87f2f0e38b1fecc2c16b5c2107",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "de88a17c6e51565c69b32b1765a498ee74722611",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "eb78e8abbe456bf48db26e589a63ded5b59af361",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "78de7a75159bfc4b2a2b82e4f6260cecf6805a31"
}
OI09_R4_2A_ADDITIONS = {"tests/structural_organization/test_oi09_r4_2a_lifecycle.py", "validation/profiles/G3.0.70.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R4.2a-Native-Resource-Lifecycle.md"}
OI09_R4_2A_BASE_TREE = "283053559109f976cda471c1fe91697827711c64"
OI09_R4_1_REVIEW_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "853222ede1add7abf8f35972aa3fede1eb72f1f1",
    "tests/structural_organization/test_f2k6c3_consumer_conformance.py": "7f14b73f7f031a72b4cabbd18fc0614fc99d4b2c",
    "docs/audit-engine/AE-46-S1.20-OI-09-R4.1-Installed-Production-Qualification.md": "90872026729d649fb929a9b2a69f3d1e7c3e40bb",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "ffc80b815b7317eff0912d63b8cb895cc3a4942c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f451c164c993115c9fd9b929e7947014daef52c6"
}
OI09_R4_1_PRE_REVIEW_TREE = "048ac3dcc4949aad44d5a1ac1149390584978da1"
OI09_R4_1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f4735493261c5dd8ddb023d866bba142c8068739",
    "docs/audit-engine/AE-46-S1.20-OI-09-R3.3-Controlled-Activation-Adjudication.md": "a29fd1334d3b2edd60834e7c40744de97f0ee23b",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "05aac2d0505dc9e0f93589bc1de501afa464d175",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b999984ae78ea58b6f48020d4ed6ada006a0398d"
}
OI09_R4_1_ADDITIONS = {"tools/qualify_oi09_r4_1_installed.py", ".github/workflows/oi09_r4_1_installed_production.yml", "tests/structural_organization/test_oi09_r4_1_campaign_contract.py", "validation/profiles/G3.0.69.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R4.1-Installed-Production-Qualification.md"}
OI09_R4_1_MEASURED_TREE = "f0557e80a66df82de16e19987fbea5a60dd06c74"
OI09_R3_3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "aa3ca8f3698e3279722df9c0ccbbc2bfcf2de753",
    "docs/audit-engine/AE-46-S1.20-OI-09-R3.2c2-Execution-Evidence-Archive.md": "ac4486ddfa33f1f6181f8f6a9e208d59964c77c7",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3a0840c8f69ec591435387fa1349e7cdd291d6a7",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "6d71e58762d1c74c88eb7dda6cc86315161d392c"
}
OI09_R3_3_ADDITIONS = {"tests/structural_organization/test_oi09_r3_3_activation_gate.py", "validation/profiles/G3.0.68.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R3.3-Controlled-Activation-Adjudication.md"}
OI09_R3_3_MEASURED_TREE = "c3b48447e5a74542570e5360ed5c62746caf459a"
OI09_R3_2C2_REVIEW_ORIGINALS = {
    "audit_engine/semantic_audit/evolution/intent_archive.py": "bba1124031c0c17766f271a07fcd4131a72fd6ff",
    "tests/structural_organization/test_oi09_r3_2c2_execution_archive.py": "2ec7202d393d0665c25fc33ba11cf5fd97ef3b08",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "cfdf7ac262a97e675a1cbfd8b15e62a4ed49fd74",
    "docs/audit-engine/AE-46-S1.20-OI-09-R3.2c2-Execution-Evidence-Archive.md": "b137381228ba46b6c117979710faaf6f489810c0",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1517d9ea68734fcb47abd4487435e602c67109a5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "c4531c3e9f82d3b76f28771bc613f5e8e70b83ba"
}
OI09_R3_2C2_PRE_REVIEW_TREE = "35bef34c6234a541d1d42965f03cf3f94a8bf3a6"
OI09_R3_2C2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "5778bb9a60a4f7530df161de6b75da29fdb6a389",
    "tests/structural_organization/test_f1_packaging_baseline.py": "7bb589eb043952e5ac62165e09bc71146c2ec0ff",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "2574ebb8f5e09403aa7df9090e761da8a6cf54f7",
    "docs/audit-engine/AE-46-S1.20-OI-09-R3.2c1-Explicit-Executor-Integration.md": "49d0ef5060870264cde748bb309cd35b36757e60",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "84fb7ee073fe637fc1658ad8e2e04b6a6f8aae0e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "4ba3635827ca04b2d87fbc706efef6ab8d8f0166"
}
OI09_R3_2C2_ADDITIONS = {"audit_engine/semantic_audit/evolution/intent_archive.py", "tests/structural_organization/test_oi09_r3_2c2_execution_archive.py", "validation/profiles/G3.0.67.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R3.2c2-Execution-Evidence-Archive.md"}
OI09_R3_2C2_MEASURED_TREE = "f59b8b7c80e9065790879e81933e4cc2d2d143e2"
OI09_R3_2C1_REVIEW_ORIGINALS = {
    "audit_engine/semantic_audit/evolution/intent_execution.py": "a53055fc6975aec6a412333b9da74cbe83af316c",
    "tests/structural_organization/test_oi09_r3_2c1_executor_integration.py": "fa64e77113eb5e20bd52f7a5fd7f3ed89e78d5d1",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "874ff01604947920e04db595bd9bca6e787fb05e",
    "docs/audit-engine/AE-46-S1.20-OI-09-R3.2c1-Explicit-Executor-Integration.md": "9405f15b68532203b1e2ae3e5e9b42997efc7818",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6b0f8c2dfff55a31a164bb4c58ca016085edf3c1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1de5b7d3d0fbd7fd3935ce0a10c2fd3e5817e1b8"
}
OI09_R3_2C1_PRE_REVIEW_TREE = "3f8b2589e0e5f89efde921ba8750853084407a77"
OI09_R3_2C1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "6c6df6ecff23d0dfc913c0b0fb7f6ead39d5fed4",
    "tests/structural_organization/test_f1_packaging_baseline.py": "bb18a14717b6fb28a4ce849711b47a5bf2121f44",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "ad737d0ccd879657fb6f845eb3a1b20cba96b547",
    "docs/audit-engine/AE-46-S1.20-OI-09-R3.2b-Legacy-Intent-Recovery.md": "c937528e2915421a65a5c7d689576d8ea28eb61f",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "416a2c732ab48b625b28c77720f647c51f8d88b0",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d6a121ffc81fdfaffb8be8f47da3f02a84ba4192"
}
OI09_R3_2C1_ADDITIONS = {"audit_engine/semantic_audit/evolution/intent_execution.py", "tests/structural_organization/test_oi09_r3_2c1_executor_integration.py", "validation/profiles/G3.0.66.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R3.2c1-Explicit-Executor-Integration.md"}
OI09_R3_2C1_MEASURED_TREE = "7a9a68f134f86e705b7b77110535477d8ad105ba"
OI09_R3_2B_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "4b927d59cf5bd09822fca664442539f8c791c83c",
    "tests/structural_organization/test_f1_packaging_baseline.py": "ef3a3ae53872c3fbf52b12e13c3ba5c2022d7985",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "c79bbf2fbf7860431d016b43ead648d8c26c512b",
    "tests/structural_organization/test_f2k6c3_consumer_conformance.py": "167b037dbc1ba0b346f65d91369ab1a1addf2a6e",
    "docs/audit-engine/AE-46-S1.20-OI-09-R3.2a-Capture-Admission-and-Replay.md": "dfbf996660dc84b82f092aab40bb0cf3006b328f",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5ac3d776921efeae9ceb5fd962eedde39eb29cde",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "cfb956f17a993e2b34234ce4c953b2d2d2b7fa61",
    "audit_engine/semantic_audit/evolution/intent_replay.py": "e97f62f8c2590f27bca12807a7dcdd3c784037f0"
}
OI09_R3_2B_ADDITIONS = {"audit_engine/semantic_audit/evolution/legacy_intent.py", "tests/structural_organization/test_oi09_r3_2b_legacy_recovery.py", "validation/profiles/G3.0.65.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R3.2b-Legacy-Intent-Recovery.md"}
OI09_R3_2B_MEASURED_TREE = "a72791caffa7afd98d6bd521a13d368925aff820"
OI09_R3_2A_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "21b9de396acd8de8160b6c361b8cb11a7cf17f5d",
    "tests/structural_organization/test_f1_packaging_baseline.py": "c2ef852ba4ab380e6f274cfc790cdc8b9a64ca1a",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "56ffe197cf08bb864405b3a9a77454e8c6b35890",
    "docs/audit-engine/AE-46-S1.20-OI-09-R3.1-Versioned-Intent-Capture.md": "41eca980134c19612d4d9bf23326dc6fdf1b270a",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d8192b44ff1414790915d1c5260bf0c50339cc5d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ac845ac1974c6d595a634b8e148d663f4bd8e4cf"
}
OI09_R3_2A_ADDITIONS = {"audit_engine/semantic_audit/evolution/intent_replay.py", "tests/structural_organization/test_oi09_r3_2a_capture_replay.py", "validation/profiles/G3.0.64.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R3.2a-Capture-Admission-and-Replay.md"}
OI09_R3_2A_MEASURED_TREE = "64cd81f1cdeba857a728af9da94e2151127e0b0c"
OI09_R3_1_CORRECTION_ORIGINALS = {
    "audit_engine/semantic_audit/graph/analysis/intent_capture.py": "0e5d93d6110a8e54028da4f7bbfcbb0a9e435677",
    "tests/structural_organization/test_oi09_r3_1_intent_capture.py": "6fc89da164b6d91c4aebb414fff8a8a14406b85b",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "9f70c3cf8e63707e2e8483c336c82b3a35425b99",
    "docs/audit-engine/AE-46-S1.20-OI-09-R3.1-Versioned-Intent-Capture.md": "b87f4a9fec0b2b5fc559f3b1a3cf8425a0fb9c46",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "e895f11d795961f1c4025112e2ab92a2b694a02e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ea96053b3d1365a60c94bf231d3372484cd77140"
}
OI09_R3_1_FAILED_TREE = "1440a6461dfe3572fb4419380fbb38dca409f41b"
OI09_R3_1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "5ea479c3e435e96d6f9a8b59dfbe352b3a2c0214",
    "tests/structural_organization/test_f1_packaging_baseline.py": "d7cc686c90db51f70ce46a6ac76aa6423e137c96",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "e3f229fd2b3fc6cd51f2e1934458e49a382882f1",
    "tests/structural_organization/test_f2k6c3_consumer_conformance.py": "a37689e97cb07430417f401028d3e6f62f6c65e2",
    "docs/audit-engine/AE-46-S1.20-OI-09-R3.0-Production-Migration-Adjudication.md": "a89b1cc83852a23adfa908de45113e0906a71ad6",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "23e8de3fe92c1f940113f9515d55c53aadcfdf93",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b411bc9cb4e9f3582a7bf4eeb840f10a303578a0"
}
OI09_R3_1_ADDITIONS = {"audit_engine/semantic_audit/graph/analysis/intent_capture.py", "tests/structural_organization/test_oi09_r3_1_intent_capture.py", "validation/profiles/G3.0.63.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R3.1-Versioned-Intent-Capture.md"}
OI09_R3_1_MEASURED_TREE = "bd0bc52b93c68ffa72b1269d9ec5af567fee76df"
OI09_R3_0_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "4304d17fcd81a56f5c3fb2eb4ed59418c2337adf",
    "docs/audit-engine/AE-46-S1.20-OI-09-R2b3-Native-Installed-Intent-Qualification.md": "70afa0960177b0bd63fa4544edaffe9785113a22",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "7ad1783caba9ca1548d1db80e9e98f630bd77ea8",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "2a85ead9944191aa758aae5aa3ae2b8141f9bcf8"
}
OI09_R3_0_ADDITIONS = {"docs/audit-engine/AE-46-S1.20-OI-09-R3.0-Production-Migration-Adjudication.md"}
OI09_R3_0_MEASURED_TREE = "44515b1a99ab31cd8ebabebf47c5edfc5bd03f96"
OI09_R2B3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7202b6d99ce4d4753578bc929ddf2d7d3151add6",
    "docs/audit-engine/AE-46-S1.20-OI-09-R2b2-Executor-Refusal-Qualification.md": "0f98c7fd493bbcb84bd3f4f5451082e5fd612008",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "38f79355ba15bedb6ac96d4aa96f728decc515de",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f80ab60ea8c5fa6dd12d67ad0e157d094b3a761c"
}
OI09_R2B3_ADDITIONS = {"tests/structural_organization/test_oi09_r2b3_native_intent.py", ".github/workflows/oi09_r2b3_native_intent.yml", "docs/audit-engine/AE-46-S1.20-OI-09-R2b3-Native-Installed-Intent-Qualification.md"}
OI09_R2B3_MEASURED_TREE = "56e0b550f29e62285da9d4c95c3ef1025121b26c"
OI09_R2B2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "aacfe8f168d89e53f65af7b5835f086fc65302d3",
    "docs/audit-engine/AE-46-S1.20-OI-09-R2b1-Legacy-Provenance-Qualification.md": "d9a167cbdf023e3652def94a01913ee85cf00ea1",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "bf1b03a45b9ad09e74ed20fc5ee18c07a1ff4431",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d042442e83f0b7e8ac9cf83eb49ca9474d45fccf"
}
OI09_R2B2_ADDITIONS = {"tests/structural_organization/test_oi09_r2b2_executor_boundary.py", "validation/profiles/G3.0.62.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R2b2-Executor-Refusal-Qualification.md"}
OI09_R2B2_MEASURED_TREE = "8ee58fc74223184d1735b0f4430bf7cc0f71879e"
OI09_R2B1_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "74eea68c51e28af9413ad8688744f8a7a3275d95",
    "tests/structural_organization/test_oi09_r2b1_legacy_binding.py": "f4569f2cee4acf7606711ce3fa920f2f57a81dd1",
    "docs/audit-engine/AE-46-S1.20-OI-09-R2b1-Legacy-Provenance-Qualification.md": "62e50de6816baaf1c29dce7208e67aa8b3b24be9",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5715ab80eeee8551528aaee03a40fbad4da44312",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "6befb0c0daf0f1c55b5055ecf07131720e327525"
}
OI09_R2B1_FAILED_TREE = "bd1ab6013ed40786e1baf49e4a7892134f7c53aa"
OI09_R2B1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "d8044b68819e7d4920ea14e0f3f6ed115892abe1",
    "docs/audit-engine/AE-46-S1.20-OI-09-R2a-Detached-Intent-Qualification.md": "561e85f0820ece48f3934c004e283a4fd8fb1751",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3a98ebcaf84d100ab826d3dfd38f048e08320562",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "2b4a7eeeb09155579a27f068399b7d0353cd1217"
}
OI09_R2B1_ADDITIONS = {"tests/structural_organization/test_oi09_r2b1_legacy_binding.py", "validation/profiles/G3.0.61.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R2b1-Legacy-Provenance-Qualification.md"}
OI09_R2B1_MEASURED_TREE = "ecbd3cb8b3b6d1bd95a69ad88abd290676b082f4"
OI09_R2A_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b910a620fc86228cf29f63e5c0eb87eb97d0b483",
    "docs/audit-engine/AE-46-S1.20-OI-09-R1-Replay-Intent-Remediation-Contract.md": "405d4644ee4d635f5e64078557072785c2691639",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1d01c682fa23fbaeadd1f471ccafb2955d23abc1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9e230eb937ea27f0368535505b7863b69f6625ae"
}
OI09_R2A_ADDITIONS = {"tests/structural_organization/test_oi09_r2a_intent_roundtrip.py", "validation/profiles/G3.0.60.yaml", "docs/audit-engine/AE-46-S1.20-OI-09-R2a-Detached-Intent-Qualification.md"}
OI09_R2A_MEASURED_TREE = "e4c0590b6359584a2101e3942d72f32d94cbfa38"
OI09_R1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "eff4df81bebb7fae90f14aa5888c7fbc2a78cf67",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "a41aa560f1bd8bff957189383828d5f8e2f60dd8",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "45aa1130395f1d76110b7c82763fe6e86f2bfc36",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "4b8ab6275dcd3c2a8b14f173afdaa73f47986016"
}
OI09_R1_ADDITIONS = {"docs/audit-engine/AE-46-S1.20-OI-09-R1-Replay-Intent-Remediation-Contract.md"}
OI09_R1_MEASURED_TREE = "00bba9a6ee3792da32c474544894f2f17ebf65e9"
F2K6D3B_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "d6f8ce0f2885f8e1b38b83862486e495e65940d6",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "90885bb4e8692149cebe1ae1272e51dc1e86b731",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3ccfb0cd7ce9599e25d573a758975cc21b7f86c8",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "a2680cbbcc038fc1fb042ca37a170586c171004d"
}
F2K6D3B_ADDITIONS = {"tools/verify_f2k6d3b_current_provenance.py", ".github/workflows/f2k6d3b_current_provenance.yml"}
F2K6D3B_MEASURED_TREE = "a35551e9f6949899ef33f4db83d7044c734d5240"
F2K6D3_SECOND_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2k6d3_consumer_operational.py": "7767dd1ed577ef931aba62e37237179571a2adec",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e40f67d2378fca5b8542079a2bc37dce3a48f0f7",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "563dd8d5bc1d009f4ffa449767a23316c91f2af9",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a10bfca2253e7701c3791dc6bb84ea5be3942e54",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "722eef5d514b6109bae53f76adeb91adf49f7edc",
    ".github/workflows/f2k6d3_consumer_operational.yml": "aab3b78013816bfc64b2bee4d042c572a4c9d6af",
}
F2K6D3_SECOND_CORRECTION_PARENT_TREE = "c77ad08bfaeccbee42aabd506106d875820d9f14"
F2K6D3_FIRST_CORRECTED_TESTED_TREE = "c8b9a7169cc8d63e21f1aef3df0bd64a382addf1"
F2K6D3_SECOND_CORRECTION_OI_ORIGINAL = {"docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "0d41834f7f87f347ce6ccbad240405c297dd934d"}
F2K6D3_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2k6d3_consumer_operational.py": "0ef23036ff6c519eff51252a10511e420ec98d84",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "d11f2f9a5bb10d39d1eba061372a20a1785288d7",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "a53b28c92d254757c1174f2077983482f305602e",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "37ac79c8bded0df087070409965e6ec6713c879e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9107318e83fba9f8b6ed41672d0b13b1e0a4e3f1",
    ".github/workflows/f2k6d3_consumer_operational.yml": "22f430f0d4191b0307d00ae124e829621c8834dc",
}
F2K6D3_FAILED_TREE = "679e5dcc1d19798240ae311dfd81ea9b37855a45"
F2K6D3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "a944323a081c468f65ec2c6d23dc5ef7cd16e8c2",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "1726e7873eac23cb785d1ef26b455dd945305d3f",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f7492b0ef01e893bfcffa2b4787ef82ab6f738b2",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "224f06f24278c5a66ee9d02a0e2b30cf4765a909",
}
F2K6D3_ADDITIONS = {"tests/structural_organization/test_f2k6d3_consumer_operational.py", ".github/workflows/f2k6d3_consumer_operational.yml", "tools/verify_f2k6d3_native_provenance.py"}
F2K6D3_PARENT_TREE = "f394c7d22579dec1529d0d574a1a7239f458e3f7"
F2K6D2_CENTRAL_TESTED_TREE = "e29bb3ad3e83a47749e35230a1e93202a8e92ca7"
F2K6D2_NATIVE_TESTED_TREE = "25c8dad939c50fe54a5150e7aa0348ec83e37b72"
F2K6D3_CENTRAL_OI_ORIGINAL = {"docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d6f53db9fdf267ad1ffb8949eef8a38ad013830e"}
F2K6D3_NATIVE_OI_ORIGINAL = {"docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f0f50e90cfc0c2ecbc91216436c24bd7bc13c0d8"}
F2K6D2_REFINEMENT_ORIGINALS = {
    "tests/structural_organization/test_f2k6d2_native_integrity.py": "450bfd0e9992a099f66a6c5c46c1ac75264e6e2e",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "a69229cfe31234000c9b9e18750400b5275d49c8",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "e8c85e79ec7570901d201a33960507ec2e190025",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1706e260f59aac893873d4d6856c4f362d26d20b",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "82e75e6868ab05fbf5840e6ff6c1c5e875ac3906",
}
F2K6D2_REFINEMENT_PARENT_TREE = "c9ba7368126cbbc5a2fecccbf7a569259cd192d4"
F2K6D2_DRAFT_TREE = "f5b0299dfea588cb571c2cf3950e1dd0009d7975"
F2K6D2_REFINEMENT_CONCURRENT_OI_ORIGINAL = {"docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "26d04d63d33b522251864dc0ef13b00f1ce6437a"}
F2K6D2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8257807bdfe4dfffeaf03578def9c56ca75a9a3d",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "e2b4ad5feacb88c2d0631999c1436062e40603ec",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "c7eea9bebc147bfbf000886c906f0347adf00c3e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "4b193c530109c260aa0e58b361142ca79bd1537f",
}
F2K6D2_ADDITIONS = {"tests/structural_organization/test_f2k6d2_native_integrity.py", ".github/workflows/f2k6d2_native_integrity.yml"}
F2K6D2_PARENT_TREE = "93787276f83890ad44130ec9b3c1bcd4fe36c797"
F2K6D1_TESTED_TREE = "065f22c5f817a43f7c5195e1d0245c1fd7ad60e6"
F2K6D2_CONCURRENT_OI_ORIGINAL = {"docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "64c4f001f7f35e93c7a554ca19e7942a36c08998"}
F2K6D1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "241a3e156f122ead3b4c1f57adf23d0cc85ddc19",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "f69a6896d1e7f2514258f0170bf8992b350cc71c",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "689ec07b8a74e0a6243c9c9c07c958ff1c031f6f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1abe18ee00ac85cba3b586e7b7bfcbc79907f1b0",
}
F2K6D1_ADDITIONS = {"tests/structural_organization/test_f2k6d1_optional_native.py", ".github/workflows/f2k6d1_optional_native_conformance.yml"}
F2K6D1_PARENT_TREE = "34766e9f55863eac45ec379745101e94d01f86f8"
F2K6C4_TESTED_TREE = "8604b69ae3a0c35c734950325e9374eb5cfc24e3"
F2K6D1_CONCURRENT_OI_ORIGINAL = {"docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "0b4b8da61f97980ba9193a5562a9460a4f538d6d"}
F2K6C4_REFINEMENT_ORIGINALS = {
    "tests/structural_organization/test_f2k6c3_consumer_conformance.py": "247e405a5201fe24a1137e82dfb69eb60e9b93de",
    "tests/structural_organization/test_f2k6c4_historical_disposition.py": "8e43f00dd912ff373a0988789e526388013a00a4",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "886a18803a4f81e7007402a4cd972a801b1db85b",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "070fe79d9fccc41398354553d1f42af4aae74a51",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "8b1e923920b8da7a9f4cea3c300a94879384ae1e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "60c7c24dfba708a0c9e4e59a9d14270aefe022ba",
}
F2K6C4_DRAFT_TREE = "3d1195b6786f300b71bb0ef6bbb345619f1e46cf"
F2K6C4_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f9c38b04f654cc6e5f3f964a5fac938274815195",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "0e4d94f8ce987a1c3a064126a4cf70d2a0122cce",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b24283a501f83233d0a1eb16d12a7345e53a6098",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "73adf972026802eec00995eced29bfe9b1ae976e",
}
F2K6C4_ADDITIONS = {"tests/structural_organization/test_f2k6c4_historical_disposition.py", "validation/profiles/G3.0.59.yaml"}
F2K6C3_TESTED_TREE = "3712ecdc2e7ec28970bbde4e7ebc8921e8ca2253"
F2K6C3_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "2a088cc8db03984425608016cef0c4eeeed6a637",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "94dbd4d540600fe855ff9ec199046204583bcab4",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5b815aefba27714d523d8f0fe75fbc29c5761739",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "74f53068174bbebbd50c0049b29895c979496726",
}
F2K6C3_ADDITIONS = {"tests/structural_organization/test_f2k6c3_consumer_conformance.py", "validation/profiles/G3.0.58.yaml"}
F2K6C2_TESTED_TREE = "66c9a7c37074d7a7f7bccf22d3630b8f3d58df9c"
F2K6C2_REFINEMENT_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8c85759955d5d34c91232b358d8d81d1f032fdcf",
    "tests/structural_organization/test_f2k6c2_mutation_conformance.py": "b8b65c05c2899b842eea170921792f619bb15480",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "c4d44dfec74c8a4a5276dd43e004f0f7491be026",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "8001562e73553afb5b28fe0a64fb6fc174c94380",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "be25e4a765bebb48ff767a11b5f1edafcba1a91f",
}
F2K6C2_DRAFT_TREE = "d6a118debbdf43f6782606557cb758543d9335d1"
F2K6C2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "184628c59f2ee10fb04794146a7e0dbe5f253f05",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "32e83ad8ccc14b05b2eaa5d445cd0eb8a42d23ca",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f2d65576f5f9bfb47a66f5813430813dcf9368f2",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "c5e03ed755180e8e535c03420a10e07b36358fd9",
}
F2K6C2_ADDITIONS = {"tests/structural_organization/test_f2k6c2_mutation_conformance.py", "validation/profiles/G3.0.57.yaml"}
F2K6C1_TESTED_TREE = "0c6ce5e283b6b62d9984c93e4ae64ed30b5c8f64"
F2K6C1_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "13848b3c51f033eac7211838d8a2000886ad532a",
    "tests/structural_organization/test_f2k6c1_current_conformance.py": "9c843e88b24a21bacfa24705230aa4fff76d866d",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "84c8e982c91a3f5609133d6f7aae3eac3a039ede",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "c6f57a4ee27682cbd8935d6c879384e67ade8b93",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1bc988ca8b0dd5da78827556aa2cf899be6279fc",
}
F2K6C1_FAILED_TREE = "f3c19fd76c7c2702a2f3b6f5e3891060b3337c59"
F2K6C1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "0ebdb6941d2b65f2f5ba738dd526358b9e95585a",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "4ef404828b9fc3deabe0cc60eaef1dee5de54024",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "2db76237a195c21f4cce9fff82757c323dbd1139",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ee3087a7d4d0a8e6a2809474c64b606cf21a0308",
}
F2K6C1_ADDITIONS = {"tests/structural_organization/test_f2k6c1_current_conformance.py", "validation/profiles/G3.0.56.yaml"}
F2K6B2E_TESTED_TREE = "703b041f0091cc42f61819fc0e4eab6c8bd624d6"
F2K6B2E_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f10608f3de96714ec5e208480221375ecc5733ed",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "80e3c7377080781c337c5f6077e0639809bd1e32",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "47dc86796b4314a27d9143469bfd88d948e9b318",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "9753b72c6d5009f36b5b0953bb6bd583aea1273f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "e16f431985972147494c97506cfe37dcf19db2ed",
    "audit_engine/semantic_audit/graph/analysis/traversal.py": "0b321e8a3e1c2d6e750c8dcca47db13ae1de6b91",
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": "2c9b97d0b66caa5b462762a45871b46fa9462581",
    "audit_engine/semantic_audit/graph/backend/networkx_traversal.py": "62fc7941844a42e87af68862a8353179982350fe",
    "graph_engine/algorithms/bounded_traversal.py": "0590dd76d33970d8e2e9618ee6a4073265c830a8",
}
F2K6B2E_ADDITIONS = {"tests/structural_organization/test_f2k6b2e_production_u.py", "validation/profiles/G3.0.55.yaml"}
F2K6B2D2D_TESTED_TREE = "12760070c4f874e5df075c81627a1c53cae44c91"
F2K6B2D2D_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "d6d95506f34b3ecc9024291bbfacfb1d63be2751",
    "tests/structural_organization/test_f2k6b_occurrence_compatibility.py": "784829b6e42d7c74136c53f5413c4494c3f13cd2",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "ef5d362de206e042400962cddeb681a41f5839c3",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "2d803e9dc7d664f05ec6ddba322b5d4e655f152b",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "897739223d41592d4a3a8bc77a26d87b364c1288",
}
F2K6B2D2D_ADDITIONS = {"tests/structural_organization/test_f2k6b2d2d_operational_qualification.py", "validation/profiles/G3.0.54.yaml"}
F2K6B2D2C_TESTED_TREE = "e1eb6200575ed2c9cac8f97ceeb79759f32b0719"
F2K6B2D2C_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "0f4c329aaca472cafa8148a63cfd84574978eb25",
    "tests/structural_organization/test_f2k6b_occurrence_compatibility.py": "2d7d730dab516aed95d9747379035d1db2afcedd",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "a85efbe826e5964002d2ea5902089122be3198ce",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d9019acae2641e395a7dd11034025f53b6fb410a",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "86a908e2cdaba8872e801736f85e112473810d9a",
}
F2K6B2D2C_ADDITIONS = {"tests/structural_organization/test_f2k6b2d2c_materialized_candidate.py", "validation/profiles/G3.0.53.yaml"}
F2K6B2D2B_TESTED_TREE = "0f5ac28f20a7aedeb6f8db6b918d6ae563e1e2af"
F2K6B2D2B_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "66d3fff73d9dd3b90914e3edc4ab50800cf19472",
    "tests/structural_organization/test_f2k6b_occurrence_compatibility.py": "57e30a570738128c5cd7afda6b1606c75b30c8b3",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "e10e2dff0411128070d21ec10236fc1c63ca09b6",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "9a4e251c6b8d0bafb20da7d70a702689851ad0b3",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "73c9ad25edb5df3de9711420fa83aa34db2ae2d9",
}
F2K6B2D2B_ADDITIONS = {"tests/structural_organization/test_f2k6b2d2b_effective_binding.py", "validation/profiles/G3.0.52.yaml"}
F2K6B2D2A_TESTED_TREE = "7161b9e98ccf764840b88404bc26afa4c76844b0"
F2K6B2D2A_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "5839781e76934b68481d580bb65d1fe593000140",
    "tests/structural_organization/test_f2k6b_occurrence_compatibility.py": "eb14eee166cf1e96b12c106dee47d3c254fd936e",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "fd4bc309e208f2e8a8ba3b8c7ac1368977935092",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6567d566a9a49678a1687aa5cb10b6cca73be46f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "e4f2d60e452a3f51c95a174be6b123ce04de9f5b",
}
F2K6B2D2A_ADDITIONS = {"tests/structural_organization/test_f2k6b2d2a_unified_producer.py", "validation/profiles/G3.0.51.yaml"}
F2K6B2D1_TESTED_TREE = "5973493bc059b349add7799249e7c66e82c39d60"
F2K6B2D1_CORRECTION_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8bab65a3b496592f8a0d75f23e8c653bc3eac117",
    "tests/structural_organization/test_f2k6b2d_p_finite_qualification.py": "47a9c8340f1195d558a375407619074ec7a98282",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "cb7431f2249a476e1428ff7cca408cfc87ed03f2",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "fb2d76ada421d6b25e517b58f6ec74daab95e1f0",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "43069977070934a12b0981db89a3df1ffdcdd7d1",
}
F2K6B2D1_FAILED_TREE = "d30c694581e8157e5365407129cc80a9cbebbd40"
F2K6B2D1_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "aa8010e91c1bfe6d73a74311ce99fcf8aad539ad",
    "tests/structural_organization/test_f2k6b_occurrence_compatibility.py": "f49d75338fe50d177c3e0cf206c2f4f8209f5464",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "b8ce0f3a03424f4f0a9414e665a8cacba759680c",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "126f1817ec0a9deb2c6e12b709aa14151694f3b3",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "696ab9eb542a47f28532e5789faf0cc7ac7a84bb",
}
F2K6B2D1_ADDITIONS = {"tests/structural_organization/test_f2k6b2d_p_finite_qualification.py", "validation/profiles/G3.0.50.yaml"}
F2K6B2ABC_TESTED_TREE = "399622d84e12238306b018afb0008c8be832f75b"
F2K6B2_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "103f1fb4fc3f6734486b758673f1ae0c79056a0e",
    "tests/structural_organization/test_f2k6b_occurrence_compatibility.py": "a3aafb47209db6285ed19a8ae327e331f63dc184",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "20bc420ea6394c93167345f7a7281ce6b50c5d7d",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a54272a36b176398ea4e005c08abf6b7b61b89b8",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "a409f8641dbc1e32751cbe0a261fa9ad684cc578",
}
F2K6B2_ADDITIONS = {"tests/structural_organization/test_f2k6b2_correction_candidates.py", "validation/profiles/G3.0.49.yaml"}
F2K6B1_TESTED_TREE = "bc5c33ddc09c3ccf5b7a534028be0bd74a9b494d"
F2K6B_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "dce542e561d1e3ca0e5f19d8ca4f01a2a48bc80c",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "9624d646090e8df0cd8f5073aeb7b8ea02adc7a3",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b7bc7e11486773769d44437a64ca033b69fcf0c1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "7270aea1339bfda5318a8cac69c94a8e2d48fe7e",
}
F2K6B_ADDITIONS = {"tests/structural_organization/test_f2k6b_occurrence_compatibility.py", "validation/profiles/G3.0.48.yaml"}
F2K6A_TESTED_TREE = "06f7203ceac10af4b659eb513b97ae4556d30cec"
F2K6_ORIGINALS = {
    "tests/structural_organization/test_f1_packaging_baseline.py": "c589ed3905307fb1b694fd3bc6571ea0d3a75703",
    "tests/structural_organization/test_f2b3_packaging_integrity.py": "0f8e01d0bb01cbf48215d04fca55f90c5869f7c1",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "d4de516e0ebf3f59f42d57a0e3376ee81eb7eec5",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "dfe7be78bae05f14ac33ea1628eb9c81f3d3add5",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "cdae92b8131344f01a9028beabb2eec5573c725b",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "3dc6638395c8195905645eeb718f5ab106cbe009",
    "audit_engine/semantic_audit/graph/analysis/traversal.py": "76b32561681fbc2d65ede06e3d9a3fab984bda7c",
    "audit_engine/semantic_audit/graph/backend/networkx_traversal.py": "4d790feecd44f45d0b12141c02723b4bf030a75d",
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": "7abf3a93e397db94ec80ad1024cc28c38566d85a",
}
F2K6_ADDITIONS = {"graph_engine/algorithms/bounded_traversal.py", "tests/structural_organization/_f2k6_historical_sources.py", "tests/structural_organization/test_f2k6_production_traversal.py", "validation/profiles/G3.0.47.yaml"}
F2K5E_TESTED_TREE = "123468e18bb6a889b22ec703ea66ab00fce7337a"
F2K5E_ORIGINALS = {
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "226837336c32cbfc6a302d92e845bdb03f4696e0",
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "771cc8a619f06c4fe98cb01b85e7282a60d41b18",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "8ae6dd5c601a53db94f08ec66a5f9c3b1fa890af",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "2b05ad545114401420bdf55ef97914c221960608",
    "tests/structural_organization/test_f2d1_query_boundary.py": "435948c41d8ebfe67283f3c58068ce486c002332",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "becf947eeeb68ecf41b028081fa1409697703d0a",
    "tests/structural_organization/test_f2e2_identity_contract.py": "38bbbf1191e6f895c5c758178e6287df1f35ccdf",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "bfee2a3d0bec369d246245656bf6d5e3846b5399",
    "tests/structural_organization/test_f2f2_witness_contract.py": "a2ddb7769be5dcb50bf60e07b49e79bb72895d7f",
    "tests/structural_organization/test_f2g2_binding_contract.py": "b73e8775749d07e4b165493bcbde8337f36900ab",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "1ad67de9667850fe4f0828820dcfa9b3f5f697de",
}
F2K5E_ADDITIONS = {"tests/structural_organization/test_f2k5e_finite_candidate_qualification.py", "validation/profiles/G3.0.46.yaml"}
F2K5D_TESTED_TREE = "d9ba97601b1a8d8a0cd144606de6abb2068b53e6"
F2K5D_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "5ef8ae31b81e46fc9bace1b03b3d2349a002d455",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b53eb0e1126111253f99806ad0cdf20d7ddde47c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "20dd2f947e12d5cca3d93bf6e55cecc565c8024f",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "51a52f4eba2dd5e743e3f7a9ec53aede2e26f176",
    "tests/structural_organization/test_f2d1_query_boundary.py": "749adcc7c2ea6913dc6caf72708c7dd7405ddb57",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "eccebd891929eaa384b82c37248898d116f94daa",
    "tests/structural_organization/test_f2e2_identity_contract.py": "4511c11adaac02282dce04823fcb6c9a5d0eeb0f",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "e055de2c518910c8442a0893f86034728287b00d",
    "tests/structural_organization/test_f2f2_witness_contract.py": "ed29fcdefd0036e8f3bc306cf159e531ebcb4db6",
    "tests/structural_organization/test_f2g2_binding_contract.py": "27c6b8f0d5ef5f94bce35542d8b67fac4a06d44b",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "f397720bdaafed541b167f8770d90514cc72bdcc",
}
F2K5D_ADDITIONS = {"tests/structural_organization/_f2k5d_neutral_prototype.py", "tests/structural_organization/test_f2k5d_comparative_feasibility.py", "validation/profiles/G3.0.45.yaml"}
F2K5C_ACCEPTANCE_TREE = "c4df4a44113a57d146888ef0404361169ec403ab"
F2K5C_ACCEPTANCE_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "e94327023f84a604b2001d00f6252cf5c5c38e87",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "26536d694a45b4b9fea10ea5ad2d8c1faf13a7ce",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ddc62b03caa4d259fdc508deb1da4567497ba05e",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e093826004d0961b3da6b236de5e0ab7c7b1afc1",
}
F2K5C_TESTED_TREE = "afd05dff1a9d74148f9baa68244f3850979a1fdf"
F2K5C_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "54fbc260aa3d0f5398b7d55d92ed533f9d3444de",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "06c3067fe8a135274b827509318cb4ab72840410",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "cd25cf5f27082e20a3c5076f915b54db330bdaab",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "268b6d18da6623158b09bf51139a4ffd8bc12df0",
    "tests/structural_organization/test_f2d1_query_boundary.py": "3ae7611beafd7f68c6850c4bec6986fa636ab760",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "8c0d5d287c8dc4c0e8ed154daa7f399ff5bd0ec0",
    "tests/structural_organization/test_f2e2_identity_contract.py": "d995a7ebfd40b1f5c22b6fd475887d7dfe75030f",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "5ea9a726b3f8d140d125537379886450bab0e2a2",
    "tests/structural_organization/test_f2f2_witness_contract.py": "69670ceabdd913276c8cd84a7ef17e8dcc791dfe",
    "tests/structural_organization/test_f2g2_binding_contract.py": "88591a9a96e8ef6795f9c190577c731f060f6dbe",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "8d223773b546489442137e1f47374255aaa460b9",
}
F2K5C_ADDITIONS = {"tests/structural_organization/test_f2k5c_mutation_and_exclusion.py", "validation/profiles/G3.0.44.yaml"}
F2K5B_ACCEPTANCE_TREE = "57729a60f204af56e44a862b5313178967ad5b13"
F2K5B_ACCEPTANCE_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "5688520c76b5c1254bf9c7f0d7b291effdc6e90b",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "32cf53e8a0d8a769225f5e02877ef664b8d47134",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ad9524632eca6bf07597d9d6bb143f66e0cc5b0e",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "8f6c86a7c443dc6126f81da00e74c1d80275521b",
}
F2K5B_TESTED_TREE = "f05a3afd52c6a3e6db4d46838cf3fe565421b463"
F2K5B_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "7cd89ed0320d9b39378cf5f8193c25aa45c133f1",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "d930613d33e20162ec2a26f18ca70af6f04b050f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "422686e7073802d82936d681ed2012edefc7503b",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7f872ac26f00554229c2a92f5955736e3523195f",
    "tests/structural_organization/test_f2d1_query_boundary.py": "e2f2d12d643e6449550e494e612b2d0fda3babc5",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "e37099477729c5fccb7dce92206053d70708c84d",
    "tests/structural_organization/test_f2e2_identity_contract.py": "eb04af3f0e8fca039ddb92b441ed8146471e8985",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "13f4a128fea65374b75bffb9aea2b845b2004911",
    "tests/structural_organization/test_f2f2_witness_contract.py": "e56176ea75079c723604d50ab5dd021c6ce1d75f",
    "tests/structural_organization/test_f2g2_binding_contract.py": "7d1a6449bf91b1edb29c88106ec20631c88b05b2",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "e05ab45c83a2beeec94f63549790d41ed0c00fdf",
}
F2K5B_ADDITIONS = {"tests/structural_organization/test_f2k5b_occurrence_observation.py", "validation/profiles/G3.0.43.yaml"}
F2K5A_ACCEPTANCE_TREE = "d6ebbc7d3e773e2000ef5a435d451bed8eabdf23"
F2K5A_ACCEPTANCE_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "c0c85a677986fc4825f5ae739b7635b5319d1c85",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "8772cb8ab9ab4fa3a08947441b74c92b6ed54503",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "cc13af3c568c040796626716b843c8b68014b198",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "6aaa8c9701c8659aba85cae38972bfb2ebd613c3",
}
F2K5A_TESTED_TREE = "75ddb0917a37b49bb878b4cee3b06cc60c960eaa"
F2K5A_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "e893b28b995d773c8c498cd1bcc8482278e55152",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "c353218646e3c45fd9bad0edc62f6272961f1197",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "59ea16f78bf4ec3271689a1dee78218bc72c8491",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "0574e30d9f69c5376b178c266bd9d801d2fbed21",
    "tests/structural_organization/test_f2d1_query_boundary.py": "2f3bfe1e0f01932f5f133213b0cfc54ff6a46997",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "d4d8368db6cd03aae4b010057bad8ac4b1b8efd7",
    "tests/structural_organization/test_f2e2_identity_contract.py": "1987ae86bdbd29c08cf367dcfeb03b6a40b093d9",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "4b0cdaef80fd201b05444ea5aa2d999f8ac9d872",
    "tests/structural_organization/test_f2f2_witness_contract.py": "677204705cd754c2d7b66593c03aad85bdbc812a",
    "tests/structural_organization/test_f2g2_binding_contract.py": "d3f5f938b9df200a12436eddb5aa896abe624a61",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "8e90e19648edbe990caf2343892edcb4bf952d3e",
}
F2K5A_ADDITIONS = {"tests/structural_organization/test_f2k5a_reference_qualification.py", "validation/profiles/G3.0.42.yaml"}
F2K4_PLAN_TREE = "fdf01b337125fc42f69fb414bc56c38584d6f730"
F2K4_PLAN_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "f844f5926cf6d2fa54926c25fd1bf1db342b1376",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "0b6334fe6b3f7cd9b2d3794d8ffacf0f5a1391b0",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "959f3b79bce4ccb3105345c2698a2cfe4ace577c",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "3836993488e3ad8f3260640f16a0b1c1f92a735b",
}
F2K3_REVIEW_TREE = "e61e2753da72aec85ecba55e27b7aa30dfba43a7"
F2K3_REVIEW_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "4b62fe1e0919be5548150881ee1aff249ad741a2",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1de814efc775d6605c60d73b6ada279130184e05",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9feea382a98215f0ce9a97d978920049baaad3ca",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "bd5cc43e8156388a7bac71e0c291ba473f531993",
}
F2K2_REVIEW_TREE = "7f54e797ccb8c4f4e8490362ac3dbb791d7595cc"
F2K2_REVIEW_ORIGINALS = {
    "docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md": "31cce2532634b41e0f1e743f484d80109c7066fb",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "46f950a2c73c26c70d8ebb91aadecb2b45202499",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "29a7ff9dc77fe7b18a74335b3633ea22c8deee61",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "10f6cbc47a984afa37e60277a8e11ceb8dcd0cd4",
}
F2K1_TESTED_TREE = "add782dcca6421564b1efe34384fb42194e84c55"
F2K1_BASE_TREE = "fe15f8986376bad03c4930b8ab597f747a343243"
F2K1_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f1eb8ed7e633709b44fddf30ae4f9040e991ed07",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "6c18411d48647e139b3cc3d00b8e22c4e10af3e3",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "dcb056070ab74939a10b1182c9ebb02ab338a5e5",
    "tests/structural_organization/test_f2d1_query_boundary.py": "6d30e7ef85b9db63c3548133700731a294110e00",
    "tests/structural_organization/test_f2e1_identity_boundary.py": "9864c26d469215d24d9caac29ce78f3a93c282ed",
    "tests/structural_organization/test_f2e2_identity_contract.py": "83d80cac6ce2da5a390b4548221fbc29af63b5bc",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "a887f45d965369b876f2fd9ae7601eda28662805",
    "tests/structural_organization/test_f2f2_witness_contract.py": "a4a882621863c05f924e57cc02b36ddea32c2781",
    "tests/structural_organization/test_f2g2_binding_contract.py": "a062d4f14be384e64e218ae26a988614407ee384",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py": "8aad4cdc413bc4913d0ae62769ab11e453c498d0",
}
F2K1_ADDITIONS = {"docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md", "validation/profiles/G3.0.41.yaml", "tests/structural_organization/test_f2k1_traversal_boundary.py"}
# P7.1c.8 restores both the intervening Instant head and accepted c.5 tree.
OI10_P7_1C_8_INTERVENING_TREE = "67bebdcb601de20548829a69dda6174b9178646b"
OI10_P7_1C_8_ACCEPTED_TREE = "500f56e88b1b09084df230626ad8f9b9b3f2e5d3"
OI10_P7_1C_8_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "666cb67c249e6538f21c2d196ffd4ca32cc86212",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "da0120258a88e3bb7fdf4cd4b4b8ed37c79676f8",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "4d3f8a57d2d4ac5a771bae6b5b9863f5a777e985",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "c64435a4b1fe7aceddf00bd601cc271ed32d6731",
}
OI10_P7_1C_8_REMOVED = {
    ".github/workflows/p7_1c_6_cross_store_ownership.yml": "952edb9a928b432849b9e8590201014762fd24a4",
    "tests/semantic_graph/test_p7_1c_6_cross_store_ownership.py": "de793cf6508ce7326ab9e215227863e81cab8af8",
}
OI10_P7_1C_8_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1c.8-Paired-Ownership-Cumulative-Reconciliation.md"}
OI10_P7_1C_8_INTERVENING_ADDITIONS = {
    ".github/workflows/p7_1c_6_cross_store_ownership.yml",
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1c.6-Cross-Store-Paired-Ownership.md",
    "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1c.7-Consolidated-Paired-Ownership-Closure.md",
    "tests/semantic_graph/test_p7_1c_6_cross_store_ownership.py",
}
OI10_P7_1D_1_PREDECESSOR_TREE = "683ea69caedf5a578e9b0f15ee7d50bafd9e5d46"
OI10_P7_1D_1_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "713b394f6d572510d6723c05aa478b1d263dfa56",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "cc5d213b083bb5a652439df58f9d5b20691e5fe9",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "0fea33b0d84547a613abb9b854990429f32c6699",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "f8a81ab9395b8128f0704e46ad7c9d0bca8919b6",
}
OI10_P7_1D_1_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.1-Adapter-Consumer-Boundary-Census-50639155296.md"}
OI10_P7_1D_2_PREDECESSOR_TREE = "eecf7ae0b2a576a4e6df37d4c7a6e520adbcd227"
OI10_P7_1D_2_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "31bee445a64924d1775483133f55ec9a7715ac2e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "634ca03699980d437a02fac99095315dcf75dd7f",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "c186150a9a0653aef8ad92cc1f3d3190a6f359e1",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "ec8bf56ef9f4eda800fc2bdb1c5a98accd7589d2",
}
OI10_P7_1D_2_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.2-Operation-Disposition-and-Native-Consumer-50640705630.md"}
OI10_P7_1D_2A_FAILED_TREE = "f980a32872d603f83d678df61dd32ffd4240aa59"
OI10_P7_1D_2A_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "23adc05ef1f8ab18ba28f9bed7a1609971a22df4",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d2141a831912d05b461c1b6cdb1f2beda44cddbc",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "317398842dd48bebecb37caa2577e721f8b3976b",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "88ed627c8b05c9746136ade9400fbb8d3b9772b1",
}
OI10_P7_1D_2A_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.2a-Iterable-Consumer-Correction-50643276153.md"}
OI10_P7_1D_3_PREDECESSOR_TREE = "180c71b9eef6a5a0d9a38ac8db87507aa7c78d85"
OI10_P7_1D_3_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "72ac1a5a513925830d098e6c67b4c7e2f4def9c0",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9223474d142ab772ab732311dbb86a38b0fcf61a",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "dcad23e16dca8015b60d898d9c2f2d434db337a0",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "b27dbd749ff2668ea640ab99dd58e3e50bb51027",
}
OI10_P7_1D_3_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.3-Import-Consumer-and-Analysis-Service-50653023046.md"}
OI10_P7_1D_4_PREDECESSOR_TREE = "19be91794a5f5750b4ba2d19b31a017b229f9091"
OI10_P7_1D_4_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5c44d2c7391b943fff21973e6b1d75929ad048c8",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "e8510662cfc6e52d1b3edd6eba99770a3166eea0",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "b397e52ad6367b12d6887a7e9a6170bdab1547fd",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "d5a2673a6bd962d7aa10a773e079d69c549489b4",
}
OI10_P7_1D_4_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.4-File-Candidate-Graph-50658845187.md"}
OI10_P7_1D_5_PREDECESSOR_TREE = "76235824bc31f47b6a7f1d9358dc8929beb8bdb8"
OI10_P7_1D_5_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "690b0900e82c55649ddcfc2168cf41c713b4239b",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "33283808156da8cf4d8886da6ed29bde3e16851b",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7b69417acb20af325c918a06d25bd7a5062bc3a7",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "cf75bcb26b2788d82c8d3201713f00097614bdbf",
}
OI10_P7_1D_5_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.5-Candidate-Reachability-50662625352.md"}
OI10_P7_1D_6_PREDECESSOR_TREE = "40e9d06d3e6f9f9ec1bf6bc9ce6ca9d8aae30bc6"
OI10_P7_1D_6_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "652a12b50bb567166d6f87bde548d72442c521cd",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "aa539afaed14efea50ab8dd085c2a377c835eb4e",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "0ac32ecee990c5ff5a5edd9230c454f77968244a",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "b7da50c074d169d9c4f1217842fee20bc8d8e4c4",
}
OI10_P7_1D_6_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.6-Complete-Import-Census-50666169828.md"}
OI10_P7_1D_7_PREDECESSOR_TREE = "26d2177c93630205282fa923c40af2764c5a8428"
OI10_P7_1D_7_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a0325130d24ec9669ee0e338f977da8681835a20",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "c99e29babe8a0cc3f94693785e2d4931338047b5",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "0e938ad937e961ad7b9b0abf9be88a447956014f",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "1ab23a1afaf48607e43bb5a503ac292570b99924",
}
OI10_P7_1D_7_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.7-Expanded-Reachability-Import-Context-50669069621.md"}
OI10_P7_1D_8_PREDECESSOR_TREE = "62cbd5d6278e006719d34d8c9295067fca868b4d"
OI10_P7_1D_8_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1a3b669ebc60986762b31c844833d4558e662e86",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "864ffd9920450173eb3629233427bf9c3278adf3",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "89ea0ed04225ae485f12bae0a43e36f09a756073",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "4f207cd345e879b5caccb7a29ff112554177b637",
}
OI10_P7_1D_8_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.8-Context-Projected-Graphs-50713123167.md"}
OI10_P7_1D_9_PREDECESSOR_TREE = "4f66b5b8ea0049e5b692486da9aa9b9dd7223c09"
OI10_P7_1D_9_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "bec779802bdd21ddf28366afa7994feddb4c049a",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8246e847bcbc2922dddabdbdd88bac4de21d0757",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "1d9c79b25d99b54c9204d75a6836313b4f34463d",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "f1169e813e9747841a593b5d0c3e9d6b7e98b172",
}
OI10_P7_1D_9_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.9-Function-Edge-Sensitivity-50715628466.md"}
OI10_P7_1D_10_PREDECESSOR_TREE = "75ba7e8883ffceea1688c6dbbde89fee0c467f55"
OI10_P7_1D_10_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3bd3553b187514ceaece9e7285341eceaf0776ae",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1b70b15a668b82d3be59e65b871867fa343a9b95",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "84f306afb369773a80c0a371368822c91c8836cf",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "3a4cd7ce77ddb658bfb8f85ef2ef9adf93ffc9f0",
}
OI10_P7_1D_10_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.10-Joint-Edge-Sensitivity-50720910411.md"}
OI10_P7_1D_11_PREDECESSOR_TREE = "c08d3e2aad501f162e9e7b254462a59946b5434f"
OI10_P7_1D_11_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5baf513497b44dc6f74bb362fffde5b5518bb67c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "341dad34383835dfe411a6cb63a1fbd32e066b48",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e9bbc1d60451616617a768aa7349801a28d2c18d",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "470fec7944b686f72b5223aa6b7ad1a93a11a1f9",
}
OI10_P7_1D_11_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.11-Lexical-Caller-Boundary-50725185443.md"}
OI10_P7_1D_12_PREDECESSOR_TREE = "887accd9e5c54fa263be22cbbd8d2d14073cc712"
OI10_P7_1D_12_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "18c81b47402643d7372b7f180d7f83c65e1cd065",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "3b3f4584c6116bae3b5ed461222bb55f8a76b776",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ff6c89ead64d0da5f4efb250199246c52c4f02ed",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "5f943e03c71797326a570bfe06b2557676d43212",
}
OI10_P7_1D_12_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.12-Path-Supported-Caller-Routes-50730676874.md"}
OI10_P7_1D_13_PREDECESSOR_TREE = "32829ad7e78d73bf46266541a9a9b1c81812c829"
OI10_P7_1D_13_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "86e3ab9a3f47e7e417188d6c4bb05508ae0e591e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "e8e47ef541f3d42e9d75ce7abe782720512abb69",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "5e3e18b0d361e73a529f082c225758ecfb012def",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "e46a2087c19d21ddc6b2ac972f051f883aca0083",
}
OI10_P7_1D_13_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.13-Lexical-Binding-Event-Screen-50737065490.md"}
OI10_P7_1D_14_PREDECESSOR_TREE = "422aa415286b26e234c8127b2d6485f670656bdc"
OI10_P7_1D_14_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a98501f02af03f9baeff332965e5834d30cc65ac",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "35817a62f4a0996f523d467aa834c6ed7a4163de",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "a26f5da9da7443e036b0f194f5803aa51625a974",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "cba9c0fc76f85f191c65a9917690034d9b88de7b",
}
OI10_P7_1D_14_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.14-Receiver-Construction-50745803622.md"}
OI10_P7_1D_14A_FAILED_TREE = "2573d84c76681c94bc90ca9aa7354405703b095b"
OI10_P7_1D_14A_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "cd312d522bd10f4139653a3457295ad1f50c2188",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8699ab7ad49cf9d28d5d1f96ddd1c1cca33d8719",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "bb0f35b454c8317dcf4df0d7e945df127d2682e1",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "92352fc5070146ffa90b0ead1f2d4df7ba4bf9ab",
}
OI10_P7_1D_14A_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.14a-Population-Reconciliation-50750811707.md"}
OI10_P7_1D_15_PREDECESSOR_TREE = "931190b85b2da35c1d4682b1adc1bb97e30cc4a3"
OI10_P7_1D_15_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "38184ace54ed301d10eebb654df0275b5881952a",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "3b6f2e8ae1dc1168371adaf8e8295412f35404c1",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "cfde923fe7e3f9688ed9b9815d02343a9388e70b",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "33190c9f72eaf7c53a58d7b1e17c853245e77ae0",
}
OI10_P7_1D_15_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.15-Factory-Return-Alias-Provenance-50829513109.md"}
OI10_P7_1D_16_PREDECESSOR_TREE = "01e61a219adf820eb981926a39bcdbc088bdb532"
OI10_P7_1D_16_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3d6e88ca9139241ba27d7c087ece7e165f2a20cc",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "0288d833e5d89150b4557c8f0b43ee0e8c5e3254",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "68fb4a1691021c2f769080622b732c510b9f9b7f",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "aec2cc6094a463f0749570304d5464a5d1e7700c",
}
OI10_P7_1D_16_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.16-Argument-Parameter-Receiver-Provenance-50861550249.md"}
OI10_P7_1D_17_PREDECESSOR_TREE = "82a17b76a753973192a92b96d86b8cab0a3f6763"
OI10_P7_1D_17_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "ec4f19d3966bd06e5eec02fecdbec5aff1f56730",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "254f7a25a5c560b051935c49fe53c71f855f5509",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "905f51e563dfa7328870caa94918d47c1e1aa4dc",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "7ed40961c602e2c2c748c768cac3ce71cb5a9ffc",
}
OI10_P7_1D_17_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.17-Instance-Field-Constructor-Provenance-50865241696.md"}
OI10_P7_1D_18_PREDECESSOR_TREE = "f4fedb1c44e5ac8d945881d4ea47133030c8145c"
OI10_P7_1D_18_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "e2f0ed35f3c0c57f1bc7e8598638306b031835ca",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "61096bf0ac9c843b408ce3e3cf4cdbfd1bb08526",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "5b1dc2991f51112a55cbd64ed39f87da93a5d96b",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "f6631b74e8d51e72636fdbdecd926f7ce6fb516f",
}
OI10_P7_1D_18_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.18-Inheritance-Super-Provenance-50868793302.md"}
OI10_P7_1D_19_PREDECESSOR_TREE = "3149cdc617ae7c20002163070a94960f3d63cadf"
OI10_P7_1D_19_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "fd07f8ba869b685e086561079153403ba4c16669",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d9c8d85be51542341d425d23a1d2f7f5946a8f32",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "23161049004eaf969af697534277a29273183629",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "27d94d1e55936f99b4d110c7b57c9ee17385b877",
}
OI10_P7_1D_19_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.19-Lexical-C3-Class-Census-50873422317.md"}
OI10_P7_1D_20_PREDECESSOR_TREE = "ea8cee6cadb50534d9f6644e6c8a651709e1cf47"
OI10_P7_1D_20_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "e4db2055f55b012346c82e4a0e1e2946963fce72",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d5f6447580f4c225c3f39ebe82c59c0047ce3057",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e7f3f81b0c15c7218e423e06dcd92aeb38026134",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "a52ef9b28d6f5acafbdc9c6046bf000f9751f7cc",
}
OI10_P7_1D_20_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.20-All-Class-Closure-Receiver-Census-50876825844.md"}
OI10_P7_1D_21_PREDECESSOR_TREE = "ad9688fafee665235765a06239154b8d48e0f649"
OI10_P7_1D_21_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "7d72a7efda715da1a30b361244073074848b4a3b",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5a6b1d12e741ccf756b12e7b2f2431861a15854c",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "d095555d1b1331fe34d656616982e66e579b0114",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "860bcf17ce4a35352d61ed8a628e0cd5011298c5",
}
OI10_P7_1D_21_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.21-Receiver-Spelling-Attribute-Census-50882242856.md"}
OI10_P7_1D_22_PREDECESSOR_TREE = "92c9e15c932c3900737ba22b69b8857d77fcd247"
OI10_P7_1D_22_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "884b10354321fb10db126aa521bc5d7ae39352b6",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9f3834d4deaa2b687b0ab618750986ea4a44d228",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "19a66c0886a25a4c1fe02a217d1f8107d1b3a96f",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "9547f323a20d16ca0adae1a055246c6ab360c47d",
}
OI10_P7_1D_22_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.22-Attribute-Field-Event-Provenance-50884735168.md"}
OI10_P7_1D_23_PREDECESSOR_TREE = "e2366c352b3a97406c30e9b80b18382f1b9802f1"
OI10_P7_1D_23_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "7ea9fa07b39dd20e534520a3fa3c4ccb48540937",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "d992024c872bc7b61d56069df013c71bc7539425",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e462dff209ff76672a9b817f186972f28fb6e77d",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "89bbc4088c0c0c0eb07cffa7c755bfe9af784a42",
}
OI10_P7_1D_23_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.23-Attribute-Origin-Class-Spelling-50890061554.md"}
OI10_P7_1D_24_PREDECESSOR_TREE = "a9485d3a59db145980ffb1658781f40b3597a336"
OI10_P7_1D_24_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "40d5f2a7ddd9360de0158698165341ad7e77b01d",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "105ea977d835c0e3f8d0617bd30e96c68cee253c",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "c473f120de68326ba40dc08b5c21fca5b785c352",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "c10229c20d5053d5070ceeb648d6c4c3292761de",
}
OI10_P7_1D_24_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.24-Attribute-Ancestor-Qualification-50893263418.md"}
OI10_P7_1D_25_PREDECESSOR_TREE = "86c380506da8ae3f8e5ddd75fe09461a617517b1"
OI10_P7_1D_25_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "446a206eaf610a3a906dc60492fdeca30255bab6",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "4cd00d184ccfa38a78ac0622086d6e7316eaa1c0",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "30645200b6245ff62f5f2363b2a4f15d6c1df81c",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "afe935a76fb80931bfcdec2ee784b7b54d505086",
}
OI10_P7_1D_25_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.25-Unresolved-Base-Expression-Qualification-50897765145.md"}
OI10_P7_1D_26_PREDECESSOR_TREE = "4f78f8490b2242bb0c0908bc353d7af4cdeb31e4"
OI10_P7_1D_26_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "629eb9f630c29618767ad29a8574900dc439a54f",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "b059abaa5c879961d24d8fc6760838c94dc91ff1",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "be48ab9d4e6090860256b2dbb760af5e81a9fb6d",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "017b6b16bd9d08570b16be7a884b53f199a70140",
}
OI10_P7_1D_26_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.26-Reexport-Binding-Inheritance-Qualification-51000726854.md"}
OI10_P7_1D_27_PREDECESSOR_TREE = "2a59ebc942659350cdbce55f5c1e0d6f996024a4"
OI10_P7_1D_27_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1f5252cb4f2e13c288e089faaba2ef3375c4acb6",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f8d37ba2d436bcbe775977135f7d7c1ded069d7a",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "83c2d5166a5249ede6384e016faf59b494ba8a32",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "79874f8cf0fa631353825161e86ef70c0c25ff47",
}
OI10_P7_1D_27_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.27-Assignment-Origin-Qualification-51004905277.md"}
OI10_P7_1D_28_PREDECESSOR_TREE = "dcb38cf0351ae11d564b9ceb0b9660187cb8d294"
OI10_P7_1D_28_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a165ae08a7716205078cffbd9d3c1536ff6dce7e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "6735ce25999d927cf8374b58fc29f72240d258e9",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7b3206ea6ba38778c259f7ee480ab886aceb59c6",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "68e90e10d07c3ff00957f0c797ca1b03bfd4b509",
}
OI10_P7_1D_28_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.28-Nested-Class-Dispatch-Qualification-51008240267.md"}
OI10_P7_1D_29_PREDECESSOR_TREE = "6811ca0aa9024248f052c6f64988ff2961d2c77d"
OI10_P7_1D_29_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "2430b19863d1ac95a4b40c70d282b93ce830eec0",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "e5da39f5f800bd357500b500072711f633e7bc4a",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7d5c6b2ab7e99bf1f3f93dccd853349acd4e44c4",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "be5f4fb6dbf8c6feccd7953f02e4fc7d3e887112",
}
OI10_P7_1D_29_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.29-Residual-Nested-Boundary-Reconciliation-51011552031.md"}
OI10_P7_1D_30_PREDECESSOR_TREE = "6e126ac09e7d93f8f59ad7323e8858d78d5afe76"
OI10_P7_1D_30_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b3f473405d2f87f7ec528b8bc0c77ee570bd16ac",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "fd2640674c97b8d21fb804ea61555e65f58f4025",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "97302a7b14e3625c55b7ace916c8a37a765b2b5b",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "04e4c2e07757b712555e008731e809b2a33d1b69",
}
OI10_P7_1D_30_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.30-External-Base-Decorator-Identity-Qualification-51023363884.md"}
OI10_P7_1D_31_PREDECESSOR_TREE = "98309d16f9b784e63445daa318ff2931859d330a"
OI10_P7_1D_31_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "88c305d5859e80c475fd47c15be70d106238277a",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "00a14570f287d55cc323105df62767e808d3cbf4",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "4d7cc836b8246b01c6f139766f8b3c1234374361",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "d42bd28a3235aa296fe7a3ee70bcec3c7061ed48",
}
OI10_P7_1D_31_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.31-Original-Context-Reachability-51030033919.md"}
OI10_P7_1D_31A_PREDECESSOR_TREE = '85c01bd9efa9582648d961e9a015aa113f1e3a7f'
OI10_P7_1D_31A_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "be8816da89e8225d453b71d7845c835c2f002b9c",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "a1f3ff17b41e51121d777f646a8a438219ed17f9",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "b69cce09dbfdc12bc38f6821ea6eeef6b0acb400",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "24d6464e921b6c50b0a4a7dcc1413e1741e6266b"
}
OI10_P7_1D_31A_ADDITIONS = {'docs/audit-engine/regression-campaign/p7_1d_31a_historical_blobs.json', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.31a-Historical-Context-Reconstruction-51039575392.md'}
OI10_P7_1D_32_PREDECESSOR_TREE = 'ac61140a694f72351415ec24e39d6f44d7edde66'
OI10_P7_1D_32_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "fcf0b0a8427f9031f78fe864f2984b8764c581b8",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "90485fbeb0580b59767aa72d7e7b3310a6fce717",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f040f1544228f77ff8de50c7e145f35175b985ef",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "2d7feb03e0dee1fa523f9f0e8b3239448b55fe65"
}
OI10_P7_1D_32_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.32-Class-Runtime-Evidence-Reconciliation-51049667331.md'}
OI10_P7_1D_33_PREDECESSOR_TREE = '8ae72f3515af7fa92f0bbf026d5fa37ba24e2c08'
OI10_P7_1D_33_ORIGINALS = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "306130cb628d0afb66b2c02e6b82c2b632c7b439",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "42ebf78ba1d3f8b1bd8a497f95345c82cd7c7340",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "7846e82bd29f867b4152538b8a0f65559d4af3f1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9a94cc4edaa8a1cd5cfc037db7ec4b96d4cfe56f"
}
OI10_P7_1D_33_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.33-Member-Provenance-Qualification-51056901465.md'}
OI10_P7_1D_34_PREDECESSOR_TREE = '9edd278dc554197ad32b22882aff249fe2b945b8'
OI10_P7_1D_34_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "4c816ed901c912218d2897d76d6669ebe94aeb50",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8b90a788b6593ab8dbbada37021e84ab46263772",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "c84dd0c2c382f00a4bdd2d3236e969d12c4c6ce1",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e08b1d1cc9bdc0bdfd4795b027c19a5010af7276"
}
OI10_P7_1D_34_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.34-Raw-Code-Owner-Qualification-51066688177.md'}
OI10_P7_1D_35_PREDECESSOR_TREE = '9460103f27429da5b4551b21fdee638114d4ac5c'
OI10_P7_1D_35_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "49ee7f068c4c4e3c194c0ff96f8e02d426ea4f73",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f6db0eef8509ed52a16e4157c337b96c3dc2ed83",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "284b41733ac68ca3989b92cc3883f4be592ddb85",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7f13e9c8293086600fe203385f45f48f6a409742"
}
OI10_P7_1D_35_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.35-Selected-Super-Call-Qualification-51071556379.md'}
OI10_P7_1D_36_PREDECESSOR_TREE = '8f3818dcbda9ffa5dd15a2a293c6227dfa7ef346'
OI10_P7_1D_36_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "caff7cb9a3408b1e9fce599dc62a782192b07787",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ea3e79ae2d0181b505b926381171448addd3d693",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "365716c3f0c4cc78f6b9d31722a0b1bd49dfe499",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "6c03722ec1e8aec8a2b61bc10eba6d53c71665bc"
}
OI10_P7_1D_36_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.36-Consolidated-Closure-51075962604.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.36-Consolidated-Closure-51075962604.json'}
OI10_P7_1E_1_PREDECESSOR_TREE = '4ce1286c040f95cfc0d98861f606f6c067d26bb6'
OI10_P7_1E_1_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "6e9e9fded35d0d7e1002b7c9148d680b615115d4",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "8e130b5959b4b1acf6e5dc7e34d7e61d0d508a3c",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "396b4224f9c06c41b50bde40eb6af3d4c6e8bcb8",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "474b1925c4044f12fa4406ccc12ef22195826bb2",
}
OI10_P7_1E_1_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.1-Memory-Result-Ownership-51079753903.md'}
OI10_P7_1E_2_PREDECESSOR_TREE = '5f427d9158eceeaab5bdf19d7b9ebec82129176a'
OI10_P7_1E_2_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "59d2563d6fc744623734e6e13992e84643bb7f20",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "eb672d8b98701c3df0b414cbcb678ef715e60e1b",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "fa260fcc25684f727a200a05caad6000c4a85513",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ebce84c9dc429543d9f59820270c7025527f766b",
}
OI10_P7_1E_2_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.2-LFS-Full-Consumer-51082592951.md'}
OI10_P7_1E_3_PREDECESSOR_TREE = 'f2f2aad752cacc5c26a83f34c55b2baf1ced3ef0'
OI10_P7_1E_3_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "bb7d00ea57189442c5874cbe57aa079573fa67f1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "1885ead5a390b20d00823c116033d3d26fd72ebe",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "7c0bf2c733c968f4fccfce911dee47fb377c99ad",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "d2aeca441abaf7ffcab07058b17dd5c3511f870d",
}
OI10_P7_1E_3_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.3-Exact-Occurrence-Ownership-51098354566.md'}
OI10_P7_1E_4_PREDECESSOR_TREE = 'b74b9b8005f61f97ca4fad69ede86b7d6195016d'
OI10_P7_1E_4_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a811e66aba58e0a512e63217454d3ccf582d2508",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "34884f27155feac3528618fbdb7ee6605d76ebf9",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "2d4380c3f9cc2ac5a626c4575471cf7a7988f19f",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "715faa0df4124c486ea2df01b939cbdfe9ceea96",
}
OI10_P7_1E_4_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.4-Resealed-Correspondence-51110882678.md'}
OI10_P7_1E_5_PREDECESSOR_TREE = 'a7e4a578c8fa7cea89db63a024a2a39d58824aca'
OI10_P7_1E_5_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a79c5ef9275cbed0d1f512b671c6e8581aa75cff",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "76d2efef5f25b466238d7410c6ec56446c1ad221",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "7f533708655bf54108ab9bf74080e57a10e0f01f",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e437fd94134330060a4f9b1fddae1be7f4908138",
}
OI10_P7_1E_5_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.5-Git-Consumption-Recovery-51118246190.md'}
OI10_P7_1E_6_PREDECESSOR_TREE = '591c67cacd624f002680d04c6e0d0a57b1e22340'
OI10_P7_1E_6_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "1a525d05c845014bb29109fcab5be28620b347b9",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "0c1993b04ce551b69350dcc35796b25ae5185a8c",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "cdebb5e4948ca7f18712572017bfedbf49751a24",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e0521621a0a9d855b235de9c63ded8b8aa743d7d",
}
OI10_P7_1E_6_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.6-SciPy-IGraph-Ownership-51125517822.md'}
OI10_P7_1E_7_PREDECESSOR_TREE = 'fa53d61d09cea25a7296b2a1bed5e1272befe6cb'
OI10_P7_1E_7_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "30a92767347281c7b5920f4c4af55382d6a2ea7c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "fcf11e4af9ab363ebef9f6a01680f790afacef2d",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "d95baae9498446da80984975eae81b5bcfa31021",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e1878a09f7f66e243fe564267afedcba8abb2a3c",
}
OI10_P7_1E_7_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.7-Incremental-Rebuild-Oracle-51131070021.md'}
OI10_P7_1E_8_PREDECESSOR_TREE = '1aaebc5fcc43cb78379801c0e4656363b9c83d71'
OI10_P7_1E_8_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "328d3f768fc0431b5ce2b190cf169e19e74a07b1",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ac49960671f5e9a4ba8f18fe831e5c15c626de0a",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "c906cb8d58cdd70d5017a4582075cf07f1e4f3c0",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "77cadc7ab6779f345349847b7f426d95eaad31e4",
}
OI10_P7_1E_8_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.8-RDF-Consumer-Roundtrip-51135401331.md'}
OI10_P7_1E_9_PREDECESSOR_TREE = '7d84d433d8e391fbf1c16380d5e03264eb6a76d8'
OI10_P7_1E_9_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "adaa34ee5ce74ba3c5d82ccf69c8f3191c05b9de",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "5334e5b49396dc45acfb32348f61100dec2cce48",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "1055b19a4697f99c3c336b97deeaa57fc5ed33b6",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "911114d573ea6a18de3abefa67ec587d0986f78e",
}
OI10_P7_1E_9_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.9-Publication-Commit-Boundaries-51139115444.md'}
OI10_P7_1E_10_PREDECESSOR_TREE = '26ca35a2ec2b0b9daefb0252a32db63aa36c24f4'
OI10_P7_1E_10_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "91e8148a9eb3ab41b886ab828bc6e4c6043db879",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "be3c92a30f4867411b73165c8f163c3853886184",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "bfaf563d40eca3b98bde68073c787b8618868c37",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "c02198274108a4e88c95c270bba0714c9809f0f6",
}
OI10_P7_1E_10_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.10-JSON-Reconstruction-51142497502.md'}
OI10_P7_1E_11_PREDECESSOR_TREE = '07106d1491a6bea54b2bae3da611313fbe82e197'
OI10_P7_1E_11_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "ce5dbf90279bf29aed910bcf42012b7ca4caa6f3",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "9f43faeff15f9854a590358a2250ec59282704ae",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "ff1b130b45ac6146109fa50a47b82b3ed765b9a8",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "1beb5d791512da15c1b486bb3061eb410d60899a",
}
OI10_P7_1E_11_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.11-Dynamic-Execution-Cleanup-51148837203.md'}
OI10_P7_1E_12_PREDECESSOR_TREE = '5fcad43fd25626c61ab2c19f0eb1351e75254ac2'
OI10_P7_1E_12_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "97b62afe0d2a02597676838bcb767261946bdadc",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "21d93f2fd5823944ad3e0348b12ecf46eb405245",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "96465a57115aa7f7d07c772f872c5dd88eaf5000",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "ee5f09b4f3dceb7007e556f2abf4b072077a8348",
}
OI10_P7_1E_12_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.12-Authorization-Verification-51375298658.md'}
OI10_P7_1E_13_PREDECESSOR_TREE = '4e700106a0e83c2651530d7da11fc1ee96fdf26f'
OI10_P7_1E_13_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "3dda46c514eee62badbe7c3b5c9f86f398c338e7",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "af809fb46cbd923a6e6fbdc5ef6bd55c4fc30ec3",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "9587f38ca6c2bba84348371c8fea55c752207d15",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "800d30615f09995b1719b140331c8924ced293cb",
}
OI10_P7_1E_13_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.13-Consolidated-Closure-51386616600.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.13-Consolidated-Closure-51386616600.json'}
OI10_P7_1F_1_PREDECESSOR_TREE = '3989d1e478693eac9287c6ca817160b08ec8db66'
OI10_P7_1F_1_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "5cb9ab9709241ef945c503a87324142e25f90ef5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "4e48edab602ad99f4471cb9d9cd98faa4b5af7a4",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "9d4a32420fd3c6aa9f9aba6937cd3155b973dcc1",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "f0a4a705263dfa81a8ba5a634b8ab4252e78a18a",
}
OI10_P7_1F_1_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1f.1-Cross-Stage-Source-Reconciliation-51391670057.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1f.1-Cross-Stage-Source-Reconciliation-51391670057.json'}
OI10_P7_1F_2_PREDECESSOR_TREE = 'e5a40c16bdbd153b64adfb5fedfca3b8f3823759'
OI10_P7_1F_2_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "635af5c997dfa7c395fd519397f6ff65b292625e",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "6795525ab30441729af690707ca0f96dcd3facfc",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "8604394d58543e65f87e78b7f90201520164d722",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "377171e8a118a2e1d032ab08ea4480e90187d3be",
}
OI10_P7_1F_2_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1f.2-Responsibility-Contract-Residual-Reconciliation-51396035121.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1f.2-Responsibility-Contract-Residual-Reconciliation-51396035121.json'}
OI10_P7_1F_3_PREDECESSOR_TREE = 'c0d43fe828fdcf2ea72c7a8707c1af3f4b2f7fda'
OI10_P7_1F_3_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "07f40aa37811d44552929aea7e47451ab4fc25c8",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "f2c461bfe63752d438ecacd1b5ceae6f7419e10b",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "8d1d960851b19edccb385e5ab4004cf941a34c0b",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "07bdd06d5eb05cbf4c1619b71ec9cf908283add7",
}
OI10_P7_1F_3_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1f.3-Consolidated-P7.1-Closure-51399611519.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1f.3-Consolidated-P7.1-Closure-51399611519.json'}
AE46_LINEAGE_PREDECESSOR_TREE = 'e80873ccc55a832d70bee953b2d73b5227e77591'
AE46_LINEAGE_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "fe248fda0896d488c30de2a3eba7183d454d88ad",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "7d6969fbe5ce6f2bcd05c3d64ed58bc24527c440",
}
AE46_LINEAGE_ADDITIONS = {'docs/audit-engine/AE-46-Milestone-Lineage.md'}
OI10_P7_2_1_PREDECESSOR_TREE = 'edb102cb3a84346b6d9695bf76846cf9d8fd42b5'
OI10_P7_2_1_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "94b3d2517ceafbf3a4c78bc4751268cb2068eeb5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "c4a0c07097b6efd3e720644be8c75384351740eb",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "78dac5e8393cfb82c92633a39495acded95693af",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "4f07ad56b6a2c9d2dfedf75630eda233eefeaad8",
    "docs/audit-engine/AE-46-Milestone-Lineage.md": "a8df30ec92f7ccd7bef25f387992853a484d534a",
}
OI10_P7_2_1_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.1-Versioned-Snapshot-Contract-51402592798.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.1-Versioned-Snapshot-Contract-51402592798.json'}
OI10_P7_2_2_PREDECESSOR_TREE = 'a9fde388437ad196a9f60423c87300ec66246aa4'
OI10_P7_2_2_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "a17edac54108b5d5db98d0b00a1bb505d77fec61",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "e88620022b2f633cd3db54184aa359a336c942b9",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "57345cc9e6a7489074d2265ccbace1a7401737a8",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "de87a371088aeedb3be791c55f4874d54c31a22b",
    "docs/audit-engine/AE-46-Milestone-Lineage.md": "36a2e7f8e35d2dc087436f6c1a0cc9c12e1fc344",
}
OI10_P7_2_2_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.2-Representation-Ownership-Qualification-51406859468.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.2-Representation-Ownership-Qualification-51406859468.json'}
OI10_P7_2_3_PREDECESSOR_TREE = '6228649c843b075bb5ed10ff69d0618e0d67af6a'
OI10_P7_2_3_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "72ec6eaa8dd1b90d781e69203bcaadb1f4ee779c",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "cb4018c32fef7aa66963dc7085e86fe15475e10b",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "ff31f0eca9245cdb7135bd66d0a5bda3916dba97",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "1e187787052536cb6d6b08b87798030964717961",
    "docs/audit-engine/AE-46-Milestone-Lineage.md": "d8d47901d55ad17be5f6d3bf29b57b3fe48efe0b",
}
OI10_P7_2_3_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.3-Design-Disposition-51410413739.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.3-Design-Disposition-51410413739.json'}
OI10_P7_2_4_PREDECESSOR_TREE = 'd6ebb881fcfc5be859368d0842ea1a6a7e3c5763'
OI10_P7_2_4_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "dca678f5596cb85ada030d7f72185bc102c298f9",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "ecfc8282c21f1f0dd7cfcbb9d68acccc84ec763f",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "3dfd9618b2a0380be4d2a2fc1d31d3bfcfe67013",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "e46ef6cdba3c4ba6347656489d81ee6693ffd539",
    "docs/audit-engine/AE-46-Milestone-Lineage.md": "1a1a3f59791e010ac8ef8c7e9b78b7b87d8bde19",
}
OI10_P7_2_4_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.4-Controlled-Capture-Prototype-51515610496.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.4-Controlled-Capture-Prototype-51515610496.json'}
OI10_P7_2_5_PREDECESSOR_TREE = '3eb215db0864d171c1170dc786b40de18c436830'
OI10_P7_2_5_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "16cffd83341c47bd7537abc2cfbf92dd2e7215d2",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "3e85f7ebffd9225c069b9300e9c85b0af73bf95d",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "c696a88092e1d94cc3288ea20f92b1c50b112486",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "4cf321ec951572a2032366f3285e928ce857a3a8",
    "docs/audit-engine/AE-46-Milestone-Lineage.md": "6e69d60e37a35f86be8279256aedc27068235d33",
}
OI10_P7_2_5_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.5-Version-Bound-Adapter-Qualification-51517610966.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.5-Version-Bound-Adapter-Qualification-51517610966.json'}
OI10_P7_3_1_PREDECESSOR_TREE = 'cfc2ee12602e087b6cbca0c96338f0dc70862016'
OI10_P7_3_1_ORIGINALS = {
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md": "f1e4601481a12acadcd7853dd59949c3a44938d5",
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md": "7e71481d0617ef4cf6ed203fa05eca792fbc3e86",
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": "b5fe5e5946bfeb061b5f626ded06d0ef352dac82",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": "053d738e817b3b64ceecbce09a6f2794d268494e",
    "docs/audit-engine/AE-46-Milestone-Lineage.md": "70f292fcb34aa747cafec7d90b5461b9cc873870",
}
OI10_P7_3_1_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2-Consolidated-Bounded-Closure-51519849838.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2-Consolidated-Bounded-Closure-51519849838.json', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.1-Pilot-Specification-51519849838.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.1-Pilot-Specification-51519849838.json'}
OI10_P7_3_2_PREDECESSOR_TREE = '95d5533125e5781db28e5a7ec63f5a9c775b981e'
OI10_P7_3_2_ORIGINALS = {
    'docs/audit-engine/AE-46-Milestone-Lineage.md': 'a7942d89eab6a55b57bdf25df4a04383a097cba2',
    'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '17f001df5d44aee743bfac6d986fb49a67f9c924',
    'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'bdd4d04e47f7550cb9871ec2464b5b8094f7b895',
    'tests/structural_organization/test_f1_packaging_baseline.py': '62070c980766ea35011a8696444fcc65e9e5e41c',
    'tests/structural_organization/test_f2b3_packaging_integrity.py': 'de763da8d2006c3b344f1d33a177eacf01b8c59a',
    'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '733d4ecf2ac1e261089be830942d3c6f32479b9b',
    'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '5d682bf6f44b48db8426886cdbd295b332102523',
}
OI10_P7_3_2_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.2-Additive-Snapshot-51545653873.json', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.2-Additive-Snapshot-51545653873.md', 'graph_engine/model/versioned_snapshot.py'}
OI10_P7_3_3_PREDECESSOR_TREE = '95d77ead25a39cf88b33573e5e72193d33bc8a1d'
OI10_P7_3_3_ORIGINALS = {
    'docs/audit-engine/AE-46-Milestone-Lineage.md': 'b5152632bc2c120b6839d378a008f6ad31d7a201',
    'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '138a9c7dd51e266490bebae8496f1cd1d1e4f65a',
    'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '32c1cecad9f5b076978f55a53fece10779c0de0e',
    'tests/structural_organization/test_f1_packaging_baseline.py': '6152524be6a98e92dd011ebe7898a0b76fa9d691',
    'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'aa0070e9688a5d93ffbcecfe4e486ed1a04ce6d0',
    'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '62cc7fe0e3866fce5d38d03ef8d1c6b50651226f',
    'tests/structural_organization/test_oi10_r4c3p6f3a_packaging_contract.py': '43927a90d5486e88a98b40e615c67845997cf933',
}
OI10_P7_3_3_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.2a-P7.3.3-Qualification-51557230009.json', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.2a-P7.3.3-Qualification-51557230009.md'}
OI10_P7_3_4_PREDECESSOR_TREE = '5a290202fca0dfc847f87fc4eb8520a6560f70d9'
OI10_P7_3_4_ORIGINALS = {
    'docs/audit-engine/AE-46-Milestone-Lineage.md': 'f9da34c4508e51b0a2197f46aed04713f63114d9',
    'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '488dce33e4975f68c14e76b0f91322bfb4c8b744',
    'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'a7aef3ca01f156dd8c33f74d6707e482cfc7e7d1',
    'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '3be0d479ae151f3ad4e3047da6b75973cd03918c',
    'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '7290c352a07c7637f447af3f9932ca5ace88fd52',
}
OI10_P7_3_4_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.4-Bounded-Pilot-Disposition-51561010591.json', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.4-Bounded-Pilot-Disposition-51561010591.md'}
OI10_P7_4_1_PREDECESSOR_TREE = 'd92d15821d22efeb34114621073634332789d94e'
OI10_P7_4_1_ORIGINALS = {'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '17deebb323bf5fc2cc6336c30bdb4ee8d4d2ed2c', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '603ab4e9ea721d8270b16185ed9d6e733fcc0d38', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '2e5721a72e16fc07df50dc3cb516ea4ec6fa0353', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '59a41948342a295d1a6454f3e40e65233cd4bd65', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'b34f0a19fc70d11ccf61276062fae9ddb7f6d916'}
OI10_P7_4_1_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.1-Explicit-Consumer-Route-Specification-51563842312.json', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.1-Explicit-Consumer-Route-Specification-51563842312.md'}
OI10_P7_4_2_PREDECESSOR_TREE = '9ced54bb64ebbcd5a5cbf6c54acf56d250d06d86'
OI10_P7_4_2_ORIGINALS = {'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': 'dc16bd14e934324b40dbdf6e88c73b78a22bc750', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '919e53b19368a92641aefd688a949be69a9950ef', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '26502ac7a0f3f559ab3b274dfb4ae3845478956b', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '7dafca8e9c2804fe83eaa898b99d89bf134eccaf', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'd9fa7cace492093cde44e512128b6c04a499f411'}
OI10_P7_4_2_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.2-Detached-Consumer-Prototype-51573280644.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.2-Detached-Consumer-Prototype-51573280644.json'}
OI10_P7_4_3_PREDECESSOR_TREE = '4e28b9818b6f3a174bc302f30e285d3fd84ce011'
OI10_P7_4_3_ORIGINALS = {'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '9438157b4bccaec398a735576c5319c892734beb', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '0c0c60411802a51867072b6eef15ab31323e5ba1', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '1e7fbfdc604774b8d20939da3180374034b52d15', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '2053ab0fd912736537bed4e71f8c50ad83d71782', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'bcce9753f1412e7f1e0123766e1fbd3624718f03'}
OI10_P7_4_3_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.3-Independent-Detached-Qualification-51583719670.md', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.3-Independent-Detached-Qualification-51583719670.json'}
OI10_P7_4_4_PREDECESSOR_TREE = '9e2f9bdb8fb17cac2cbf4221b3692abc3fa706e2'
OI10_P7_4_4_ORIGINALS = {'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '478ced3a5ca03f36373ac6f947571dd048fe8b59', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'f7bc0b9d71cb837977a7682a82c88baf8a0081c7', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '66729448b213ab008fffb06fd9a98ea8c506ebde', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'ace8c68e371f78941fa46aa0628eea0ddd2d27bd', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '594a1a871fa17bf021c853f69ae77a77490a9e36'}
OI10_P7_4_4_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.4-Bounded-Detached-Disposition-51586845485.json', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.4-Bounded-Detached-Disposition-51586845485.md'}
OI10_P7_C_PREDECESSOR_TREE = 'b14b3b24dc1ed6fb15aa20eb2d79e1b0dda5280a'
OI10_P7_C_ORIGINALS = {'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '848768dce767297d28ebf63293441c48f492a508', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '2bc696e28151382d2beda198ccdfda6747677128', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '89b5f49230a5e66aeae355ffc0eb599572b01395', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '998578312f8c708e5b57dcf647cc746cbb5418cd', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'f0c6542ed4da2e676c972153b4a07d3c64ba4d1f'}
OI10_P7_C_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7-Consolidated-Closure-and-P8-Entry-Assessment-51591363578.json', 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7-Consolidated-Closure-and-P8-Entry-Assessment-51591363578.md'}
P8_0_PREDECESSOR_TREE = '7801debada04445356a5de08ff839e4823324899'
P8_0_ORIGINALS = {'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '772d4e6a8023de3d7df159c6f7cdc6839a0ec027', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'b0375c6ee1aa734a78ebc7ab9c386cbdcf513174', 'docs/audit-engine/AE-46-Milestone-Lineage.md': 'a2e87c66271ce045f9b3f5a45dd6e7a4acf2a743', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'c8c8a7c94ac9b9727496c30c851a64fbc57e91ee', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '8016e63d6bda13d06625619bf4abda6e96f0be7b'}
P8_0_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P8.0-Read-Only-Architecture-Baseline-51593606464.json', 'docs/audit-engine/AE-46-S1.21-P8.0-Read-Only-Architecture-Baseline-51593606464.md'}
P8_1_PREDECESSOR_TREE = 'a6bab2fe926f772fdaf2085b81e069a62f3c0d13'
P8_1_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '3f73639aeb6c3cd2f31ac25a01b1ca12f2729e12', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '4562887c0dc6f1f6fb33d70ab2bc2368a360c5ef', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '04c3eae2aa49c6353367263b4ac5bed2a353ad4c', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '8c20c8450c0dce25ff10dd07c2374480d867e252', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '38bbc57c87a2f3932aba7d8db47e4709bcd0815e'}
P8_1_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P8.1-Public-Consumer-Boundary-Qualification-51602244144.json', 'docs/audit-engine/AE-46-S1.21-P8.1-Public-Consumer-Boundary-Qualification-51602244144.md'}
P8_1A_PREDECESSOR_TREE = 'dbeff87d4964c494b34f064c3e350cb6a4bb0063'
P8_1A_ORIGINALS = {'tests/structural_organization/test_oi10_p7_1a_constructor_census.py':'709eeeaa7183fd31013f4c73d8d6731ce7893a20','tests/structural_organization/test_f2b6_cumulative_extraction_gate.py':'346db054783ac83ba09eb7d0b7e5cf5aeab94dec','docs/audit-engine/AE-46-Milestone-Lineage.md':'41a756b468fa3b31d3df292664d15f85e68bba51','docs/audit-engine/AE-46-Structural-Organization-Roadmap.md':'dd8b65ce09cdbcf1d4d17919f24c0a020b921dfe','docs/audit-engine/AE-46-Operational-Improvement-Backlog.md':'0dae7511c1887f82a5b1b0235609fae6256db9f4'}
P8_1A_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P8.1a-Historical-Consumer-Reconstruction-Correction-51911071479.json', 'docs/audit-engine/AE-46-S1.21-P8.1a-Historical-Consumer-Reconstruction-Correction-51911071479.md', 'docs/audit-engine/AE-46-S1.21-P8.2-Optional-Backend-Integration-Entry-Assessment.md'}
P8_1_OMISSION_TREE = 'b3dda33ab728c7c80265803ca8d2d4e0ea5c7391'
P8_2A_PREDECESSOR_TREE = 'd6e36ca516a0cc460c0ff9fd69efe8308b2f04bb'
P8_2A_ORIGINALS = {"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py":"22b0a9699b89568b1812d2f84d765132ec045e37","docs/audit-engine/AE-46-Milestone-Lineage.md":"19343c4692b2a35a9dbfcf5a54e47d3956babb96","docs/audit-engine/AE-46-Operational-Improvement-Backlog.md":"912c6dba6ee1787815ee845fffef31025ec8a284","docs/audit-engine/AE-46-Structural-Organization-Roadmap.md":"7d3b2d3a519e785d411eea7acb1fbd6cd29307b7"}
P8_2A_ADDITIONS = {"docs/audit-engine/AE-46-S1.21-P8.2a-Current-Source-Bridge-and-Qualification-51921929705.json", "docs/audit-engine/AE-46-S1.21-P8.2a-Current-Source-Bridge-and-Qualification-51921929705.md"}
P8_2A_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P8.2a-Current-Source-Bridge-and-Qualification-51921929705.json'
P8_2A_MANIFEST_BLOB = 'a24ccef6a20b0f877fff0903bdf3f37faa23b62a'
P8_2B_PREDECESSOR_TREE = '7be3dcae8dfeac03ac4bc194896d5d302e3ae98b'
P8_2B_ORIGINALS = {"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py":"ac755759184a0b13ef5517ee6dc7c72ad8511e96","docs/audit-engine/AE-46-Milestone-Lineage.md":"a3d2043bbd2a2feb31b2aa43c7e39f846f94724e","docs/audit-engine/AE-46-Operational-Improvement-Backlog.md":"6720b1077b56e59013760a91f084944b5b36b30a","docs/audit-engine/AE-46-Structural-Organization-Roadmap.md":"4a4ccd5d3e00a94d917ac8a5f00899062916cffb"}
P8_2B_ADDITIONS = {"tests/structural_organization/test_p8_2b_live_optional_public_service.py", "tools/run_p8_2b_public_native_campaign.py", ".github/workflows/p8_2b_optional_public_native.yml", "docs/audit-engine/AE-46-S1.21-P8.2b-Live-Optional-Public-Consumer-Qualification-51928921715.json", "docs/audit-engine/AE-46-S1.21-P8.2b-Live-Optional-Public-Consumer-Qualification-51928921715.md"}
P8_2B_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P8.2b-Live-Optional-Public-Consumer-Qualification-51928921715.json'
P8_2B_MANIFEST_BLOB = '6aab0e7186aa4be83e5867aa768314dee5d75472'
P8_2B1_PREDECESSOR_TREE = '6f9cb55523610e61efb6e796fedef368802ee3bc'
P8_2B1_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'b7b42bf9aa5d1b1e861658fd636b3594b8c46b32', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '3e7cdd6b7fdc78afa8a3ebbd01c65de3559558cd', 'tests/structural_organization/test_oi09_r4_3b_regression_scope.py': 'de4cb040fb9a85b5a3144e2525699d42bf01659f', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '9944477eaa2eaf1ee43805a5eaefcbbc014b354b', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'a614803c26d2558bb5a2bc95c62cf1dde05a7be1', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'd1db9cb09488771d463de0d4c97c22882a87b254'}
P8_2B1_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P8.2b.1-Historical-Inventory-Reconciliation-51934480050.json', 'docs/audit-engine/AE-46-S1.21-P8.2b.1-Historical-Inventory-Reconciliation-51934480050.md'}
P8_2B1_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P8.2b.1-Historical-Inventory-Reconciliation-51934480050.json'
P8_2B1_MANIFEST_BLOB = 'f5e71a84fa3cb61ef3366e2106a92c7aefbca4e4'
P8_2B1_PYTHON_ADDITIONS = {'tests/structural_organization/test_p8_2b_live_optional_public_service.py': 'c2de39056eb2718142ee07ef8c2a52d333ab9b38', 'tools/run_p8_2b_public_native_campaign.py': 'a731b801ba1c4315b317e188709c0fd62b80f286'}
P8_2C_PREDECESSOR_TREE = '0e1660d89fffdccda78c399d804fdbb0f13be6cc'
P8_2C_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'cdcea77d56351b06b52825a7825ad114bf039f8b', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': 'd0276f1ec0f1609f1d3c6c42ce171a8173434b64', 'tests/structural_organization/test_oi09_r4_3b_regression_scope.py': 'ae642f55897c0188ae604f7fab364d7291705c85', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '0820642651c95ab1de8d3a2e47c02a507c86ae0d', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'a1e9b7c105bfe6f49bfc082e88060958eecc9316', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'd8e900b88b3fef0d28cf4334fabbc4ff6f4a8fe0'}
P8_2C_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P8.2c-Live-Isolated-SNAP-Public-Consumer-51937848376.json', 'docs/audit-engine/AE-46-S1.21-P8.2c-Live-Isolated-SNAP-Public-Consumer-51937848376.md', '.github/workflows/p8_2c_snap_public_worker.yml', 'tests/structural_organization/test_p8_2c_live_snap_public_service.py', 'tools/run_p8_2c_snap_public_campaign.py'}
P8_2C_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P8.2c-Live-Isolated-SNAP-Public-Consumer-51937848376.json'
P8_2C_MANIFEST_BLOB = '82c31d65e2569e6d8b46ce2b46a8c78bfa3d5731'
P8_2C_PYTHON_ADDITIONS = {'tests/structural_organization/test_p8_2c_live_snap_public_service.py': '5d68bae904badd126a0553a1ccd8e1e382a7571a', 'tools/run_p8_2c_snap_public_campaign.py': '8b334ef88ee921aec6ad14ce62f19a4275cbe66d'}
P8_3_PREDECESSOR_TREE = 'a006972749c64e45b0c4b4597e2eddb924164be5'
P8_3_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '716c81341cac4dcf2360dec00d908debc87fa3ee', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '6a2a96ab2c7f0e74cde1165f4965ea40b25ec794', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '7a01a743255c9d5735220a10ce83a6b4f3c254c8', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'dba1638b48999977a9fe30d929bd9293aa5c9571', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'd967bbc04e2b8ff09804232d6bb368e7daff443c'}
P8_3_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P8.3-Independent-Consumer-and-Architectural-Neutrality-51940632010.md', 'tests/fixtures/graph_engine/independent_consumer.py', 'docs/audit-engine/AE-46-S1.21-P8.3-Independent-Consumer-and-Architectural-Neutrality-51940632010.json'}
P8_3_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P8.3-Independent-Consumer-and-Architectural-Neutrality-51940632010.json'
P8_3_MANIFEST_BLOB = '3588c095b1f6b3810c63a29f729be878f50fe087'
P8_3_FIXTURE = 'tests/fixtures/graph_engine/independent_consumer.py'
P8_3_FIXTURE_BLOB = 'd4875e248a197a1b13baa8f8f5beeaa716fb8e85'
P8_3A_PREDECESSOR_TREE = '60991ddf6bbd34990a58683ae88557244f6ec70f'
P8_3A_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'cb4418e871524cde810e855821aece13b5b4cdad', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '2f101c48bfee1841061455f61938906a41058061', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'a852766682c0df2180ccb2262f34e11075f0ba35', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'bc447bb152dd41827d7f126f8fb297a13a28536d'}
P8_3A_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P8.3a-Runtime-Import-Provenance-Correction-51942892221.json', 'docs/audit-engine/AE-46-S1.21-P8.3a-Runtime-Import-Provenance-Correction-51942892221.md'}
P8_3A_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P8.3a-Runtime-Import-Provenance-Correction-51942892221.json'
P8_3A_MANIFEST_BLOB = 'c0204e45674604e87dd7f2633248781aaf31a01f'
P8_4_PREDECESSOR_TREE = '653d5abd8151e4e2f49ca8db59bb988b382b7e11'
P8_4_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '19bfb4d8fb3935a2bf497df871d362a8680514f2', 'docs/audit-engine/AE-46-Milestone-Lineage.md': 'd26091df7b36741c2a81a9f950de5b77a4b55ebd', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '24c165ce353e3501398e7ba6c3f40606a883a2d2', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'd9c615d8766519765824a931bc078ee5c632b973'}
P8_4_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P8.4-Bounded-Consolidation-and-Closure-Assessment-51950817004.json', 'docs/audit-engine/AE-46-S1.21-P8.4-Bounded-Consolidation-and-Closure-Assessment-51950817004.md'}
P8_4_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P8.4-Bounded-Consolidation-and-Closure-Assessment-51950817004.json'
P8_4_MANIFEST_BLOB = 'c5b3e7b991279548cf12ad4dfbd067d994d0c7a3'
P9_1_PREDECESSOR_TREE = 'f7172e24099b999f1c0c6742ff3e43b658e58469'
P9_1_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '930d4ba2654d28b82eccb329f10e78479bb78863', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '560b83e1d6e9b1f67c8884240a920b6e78ac0df7', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '3611dbe50c8de581786664a5f4369a978e79477d', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '5513f63f6ec7b292dd103b5af787992411b5edd7'}
P9_1_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P9.1-Stabilized-Baseline-Entry-and-Compatibility-Census-51954096303.json', 'docs/audit-engine/AE-46-S1.21-P9.1-Stabilized-Baseline-Entry-and-Compatibility-Census-51954096303.md'}
P9_1_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P9.1-Stabilized-Baseline-Entry-and-Compatibility-Census-51954096303.json'
P9_1_MANIFEST_BLOB = 'ccc9b53e9ee28d59461801d28e90661dac848aca'
P9_2_PREDECESSOR_TREE = '2670f1b2a84039dfee931376f97552c88553a811'
P9_2_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '0e3f00c924c595a33d1fdba6920525f4706a64fb', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'e48daa5e88893feebb2c287108f65e113d01e093', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '8751bd9359fea4fe98ed4f805f78cfcd33c4e7eb', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '850860c5e4ac0d39a8920288799d1064eeed3f2d'}
P9_2_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P9.2-Tracked-Bytecode-Hygiene-and-Compatibility-Retention-51956212684.json', 'docs/audit-engine/AE-46-S1.21-P9.2-Tracked-Bytecode-Hygiene-and-Compatibility-Retention-51956212684.md'}
P9_2_REMOVED = {'audit_engine/semantic_audit/ae02/__pycache__/__init__.cpython-313.pyc': '32ef896f096706f3335168c3d36c189cf16b43ab', 'audit_engine/semantic_audit/ae02/__pycache__/coverage.cpython-313.pyc': '7260884ba75939aad3a1b28abc4744d38e07005a', 'audit_engine/semantic_audit/ae02/__pycache__/delta.cpython-313.pyc': 'a32bd34e1a66554d0cbf825cdf2f5d0e2014208d', 'audit_engine/semantic_audit/ae02/__pycache__/lifecycle.cpython-313.pyc': 'e330fff92e5c26adf891a43b169aa8748a627b9a', 'audit_engine/semantic_audit/ae02/__pycache__/snapshots.cpython-313.pyc': '803763adcf66e86a207862a50531ba23fa929695', 'core/__pycache__/citation_syntax.cpython-313.pyc': '67c6f9141db230f069aca07bd58b346a8eeda46a', 'tests/__pycache__/test_citation_syntax_continuation.cpython-313.pyc': '27b69f56a5e4edabdef92f326e4aa94caa576555'}
P9_2_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P9.2-Tracked-Bytecode-Hygiene-and-Compatibility-Retention-51956212684.json'
P9_2_MANIFEST_BLOB = '8ecf84c021913361424d9a1cff3992bffe8ee4b1'
P9_2A_FAILED_TREE = 'a2e3ab9b9b17b24c1986658b120acbd6b0743de7'
P9_2A_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '8c63a4b3fa8e13ec076da667df79a65006f96084', 'tests/structural_organization/test_f2k6c3_consumer_conformance.py': 'b2191e648c2c365d28543ae40b5780be05dd30f4', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': 'e1c595f94c7510f5acc00a329ecca9d3eda2c91b', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '2b926e37d3ae7050f79e4c16a3cdc85e2bf78837', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '20046946b503490c4bf6ff8e38de09f350e5b7d8', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'd981b66f66164fb79574261d034a1335c56449ec'}
P9_2A_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P9.2a-Historical-Consumer-and-Evidence-Reconciliation-51960642211.md', 'docs/audit-engine/AE-46-S1.21-P9.2a-Historical-Consumer-and-Evidence-Reconciliation-51960642211.json'}
P9_2A_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P9.2a-Historical-Consumer-and-Evidence-Reconciliation-51960642211.json'
P9_2A_MANIFEST_BLOB = '224c525c544f117665a83b7bfd2ba03bcbb3eb32'
P9_2A_CONSUMER = 'tests/structural_organization/test_f2k6c3_consumer_conformance.py'
P9_2A_OI10 = 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py'
P9_3_PREDECESSOR_TREE = '5d5919ac9c98683bdbc30ac46dc4eec53b1c21c1'
P9_3_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'cdb08b7c81a6c23822f5a8b91f64827f7840643b', 'docs/audit-engine/AE-46-Milestone-Lineage.md': 'e9872f7175940dc5c1d09b1f5764d12735065ce0', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '839531b705ae89f3df61dbe3fc1b7f2fbcf7d21d', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '0ee0d923a4882843dd0e63429b728f77b7f01aec'}
P9_3_ADDITIONS = {'docs/audit-engine/AE-46-S1.21-P9.3-Final-Structural-Organization-Assessment-51963806548.json', 'docs/audit-engine/AE-46-S1.21-P9.3-Final-Structural-Organization-Assessment-51963806548.md'}
P9_3_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P9.3-Final-Structural-Organization-Assessment-51963806548.json'
P9_3_MANIFEST_BLOB = '099caccee8b44a96116196afc2a81c8e8386081a'
P9_3_GATES = ['exact_predecessor_and_source_identity', 'source_bound_accepted_receipts', 'current_engine_population_and_import_boundary', 'compatibility_and_packaging_retention', 'backend_route_claims_bounded', 'residuals_and_authority_retained']
P10_0_PREDECESSOR_TREE = 'c6021524577e72e7ab0a7ff1c4a028d558448c37'
P10_0_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '300ea437b26fdca7efdf56f2597821c7357208eb', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '7bc6e2974d46ace4cf427f482c3ed3e2bc5caeee', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'c8f47e6fd9763c3f4afbc50be10d77a9cdb2706b', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'bb380c26fd9523ba26c32cf2000f57ad45fe99e7'}
P10_0_ADDITIONS = {'docs/audit-engine/AE-46-S1.22-P10.0-P9-Acceptance-and-Residual-Migration-Qualification-51979738952.md', 'docs/audit-engine/AE-46-S1.22-P10.0-P9-Acceptance-and-Residual-Migration-Qualification-51979738952.json'}
P10_0_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.0-P9-Acceptance-and-Residual-Migration-Qualification-51979738952.json'
P10_0_MANIFEST_BLOB = 'f44e377b8b6b5e73d2ceee15a8b674b71f1b1134'
P10_1_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'd38d7ecc3fbd2574877e9d270b1a1e30b8e0abc4', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '9ba4f2617076523882be2ad1a4fd4c3d51611f4a', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '46595fcb1937e2e840076e66b8969d7f2aceb367', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'ec640522bcc1e81a1ea2ff9f9d2ae6718f544550'}
P10_1_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.1-Consumer-Ownership-and-Ordered-Occurrences-51982290149.json'
P10_1_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.1-Consumer-Ownership-and-Ordered-Occurrences-51982290149.md'
P10_1_ADDITIONS = {P10_1_MANIFEST, P10_1_REPORT}
P10_1_BLOB = '9ae3d00ffafaa066ff481ec18c220dd2f5799250'
P10_1A_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'e74d2e1309fe613c42b6a29fa40cfe1a4f00fd92', 'docs/audit-engine/AE-46-Milestone-Lineage.md': 'e746622ae1c83722e7b53529590bf79c9fd898e7', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '29b64a1a99bd29b30524875ede0160c6276da6be', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '6369e82beae881ccd4d8fd1d4f863087a4f68df1'}
P10_1A_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.1a-Ordered-Source-Guards-51983927218.json'
P10_1A_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.1a-Ordered-Source-Guards-51983927218.md'
P10_1A_ADDITIONS = {P10_1A_MANIFEST, P10_1A_REPORT}
P10_1A_BLOB = 'ec40a68d14084f5887079ca3bd9a3243b1660447'
P10_1B_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'cff1bd127e37590b54c8ae93f5bc71461c2b1535', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '05b5873a03e3e310dccc8245ead554c19ef9b92c', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'b7b0d02ae2c89d7f6f6d39c6613e41bf925a6d56', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '46bf26cd33249e8ea59cde150f7b1badee5a9fd7'}
P10_1B_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.1b-Version-Bound-Publication-51986097872.json'
P10_1B_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.1b-Version-Bound-Publication-51986097872.md'
P10_1B_ADDITIONS = {P10_1B_MANIFEST, P10_1B_REPORT}
P10_1B_BLOB = '48779cfa944171026033ca078624ee8153317289'
P10_1C_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '48f375a276744fcef170ebf294f394ad5367035a', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '9e0f8b2b2d7f4241dbe248bbea4f72e23cf0a04f', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '16f5acd5fb8c0975a3d8406c1b10f5470b3463cb', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'da13dad622691200b32734f8e1e844c68f528b6f'}
P10_1C_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.1c-Writer-Coverage-and-Retry-Recovery-51989213167.json'
P10_1C_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.1c-Writer-Coverage-and-Retry-Recovery-51989213167.md'
P10_1C_ADDITIONS = {P10_1C_MANIFEST, P10_1C_REPORT}
P10_1C_BLOB = 'a8aa39988a20cb554e456bc32e4e57b930d7cd91'
P10_1D_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '2c6d0d0b22a7a809a545d82b435060ccf99f8eb3', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '876a37b99f965f2b7a12aadde4820e758d527968', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '26a3bce5768ce65af684af0155cdee36261355d9', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '405281dc54766e15cc08562d561cbd24eed65c45'}
P10_1D_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.1d-Exclusive-Writer-and-Receipts-51990448657.json'
P10_1D_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.1d-Exclusive-Writer-and-Receipts-51990448657.md'
P10_1D_ADDITIONS = {P10_1D_MANIFEST, P10_1D_REPORT}
P10_1D_BLOB = '1c098e0df6173ff219bffcf25c9a95b2a03c5f94'
P10_1E_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '20d3ddb1be9300270abf607e3f065c977496b674', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '535070d1d7d77cbeb811d9e4d8bf13336f786fe5', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '706490ef00a52c48ea9eed5709e83bba71338fbc', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'd1dec6869c1c339c5093792b27290ae48f584f13'}
P10_1E_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.1e-Writer-Lifetime-and-Retention-51991850169.json'
P10_1E_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.1e-Writer-Lifetime-and-Retention-51991850169.md'
P10_1E_ADDITIONS = {P10_1E_MANIFEST, P10_1E_REPORT}
P10_1E_BLOB = '7444805d4280a85b5b33ec1667b1560534ed60c9'
P10_1F_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'cf4ad25c8f77952cced33a0a807627e9f45f9f6c', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '2de2dcc9d7686d35a12eee889727702aa252555a', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'af82f749efe5b545e2c0797e172d4deb6f472fef', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'ebc6e1cc691bf2b498a4f07a5eed5ccfc130a503'}
P10_1F_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.1f-Cancellation-and-Sequence-Gaps-51993291094.json'
P10_1F_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.1f-Cancellation-and-Sequence-Gaps-51993291094.md'
P10_1F_ADDITIONS = {P10_1F_MANIFEST, P10_1F_REPORT}
P10_1F_BLOB = '5e1791d7b796345eb23647a6eb60ccc7d387a4da'
P10_1G_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'cd5376a4176a7e08688f4490c19188110e0d72f3', 'docs/audit-engine/AE-46-Milestone-Lineage.md': 'a93ea372f6b335acac1fb7067e89587e3b6998f2', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'fc341f2751bddff37428e35cf3a514294861cb64', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '338b853f295208cd5840480326af581d76b92f1c'}
P10_1G_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.1g-Reference-Consolidation-and-C03-Entry-51995091482.json'
P10_1G_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.1g-Reference-Consolidation-and-C03-Entry-51995091482.md'
P10_1G_ADDITIONS = {P10_1G_MANIFEST, P10_1G_REPORT}
P10_1G_BLOB = '1d7d2a733889592441a2af65edeab22641e49655'
P10_2_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '7790f5421fa0a6d320c61fb450ac291556ab510e', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '35fd5f8b6d60da5a7e7c3b6c716ff878062fd480', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '7c2ca568c5fea6977886d5424f3d2aac0bcabb84', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'b73451ef25735cf28a513a7d8bebd4c7f3d301a2'}
P10_2_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.2-Native-Occurrence-Projection-51997076204.json'
P10_2_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.2-Native-Occurrence-Projection-51997076204.md'
P10_2_ADDITIONS = {P10_2_MANIFEST, P10_2_REPORT}
P10_2_BLOB = '9d43aa98cfe57cfc4bf3e59b533ae68c1aa32c05'
P10_2A_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '2356588abae4033e98445f33cff13787896898df', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '28ea24560d0b0fd64eb3f9d2f1a7772a687f7aa0', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '3d8986fae23c07e2717a6056c99790926f880971', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '5ade2f063754732e0cd055befac69efa01857bf4'}
P10_2A_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.2a-Typed-Order-and-Completeness-51999069762.json'
P10_2A_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.2a-Typed-Order-and-Completeness-51999069762.md'
P10_2A_ADDITIONS = {P10_2A_MANIFEST, P10_2A_REPORT}
P10_2A_BLOB = '790feb1500fee8f27d3f7397cf40e0abe91d4956'
P10_2B_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '983f01f8db782ffc23a6d638bae5524eee09d6eb', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '26232f42b786b3b8aebd0c1e2a5285ba509139cd', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '6dde3dc1f113ee9bd2c0424503c28fb8c03b0310', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'fa58ca5c31310c38aa4174999c6050c2488f15db'}
P10_2B_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.2b-Directional-Projection-52043584743.json'
P10_2B_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.2b-Directional-Projection-52043584743.md'
P10_2B_ADDITIONS = {P10_2B_MANIFEST, P10_2B_REPORT}
P10_2B_BLOB = '19b08915f74bba663ac7ce49fe599ffd6295b66c'
P10_2C_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'b27fc3aaaef382987ad1f45fadec01f7a38d8237', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '88d61c25361833efc60253c0f9bfe83d6cbf736b', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'a2248a7115a467388f3911948e5ab311302f8c66', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '3b2d6a9243adacb2eda8aa79802516bca1fd6048'}
P10_2C_MANIFEST = 'docs/audit-engine/AE-46-S1.22-P10.2c-Integrity-Index-Cost-and-Reuse-52047986465.json'
P10_2C_REPORT = 'docs/audit-engine/AE-46-S1.22-P10.2c-Integrity-Index-Cost-and-Reuse-52047986465.md'
P10_2C_ADDITIONS = {P10_2C_MANIFEST, P10_2C_REPORT}
P10_2C_BLOB = '3fc388eef6c9c0d0ed25238de8aca962f520a0c1'
P10_2D_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '0b270b3a8e5e10ebdb6f8dce94aeb17afc7405ca', 'docs/audit-engine/AE-46-Milestone-Lineage.md': 'cb1beb8d482a991a65fc6a63994cacd4b6c1e918', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'f501f78e72d255eaf8585c9fe4b176274720511d', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '07afb4478a020add41da0cca87a02d83e323cee3'}
P10_2D_MANIFEST = 'docs/audit-engine/AE-46-S1.23-P10.2d-Snapshot-Eligibility-and-Repeated-Calls-52050520704.json'
P10_2D_REPORT = 'docs/audit-engine/AE-46-S1.23-P10.2d-Snapshot-Eligibility-and-Repeated-Calls-52050520704.md'
P10_2D_ADDITIONS = {P10_2D_MANIFEST, P10_2D_REPORT}
P10_2D_BLOB = '83aa327694a7934b4533c495c5ccd1ac778e479e'
P10_2E_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'ccd6e5fb34863692b0a1a61184a6133491620877', 'docs/audit-engine/AE-46-Milestone-Lineage.md': 'ee1be49592856b3353c9554aec651c02dc79b367', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '8a4523ff74fcfaa2900726e8fb53ed0bb8e17b17', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '6dc56ddb28b90854f533834ab47629ff6723f77f'}
P10_2E_MANIFEST = 'docs/audit-engine/AE-46-S1.24-P10.2e-Read-Only-Snapshot-and-Invalidation-52051902485.json'
P10_2E_REPORT = 'docs/audit-engine/AE-46-S1.24-P10.2e-Read-Only-Snapshot-and-Invalidation-52051902485.md'
P10_2E_ADDITIONS = {P10_2E_MANIFEST, P10_2E_REPORT}
P10_2E_BLOB = 'c65eec45668b921ad3276d2de0ea4a8d42d35818'
P10_2F_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'bb560aa8e6cb1b06ca2c2364da473445ef9dc89c', 'docs/audit-engine/AE-46-Milestone-Lineage.md': '4947349f53df2863299de4c22ce243fb1df9cabe', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'c99b104970da21141d84a7d3d3ece0c4a7f7d5f7', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '099c01ec96dcfedf83a85f45d0de757122454521'}
P10_2F_MANIFEST = 'docs/audit-engine/AE-46-S1.25-P10.2f-Verification-Growth-and-Transient-Mutation-52056243453.json'
P10_2F_REPORT = 'docs/audit-engine/AE-46-S1.25-P10.2f-Verification-Growth-and-Transient-Mutation-52056243453.md'
P10_2F_ADDITIONS = {P10_2F_MANIFEST, P10_2F_REPORT}
P10_2F_BLOB = '1e31adb97aea554f2ba4db675eac1391ecd86ed0'
P10_2G_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'b1a717fa4e0d8f18caa21c64ed72dec5e13e3eac', 'docs/audit-engine/AE-46-Milestone-Lineage.md': 'e1f806f3f7de2f0ac7e50be0c887c6af9c9ed93d', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'eb104f15269242563e824c780fc15f62c62867cc', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '5016817c33ba3eeb1eec727e00779739bb590fb2'}
P10_2G_MANIFEST = 'docs/audit-engine/AE-46-S1.26-P10.2g-Mutation-Ownership-and-Revision-Reliability-52057885726.json'
P10_2G_REPORT = 'docs/audit-engine/AE-46-S1.26-P10.2g-Mutation-Ownership-and-Revision-Reliability-52057885726.md'
P10_2G_ADDITIONS = {P10_2G_MANIFEST, P10_2G_REPORT}
P10_2G_BLOB = '55b4412f391629c0f6ff4e23535788cc60797c74'
P10_2H_ORIGINALS = {'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'd17d91fe2296b19dd43008ab8dc8c89f3218fd17', 'docs/audit-engine/AE-46-Milestone-Lineage.md': 'fd97ad410fbb6165a9bfe99c089ee0cb2811ab6b', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '8b2fe5b72e1e963656b765caa438b30a3b523761', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '9dd3ba6a5be82fedfedfc93eb0abfde41f8069f6'}
P10_2H_MANIFEST = 'docs/audit-engine/AE-46-S1.27-P10.2h-Snapshot-and-Result-Isolation-52062172677.json'
P10_2H_REPORT = 'docs/audit-engine/AE-46-S1.27-P10.2h-Snapshot-and-Result-Isolation-52062172677.md'
P10_2H_ADDITIONS = {P10_2H_MANIFEST, P10_2H_REPORT}
P10_2H_BLOB = 'f4806385d4a801e19572168b2d57ed27d2aa7f7e'
P10_2H1_ORIGINALS = {'audit_engine/semantic_audit/graph/analysis/intent_capture.py': '0cefbd2db01434192b028eea0705eb3286564406', 'audit_engine/semantic_audit/graph/analysis/memory.py': 'ae0977ccddbb861de731976eb3fe9f1589b68707', 'audit_engine/semantic_audit/graph/analysis/observations.py': '9081a6ab6ae7a09bb86be16b597bbd8bf63821fb', 'audit_engine/semantic_audit/graph/analysis/results.py': 'ddbfebe12ef4519afb25f17559ef6432862ccddc', 'docs/audit-engine/AE-46-Milestone-Lineage.md': 'c936265dccf4372ecd457624f895211f7d693fb2', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'b6ea4598a43fc0b04e1f7d06feb996ca889a1949', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '06ac4cb1f954077e2a6a7ccad3db5870fffcc182', 'tests/structural_organization/test_f2b4_query_characterization.py': '0d7dd2f2b8cc18cf478161ce62f962ee7744a577', 'tests/structural_organization/test_f2b5_computational_characterization.py': '768a538c98633241ec763950e46f40a94907b7cc', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'ac5d4ccb719f14ab75bb223a91ffd5711706a0a4', 'tests/structural_organization/test_f2f1_witness_boundary.py': '199852f77fcb1341f80950b94b6bc3a222db3b69', 'tests/structural_organization/test_f2g1_analyzer_binding.py': '72f630022f5db58cd48673df971182c644592ee2', 'tests/structural_organization/test_f2g2_binding_contract.py': '7a56a39e582ff0a18b16dde8a4726098f3a5f45d', 'tests/structural_organization/test_f2g4_integration_boundary.py': '8349f80d3628b309edcff54898ced948cab543e5', 'tests/structural_organization/test_f2h1_public_operation_boundary.py': 'f9fc7fa25beb3abf8de08e0bb0d58266fa3cf933', 'tests/structural_organization/test_f2h2_operation_contract.py': '9136f886bc5ae05649eb771325b792e49cdd14a9', 'tests/structural_organization/test_f2h3_operation_bridge.py': '7eff52022a00ae377d4b1f19395927f8706d739d', 'tests/structural_organization/test_f2k6c1_current_conformance.py': 'ebfaba2e3ec375df90d71783f811cb232d3911c8', 'tests/structural_organization/test_f2k6c2_mutation_conformance.py': '646da806e333aa256f53d94f9f2412a34345dbdb', 'tests/structural_organization/test_f2k6c3_consumer_conformance.py': '7cac71011215c3c451e3e1d3928e77b5c8ba8a13', 'tests/structural_organization/test_oi09_r2a_intent_roundtrip.py': '67c2bc41d87207acd6266772bc34ff8824a48019', 'tests/structural_organization/test_oi09_r2b1_legacy_binding.py': '53ac3c909362df86d9367d2c867188645bdb7e40', 'tests/structural_organization/test_oi09_r4_3b_regression_scope.py': '4f8e5e2efebdc46f9fe14251f658e2fb194c712d', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '3b51e13f30289a09e6d7889ae54bd68e92d68b5b', 'tests/structural_organization/test_oi10_r4c3p6e_migration_and_guards.py': 'ae842338c5ac2c080f42bdd056446f48963f3c6f', 'tests/structural_organization/test_oi10_r4c3p6f4b1_consumer_ledger.py': '03a449482fe2effd8d18a94d312accb21a58bced', 'tests/structural_organization/test_p8_2b_live_optional_public_service.py': 'c2de39056eb2718142ee07ef8c2a52d333ab9b38', 'tests/structural_organization/test_p8_2c_live_snap_public_service.py': '5d68bae904badd126a0553a1ccd8e1e382a7571a', 'tests/structural_organization/test_oi09_r3_3_activation_gate.py': 'fafe7f128af34bbba731d40a59df292be8650b99', 'tests/structural_organization/test_oi10_r3c5_system_qualification.py': '1334075b174dfc8c8fe5c86f98709e661c44f646'}
P10_2H1_MANIFEST = 'docs/audit-engine/AE-46-S1.28-P10.2h.1-Result-Retention-and-Export-Isolation-52067144667.json'
P10_2H1_REPORT = 'docs/audit-engine/AE-46-S1.28-P10.2h.1-Result-Retention-and-Export-Isolation-52067144667.md'
P10_2H1_ADDITIONS = {P10_2H1_MANIFEST, P10_2H1_REPORT}
P10_2H1_BLOB = 'de8a2859e889159cd8103a576ab9a41db3399fa8'
P10_2H1_SOURCES = ['audit_engine/semantic_audit/graph/analysis/intent_capture.py', 'audit_engine/semantic_audit/graph/analysis/memory.py', 'audit_engine/semantic_audit/graph/analysis/observations.py', 'audit_engine/semantic_audit/graph/analysis/results.py', 'tests/structural_organization/test_f2b4_query_characterization.py', 'tests/structural_organization/test_f2b5_computational_characterization.py', 'tests/structural_organization/test_f2f1_witness_boundary.py', 'tests/structural_organization/test_f2g1_analyzer_binding.py', 'tests/structural_organization/test_f2g2_binding_contract.py', 'tests/structural_organization/test_f2g4_integration_boundary.py', 'tests/structural_organization/test_f2h1_public_operation_boundary.py', 'tests/structural_organization/test_f2h2_operation_contract.py', 'tests/structural_organization/test_f2h3_operation_bridge.py', 'tests/structural_organization/test_f2k6c1_current_conformance.py', 'tests/structural_organization/test_f2k6c2_mutation_conformance.py', 'tests/structural_organization/test_f2k6c3_consumer_conformance.py', 'tests/structural_organization/test_oi09_r2a_intent_roundtrip.py', 'tests/structural_organization/test_oi09_r2b1_legacy_binding.py', 'tests/structural_organization/test_oi09_r3_3_activation_gate.py', 'tests/structural_organization/test_oi09_r4_3b_regression_scope.py', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py', 'tests/structural_organization/test_oi10_r3c5_system_qualification.py', 'tests/structural_organization/test_oi10_r4c3p6e_migration_and_guards.py', 'tests/structural_organization/test_oi10_r4c3p6f4b1_consumer_ledger.py', 'tests/structural_organization/test_p8_2b_live_optional_public_service.py', 'tests/structural_organization/test_p8_2c_live_snap_public_service.py']
P10_2I4_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '211ac2dbe3a213001b03fba632b98939afdabe08', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '920b67072bf13985cfeb1b83bec4b05ad3307337', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '277139be01dc0fdb3c600e32abde431c7a972af7', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '5b48d40f65f08c49cc08335d6b15b07b4a908455'}
P10_2I4_MANIFEST = 'docs/audit-engine/AE-46-S1.29-P10.2i.4-End-to-End-and-Publication-52091464492.json'
P10_2I4_REPORT = 'docs/audit-engine/AE-46-S1.29-P10.2i.4-End-to-End-and-Publication-52091464492.md'
P10_2I4_ADDITIONS = {P10_2I4_MANIFEST, P10_2I4_REPORT}
P10_2I4_BLOB = '13e5a575efd8efe42282230ba2dc4c260a7e7599'
P10_2J_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '2352ea10170a296e8de2cf0816e36ba9b7fd6eff', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '886e7b0fb4bc2d97b4fbb9076255497a2208d259', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '3edb4551138b4d95a8ca77b2eed163f0a79f8367', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'ad185c07c800c98d9f6d4baba0f45edfd5e60189'}
P10_2J_MANIFEST = 'docs/audit-engine/AE-46-S1.30-P10.2j-Production-Adoption-Decision-52121241009.json'
P10_2J_REPORT = 'docs/audit-engine/AE-46-S1.30-P10.2j-Production-Adoption-Decision-52121241009.md'
P10_2J_ADDITIONS = {P10_2J_MANIFEST, P10_2J_REPORT}
P10_2J_BLOB = 'e2e9e5812275f7f122735f3f3e39992402bd40e2'
P10_2K_SOURCES = ['audit_engine/semantic_audit/graph/backend/adapter_traversal.py', 'audit_engine/semantic_audit/graph/backend/networkx_traversal.py', 'audit_engine/semantic_audit/graph/backend/optional_backend_support.py', 'tests/structural_organization/test_p8_2b_live_optional_public_service.py', 'tests/structural_organization/test_oi10_r4c3p6f4c_native_integrity.py', 'tests/structural_organization/test_oi09_r4_3b_regression_scope.py', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py']
P10_2K_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': 'b0416256c19f5df65b8c8069f88daa1a8e123400', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'fa4af9962a99a29ba1b6f38b34fca2252c03a6ee', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '26916c2808942e67acdcb1b9675a913b7d1fdf4b', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'baf3cde668ed809ea22a3df1b2d463f6a2fc374a', 'audit_engine/semantic_audit/graph/backend/adapter_traversal.py': 'b004a3671501be2e4a8a39841a22eea3588e5fc9', 'audit_engine/semantic_audit/graph/backend/networkx_traversal.py': '0756c30e62bc05a600f4fc5d467885975e457dc2', 'audit_engine/semantic_audit/graph/backend/optional_backend_support.py': 'b20807023eaf0b1d71c1c21a1c5dfdf8f59ac16d', 'tests/structural_organization/test_p8_2b_live_optional_public_service.py': '7443f808e33d19380ac874c3f060597686da2419', 'tests/structural_organization/test_oi10_r4c3p6f4c_native_integrity.py': 'ad15ace38d2eed9dbb877c3587e08bdcd5dbad8d', 'tests/structural_organization/test_oi09_r4_3b_regression_scope.py': '9d463714ba5fcb67fec7abe3d7bc82a1ef269022', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '95000de3429715868aa4ae2a7c76fe0349b82940'}
P10_2K_MANIFEST = 'docs/audit-engine/AE-46-S1.31-P10.2k-Typed-Native-Projection-Integrity-52122885326.json'
P10_2K_REPORT = 'docs/audit-engine/AE-46-S1.31-P10.2k-Typed-Native-Projection-Integrity-52122885326.md'
P10_2K_ADDITIONS = {P10_2K_MANIFEST, P10_2K_REPORT}
P10_2K_BLOB = '6dbc871f99e03c9d947f796b86506fb8dde903e3'
P10_2K1_SOURCES = ['tests/structural_organization/test_f2k6b2e_production_u.py', 'tests/structural_organization/test_oi10_r4c3p6f3_neutral_integrity.py', 'tests/structural_organization/test_oi10_r4c3p6f4c_native_integrity.py', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py']
P10_2K1_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': 'a9fe43ff5f9ea557d807a262257d2641228ea65e', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '3258ce69ac8517ad34182efc5046c2b03058b44a', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '63c523f8ee3320cc8ec07750c236ceb92de4382e', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '4ef33ea09cda2ba780b0d2ff2eccaf59d63ceaac', 'tests/structural_organization/test_f2k6b2e_production_u.py': '7f5f8d93a4ebbbb6ab430878b644710ffe054777', 'tests/structural_organization/test_oi10_r4c3p6f3_neutral_integrity.py': 'c7d09aa2f507789070bc3379e316f46029693603', 'tests/structural_organization/test_oi10_r4c3p6f4c_native_integrity.py': 'e7d3dcf85b313443e4a8f0bf1da8db482fe6a320', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': 'cc6184a3813baedb3f44b351f0f29c08643d542e'}
P10_2K1_MANIFEST = 'docs/audit-engine/AE-46-S1.32-P10.2k.1-Historical-Reconciliation-52126821480.json'
P10_2K1_REPORT = 'docs/audit-engine/AE-46-S1.32-P10.2k.1-Historical-Reconciliation-52126821480.md'
P10_2K1_ADDITIONS = {P10_2K1_MANIFEST, P10_2K1_REPORT}
P10_2K1_BLOB = '87e96d5aa375999e34735a1bf2831df7a0dc73d1'
P10_2K2_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '23349a74af2b12c3964ed13cc6a9fb125af7f458', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'd709402645904469abbc60f30f1649020f8b3045', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '93076097029b4334ad5fcaf9574db3abc137326f', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'd56422d4385a5b8c0b7e5168cc02f9c18c738736', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': 'e818a21bf2d3681af1951717b9ff8657b85f8d43'}
P10_2K2_MANIFEST = 'docs/audit-engine/AE-46-S1.33-P10.2k.2-Transitive-Replay-52134356179.json'
P10_2K2_REPORT = 'docs/audit-engine/AE-46-S1.33-P10.2k.2-Transitive-Replay-52134356179.md'
P10_2K2_ADDITIONS = {P10_2K2_MANIFEST, P10_2K2_REPORT}
P10_2K2_BLOB = '6d1b3962998fccbb138e3118f5f795198e22386a'
P10_2L_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '13f5d90e035d7b554cc6ac9770c12f9276b0a2df', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'ab20dac6987a253272655190a52905f308e7b08a', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'e4040f92c0ce95c966f99848f88e960f88789cb2', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '1d48c45ee9a9b5d9a53631fcf02ef8422c8ecc47'}
P10_2L_MANIFEST = 'docs/audit-engine/AE-46-S1.34-P10.2l-Validation-and-Traversal-Costs-52140535277.json'
P10_2L_REPORT = 'docs/audit-engine/AE-46-S1.34-P10.2l-Validation-and-Traversal-Costs-52140535277.md'
P10_2L_ADDITIONS = {P10_2L_MANIFEST, P10_2L_REPORT}
P10_2L_BLOB = 'aa990b82dc3d138d9426abb7cf3239f8ec2df20c'
P10_2L1_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '1d28748ee0125e01dcf93a695840382636a15db8', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '26d441fc1d83598988719395a1b76c2adbc8b919', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '1a09526b3ff7b66ba8f4d05fe0c7b92b2c6fef2e', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'e069485c249e29fd24e00d65e48f6591ae69eb8b', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '3e8d1689f54ce7ba018d7911df1f2d374918c49d'}
P10_2L1_MANIFEST = 'docs/audit-engine/AE-46-S1.35-P10.2l.1-Benchmark-Isolation-52142779527.json'
P10_2L1_REPORT = 'docs/audit-engine/AE-46-S1.35-P10.2l.1-Benchmark-Isolation-52142779527.md'
P10_2L1_ADDITIONS = {P10_2L1_MANIFEST, P10_2L1_REPORT}
P10_2L1_BLOB = '38de8bbc2ea8771ea658276b446c969a93242488'
P10_2M_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '87123503384022d2aedb396f8d9d3d81e7505835', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '65dd3cdf7c02537e9cf171fb475b62bde949cdcd', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '4aa2a5cbafc50a8ad673c11e0968dffbf64ff990', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '07a441cd34a2f69db4f4f9b753c28b67ce1bafd6'}
P10_2M_MANIFEST = 'docs/audit-engine/AE-46-S1.36-P10.2m-Historical-Tree-Reuse-52155633390.json'
P10_2M_REPORT = 'docs/audit-engine/AE-46-S1.36-P10.2m-Historical-Tree-Reuse-52155633390.md'
P10_2M_ADDITIONS = {P10_2M_MANIFEST, P10_2M_REPORT}
P10_2M_BLOB = 'b6ddcec476e77acb8d4b34ffed6e2663a6ca9b1e'
P10_3_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': 'fc6b7bb360d42ecb902f2e3730ee2b2446d812e2', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'ac0ce1c7938f87f6e4b3aafcb27e7d513160725f', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '4d133c3f14dc1b1ac3cf4bf72b247e144bdca0d7', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '1f8de04c9cae6a1e16a7d36b60fb21bcc2d19608'}
P10_3_MANIFEST = 'docs/audit-engine/AE-46-S1.37-P10.3-Incremental-Currentness-52159713423.json'
P10_3_REPORT = 'docs/audit-engine/AE-46-S1.37-P10.3-Incremental-Currentness-52159713423.md'
P10_3_ADDITIONS = {P10_3_MANIFEST, P10_3_REPORT}
P10_3_BLOB = '52d5582c5bdabb91c52a40536b3c12270c71e80b'
P10_3A_SOURCES = ['audit_engine/semantic_audit/evolution/reconciliation.py', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py']
P10_3A_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '632e913a0b0ff25b98216a96c5773dd83d41571c', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'de04b9194965a1dc886c2411d2adffc9b646c244', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '8a4b1c599903a1890955aa3fbbe19da37a98aec8', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'b557d8eabd36b6c3d914dbcfea9e39346f94cbda', 'audit_engine/semantic_audit/evolution/reconciliation.py': '9c5d69f505d7b9edb5f836e3337fe712cfce7edf', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '0a0ae7b4f807221966555f5d06f4146fc1cec340'}
P10_3A_MANIFEST = 'docs/audit-engine/AE-46-S1.38-P10.3a-Ordered-Reconciliation-52162450225.json'
P10_3A_REPORT = 'docs/audit-engine/AE-46-S1.38-P10.3a-Ordered-Reconciliation-52162450225.md'
P10_3A_ADDITIONS = {P10_3A_MANIFEST, P10_3A_REPORT}
P10_3A_BLOB = '55f31846f4d560d141e495828be802bba21423ae'
P10_3B_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '353cd4973e0e290fa17c051e2cf32f2ddd4aa357', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '3936e9700ad92a0378b99316c6c2b5d7e2937e35', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '5e805440dd5186ec71ceb391aef7302132740966', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '80322916774b599a69f22e69fe2df19acdea4e9d', 'tests/structural_organization/test_f2k6c3_consumer_conformance.py': '164088440d23efb9219ab8763c5318ef390ce948', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '3b76fd85e50569b9ff59e998114fe4bf49843c80'}
P10_3B_MANIFEST = 'docs/audit-engine/AE-46-S1.39-P10.3b-Consumer-Correction-and-P10.4-Publication-52208870558.json'
P10_3B_REPORT = 'docs/audit-engine/AE-46-S1.39-P10.3b-Consumer-Correction-and-P10.4-Publication-52208870558.md'
P10_3B_ADDITIONS = {P10_3B_MANIFEST, P10_3B_REPORT}
P10_3B_BLOB = '28b4c71fe50f6e43df3f2f7f39182f4b3a6fb128'
P10_4A_SOURCES = ['audit_engine/semantic_audit/graph/analysis/serialization.py', 'audit_engine/semantic_audit/evolution/serialization.py', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py', 'tests/structural_organization/test_oi09_r2b1_legacy_binding.py']
P10_4A_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': 'bdc0e0deff286f11afd945c1125eb5a3a5646462', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '7d674470a40541751e0d57bbf269ab49bd97ef7f', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '291d967b5481f0aa206f694687fcdfd976ae0290', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '5b7a2c72f19580c59133f4e5c459457a89295876', 'audit_engine/semantic_audit/graph/analysis/serialization.py': '7c260855ce25be31faa6d24498a47e9a24181ccd', 'audit_engine/semantic_audit/evolution/serialization.py': 'b06998335e8d6ab7a320283c3b04f7bbcc36cc15', 'tests/structural_organization/test_oi09_r2b1_legacy_binding.py': '6b3f003fc7b75a575aa95ca0bc931b36c46ec800', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': 'a3c8dcb69a8cc240b1af96874d207d802d2e9fb1'}
P10_4A_MANIFEST = 'docs/audit-engine/AE-46-S1.40-P10.4a-Atomic-JSON-Publication-52213522354.json'
P10_4A_REPORT = 'docs/audit-engine/AE-46-S1.40-P10.4a-Atomic-JSON-Publication-52213522354.md'
P10_4A_ADDITIONS = {P10_4A_MANIFEST, P10_4A_REPORT}
P10_4A_BLOB = 'cdafcef6286a7a27231b435c6d20f95d8d1d59d9'
P10_4B_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '493e8341079f34d73c6911b5c9c256f6d6fde1cf', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '0dde6b66f657ee87e6a0e84b767859a7c32fd009', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '62455455448cb0fc9f6f6f0cf4b269c11297c90d', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '718e9d0b22c7ed35caa03e24861719d5fc831a44', 'tests/structural_organization/test_oi10_r4c3p6f4b1_consumer_ledger.py': '53199a0d5f33cc5c35a39b54c7d3be812fd48791', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': 'ae249b9afb994613daaa5d171b4996ef17a34553'}
P10_4B_MANIFEST = 'docs/audit-engine/AE-46-S1.41-P10.4b-Replay-and-P10.5-Authority-52216253080.json'
P10_4B_REPORT = 'docs/audit-engine/AE-46-S1.41-P10.4b-Replay-and-P10.5-Authority-52216253080.md'
P10_4B_ADDITIONS = {P10_4B_MANIFEST, P10_4B_REPORT}
P10_4B_BLOB = '90ede4ae34b7bd0618f8be771540e7620b0936d2'
P10_6_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': 'b3c422873967cd63c4e065666d7bc19e3715824b', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'd1d03dc92cb39b7d39963bb4ca4519cfa08fc2db', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '5c7ac70b69e2d4de97f1e1c9aa6aa92b3a711cc0', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '4f27d52eaf09986caead74265029b789c3047390'}
P10_6_MANIFEST = 'docs/audit-engine/AE-46-S1.42-P10.6-Backend-Regression-52220063208.json'
P10_6_REPORT = 'docs/audit-engine/AE-46-S1.42-P10.6-Backend-Regression-52220063208.md'
P10_6_ADDITIONS = {P10_6_MANIFEST, P10_6_REPORT}
P10_6_BLOB = 'a9d473ea2ee396e9b2f16f12c3b380ca40c240be'
P10_7_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '9ea7cf2c66f9ee524143b8178c83e7dfc230fbee', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'e8106b465ee83efff476b0e594831f9ec1b82313', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'd4626b7c55eb388d590a83422e82afd455fea14d', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'dbfa15e80d34a66bc1e3560d8999c4937486017d'}
P10_7_MANIFEST = 'docs/audit-engine/AE-46-S1.43-P10.6a-Regression-P10.7-Assessment-52222683058.json'
P10_7_REPORT = 'docs/audit-engine/AE-46-S1.43-P10.6a-Regression-P10.7-Assessment-52222683058.md'
P10_7_ADDITIONS = {P10_7_MANIFEST, P10_7_REPORT, '.github/workflows/oi10_r4c3_p6f5a_wider_regression.yml'}
P10_7_BLOB = 'bc2cc76bcb85159c1a071dba40f9e1b78512f4e6'
P10_7A_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '787f0b92121b9d176e34fc1c2cfba70399a77bbd', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '37756a15de5d9210dccf0b66fe0732067d7692af', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '8a272abc6095b4c580b9b4fae1a85b186da28f09', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'ee9c0e36d1a5526ccee5ed27a97b06314fe8857d', 'tests/structural_organization/test_p8_2b_live_optional_public_service.py': '94a502f9a70172b8288b0c7907c4434a4c065519', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '96ce187527496d4cdabde719da6d688ccd48e02c'}
P10_7A_MANIFEST = 'docs/audit-engine/AE-46-S1.44-P10.7a-Native-Regression-52233969957.json'
P10_7A_REPORT = 'docs/audit-engine/AE-46-S1.44-P10.7a-Native-Regression-52233969957.md'
P10_7A_ADDITIONS = {P10_7A_MANIFEST, P10_7A_REPORT, '.github/workflows/oi10_r4c3_p6f5a_native_supplement.yml', 'docs/audit-engine/regression-campaign/p107a-native.json'}
P10_7A_BLOB = 'a18b86c5754c78e57700a11e8e4abfe0b7daaae4'
P10_7A1_SCOPE = 'tests/structural_organization/test_oi09_r4_3b_regression_scope.py'
P10_7A1_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': 'dc42f353c48936773d4c34d22f5a279ce69fadae', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '3602d43b0ed9240be8106f7094d77622e8cc0254', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'c448d35c703617ceefb985060175d383dda5f154', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '74e161f2832c50eb9e5cbfd6cec2eec814134d4a', 'tests/structural_organization/test_oi09_r4_3b_regression_scope.py': '34fb8ba36ae31048afe87c819c46e87217d69f46'}
P10_7A1_MANIFEST = 'docs/audit-engine/AE-46-S1.45-P10.7a.1-Fixture-Reconciliation-52237583171.json'
P10_7A1_REPORT = 'docs/audit-engine/AE-46-S1.45-P10.7a.1-Fixture-Reconciliation-52237583171.md'
P10_7A1_ADDITIONS = {P10_7A1_MANIFEST, P10_7A1_REPORT}
P10_7A1_BLOB = 'f15d7b6d06fa883c8d02471ffa8a0c8e207365b0'
P10_7B_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': 'b5582ea2233078d5b56d16f1b2621e130dcfd9b6', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '456787643582fe4b34f3b0a41ea455353ddc9b63', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'b931b8b7d98425d8206530a1ca8189d21f32493b', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '6c2b7c5ec866eb2aa7b777a23dbc73d9576dfb0d'}
P10_7B_MANIFEST = 'docs/audit-engine/AE-46-S1.46-P10.7b-Paired-Audit-52233969957.json'
P10_7B_REPORT = 'docs/audit-engine/AE-46-S1.46-P10.7b-Paired-Audit-52233969957.md'
P10_7B_ADDITIONS = {P10_7B_MANIFEST, P10_7B_REPORT, '.github/workflows/oi10_r4c3_p6_paired_regression.yml', 'docs/audit-engine/regression-campaign/p107b.patch'}
P10_7B_BLOB = 'ae4d8c1fcc08548331289f1c9d28332684c3bee6'
P10_7C_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '651090d924a7e8bf97cb848da06635e7070e6124', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'b4a7aab8dc158aa0aae5c1a9bf9ae99524e59498', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'd728e9c2e34bdb21feefe872531d11f3dce8028d', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'f83de3a3e92eef0a936b9871c35ca3a281773c22'}
P10_7C_MANIFEST = 'docs/audit-engine/AE-46-S1.47-P10.7c-Structural-Reconciliation-52254527354.json'
P10_7C_REPORT = 'docs/audit-engine/AE-46-S1.47-P10.7c-Structural-Reconciliation-52254527354.md'
P10_7C_ADDITIONS = {P10_7C_MANIFEST, P10_7C_REPORT}
P10_7C_BLOB = 'de24d89610b3eb81f43c7db7e402b9fdbd086cfb'
P10_7D_SOURCES = ['audit_engine/semantic_audit/ae32c/graph_rule_engine.py', 'evaluation/ae32c/graph_pilot_profiles.json', 'tests/semantic_audit/test_ae32c_investigator.py', 'tests/semantic_audit/test_ae32c_patch4_incident_evaluation.py', 'tests/semantic_audit/test_ae32d_c3_budget_stress.py', 'tests/semantic_graph/test_ae32c_decision_frame.py', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py']
P10_7D_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '4a65e8d6d8fb6a45d0af9221374bc3ec4eee693f', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '87adf5ef967f2e6775a27c192ca1083e66155a76', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '3c44112b63a92e5c56e86d0b24e5290824d6637a', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'd3ec230004568e9f5083e70c96902730abf4c88e', 'audit_engine/semantic_audit/ae32c/graph_rule_engine.py': '1b667fb9884b92ccbf7ed9a6e4a234b8e4fa6d12', 'evaluation/ae32c/graph_pilot_profiles.json': '290ac69066b27a90cdf09c526f2d6985574b9055', 'tests/semantic_audit/test_ae32c_investigator.py': '795228e1b71849b43bedb991d6008c1c0d1cb98a', 'tests/semantic_audit/test_ae32c_patch4_incident_evaluation.py': '9cdc1366edc0d77a768919e9ef3a8e8121067a99', 'tests/semantic_audit/test_ae32d_c3_budget_stress.py': '18f87e8c4e4016ae9d20bf29a342db36892c8a0d', 'tests/semantic_graph/test_ae32c_decision_frame.py': '186b82048ceab62e9ea7251244d882e57975e782', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': 'a9ee80dc3ebd3c9418781768a7a7fe0f9498da9b'}
P10_7D_MANIFEST = 'docs/audit-engine/AE-46-S1.48-P10.7d-Paired-Adoption-52267052212.json'
P10_7D_REPORT = 'docs/audit-engine/AE-46-S1.48-P10.7d-Paired-Adoption-52267052212.md'
P10_7D_ADDITIONS = {P10_7D_MANIFEST, P10_7D_REPORT}
P10_7D_BLOB = '8425796707afb16dcbfcf68c6336dc1d69fc00fa'
P10_7D1_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '5d779b0ae61200bf1e7f4eba74e4d381d4e5aeee', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '50b8e926120c2748bed97c30fd3a6bd40d4c77bb', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'dbb75fd89ece4b8a6d912062dfe9d1c589295465', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'aae395b867918af496fa7f0154f6edc6e001fd1d', 'tests/structural_organization/test_oi09_r4_3b_regression_scope.py': '9883df572e770d1d3f9dea2de7bcc783c4a9678a', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': 'af477ee44816cb6fd59afbb0926fd3d9125fa188'}
P10_7D1_MANIFEST = 'docs/audit-engine/AE-46-S1.49-P10.7d.1-Historical-Consumers-52275584449.json'
P10_7D1_REPORT = 'docs/audit-engine/AE-46-S1.49-P10.7d.1-Historical-Consumers-52275584449.md'
P10_7D1_ADDITIONS = {P10_7D1_MANIFEST, P10_7D1_REPORT}
P10_7D1_BLOB = 'd8ba7752b7a663a0af995daddf78b9ce884373fa'
P10_7E_WORKFLOW = '.github/workflows/oi10_r4c3_p6_paired_regression.yml'
P10_7E_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': 'c0eb602a6f80922a895b4b529da2979fda25e8ad', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'b9b3b80611f147be307901f63119c3753e3c8c9a', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '15aaded3a28a39472d3f3729b17042d7ccc8b17e', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'a906cd399437ad54360f01af5cd70a80c14aff4c', '.github/workflows/oi10_r4c3_p6_paired_regression.yml': 'c4afa564d749304ff266a9e7d3e6eb612f0cad26'}
P10_7E_MANIFEST = 'docs/audit-engine/AE-46-S1.50-P10.7e-Traversal-Replay-52278702049.json'
P10_7E_REPORT = 'docs/audit-engine/AE-46-S1.50-P10.7e-Traversal-Replay-52278702049.md'
P10_7E_ADDITIONS = {P10_7E_MANIFEST, P10_7E_REPORT}
P10_7E_BLOB = 'bfccefe18840795391dd59d1692f47b1a30149a9'
P10_7F_WORKFLOW = '.github/workflows/oi10_r4c3_p6_paired_regression.yml'
P10_7F_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '5959c02a7da15c75b09b3ba2dd2289c3cf72bb9d', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '1ca8c0c2d0ccf51023e90c976dbf858de9ab90f7', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '446099c4716887e85542e9da4bd11c681a7a354b', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '3621283c761c6dd28529e9b46dce808554745b79', '.github/workflows/oi10_r4c3_p6_paired_regression.yml': 'a17c82ff381c378148b5163eff41619c466e5389'}
P10_7F_MANIFEST = 'docs/audit-engine/AE-46-S1.51-P10.7f-Structural-Reconciliation-52282900816.json'
P10_7F_REPORT = 'docs/audit-engine/AE-46-S1.51-P10.7f-Structural-Reconciliation-52282900816.md'
P10_7F_ADDITIONS = {P10_7F_MANIFEST, P10_7F_REPORT}
P10_7F_BLOB = '025ad4becedb2385a73325f9f98d54b39479345b'
P10_7G_WORKFLOW = '.github/workflows/oi10_r4c3_p6_paired_regression.yml'
P10_7G_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '4d46f5ffeca9625de8b6a5bada60715d5f1bc6f8', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '12eade041f002c59950f1fc18c995fda90717088', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '11fa4307ffac8d4d029c7210479d2cf310bcfb45', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'aec8c3153ee3cbaaf51db34f12c14692fb311543', '.github/workflows/oi10_r4c3_p6_paired_regression.yml': '256d06e5e17d12f572834bc54bba1464d43ed789'}
P10_7G_MANIFEST = 'docs/audit-engine/AE-46-S1.52-P10.7g-Structural-Closure-52301360268.json'
P10_7G_REPORT = 'docs/audit-engine/AE-46-S1.52-P10.7g-Structural-Closure-52301360268.md'
P10_7G_ADDITIONS = {P10_7G_MANIFEST, P10_7G_REPORT}
P10_7G_BLOB = 'e5436c3cc132789641f8b4e007075e5382af9846'
P10_7H_WORKFLOW = '.github/workflows/oi10_r4c3_p6_paired_regression.yml'
P10_7H_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': 'b3e711742b3b6d4d7e61888c1b06d0bec1d7cbe4', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'ae6e3d7fe75711158153b306b8d1117b1d4214c2', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'd9f29d4bdfeee90460ef266406f2e0ce045bb938', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '4e20525a3f7483691d2f41423e7e6e83e040943b', '.github/workflows/oi10_r4c3_p6_paired_regression.yml': '0e81edb4979dff444d5a50b6faf586596fc22508'}
P10_7H_MANIFEST = 'docs/audit-engine/AE-46-S1.53-P10.7h-SNAP-Qualification-52306031384.json'
P10_7H_REPORT = 'docs/audit-engine/AE-46-S1.53-P10.7h-SNAP-Qualification-52306031384.md'
P10_7H_ADDITIONS = {P10_7H_MANIFEST, P10_7H_REPORT}
P10_7H_BLOB = '1f5f817208e311c2ca7dcefd5a637efa23b7c0b7'
P10_8_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '96a187bd725edb7f03677a950a3604e6aecddfae', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'a6abba642dd4c6d3d8594b98433aa9f8527fa53c', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '3c7475db70929e4e74075ab9237bbacd7ed9d332', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '00a29faeb69d41bdf2aba9ad4c71300069114c56'}
P10_8_MANIFEST = 'docs/audit-engine/AE-46-S1.54-P10.8-Consolidated-Decision-52312990272.json'
P10_8_REPORT = 'docs/audit-engine/AE-46-S1.54-P10.8-Consolidated-Decision-52312990272.md'
P10_8_ADDITIONS = {P10_8_MANIFEST, P10_8_REPORT}
P10_8_BLOB = 'e4053283a5702204d1cc6386f787cf47f1c3277f'
P10_ACCEPT_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '5d94e27101e6b15896aaf8e83c7184bafea352db', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'cc6fbef4c5b8a06ba0c36fc0d4cbc58e450e9f56', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '695c626b002cd760013f40f0ae90e339a15e19cb', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': 'cfd7d07435ef091527b56fbb8c6b921947fe8e28'}
P10_ACCEPT_MANIFEST = 'docs/audit-engine/AE-46-S1.55-P10-Acceptance-and-C09-Inventory-52316101810.json'
P10_ACCEPT_REPORT = 'docs/audit-engine/AE-46-S1.55-P10-Acceptance-and-C09-Inventory-52316101810.md'
P10_ACCEPT_ADDITIONS = {P10_ACCEPT_MANIFEST, P10_ACCEPT_REPORT}
P10_ACCEPT_BLOB = '364ecb17038e70bf7d6e866d19da4eca7a58e093'
C09_1_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '267e2bc4356100ed4025e33acb976a8ce5023e29', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'e8a678662de88c3d9419e5c3b60c109de795aea7', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '7d6446a1a97e31bfffc81a00df427436e1517ccf', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '17504e0edb2ab6db5b02d44166f4a0a4d214a5b9'}
C09_1_MANIFEST = 'docs/audit-engine/AE-46-S1.56-C09-Integrated-Regression-Roadmap.json'
C09_1_REPORT = 'docs/audit-engine/AE-46-S1.56-C09-Integrated-Regression-Roadmap.md'
C09_1_ADDITIONS = {C09_1_MANIFEST, C09_1_REPORT}
C09_1_BLOB = '2c92ddc5820a0dd260248dfe7a742b08e479c09d'
C09_1A_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '1da277804f155e61da67580fbee7779f2c38b4e7', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '81d4c2ab52e6c26180d59d62d436830f2fe631f6', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': 'cfa1d54632fbac181ac0fcee6a2c219e8b5c24b0', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '0eebe514ac9d1d3924f4c728ebaec80fca22103b', '.github/workflows/oi10_r4c3_p6f5a_native_supplement.yml': '84d2a153583388ea1dcee3f7cb88f74626c66ff2'}
C09_1A_MANIFEST = 'docs/audit-engine/AE-46-S1.57-C09-Collection-Correction-and-Execution.json'
C09_1A_REPORT = 'docs/audit-engine/AE-46-S1.57-C09-Collection-Correction-and-Execution.md'
C09_1A_ADDITIONS = {C09_1A_MANIFEST, C09_1A_REPORT}
C09_1A_BLOB = '95c4b2736e2442da6d9050ef58aee504b0556037'
C09_4_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': 'd26f683bed85e1d895011deeb2d0f1b4dc18e151', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': '57ba1ea22b5775eab98d9f3890906012a2c9543e', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '104102f58f1583b442f240884f1571dbd7bffb50', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '9475af469fb5768681b2c8070880b895227ae7cd', '.github/workflows/oi10_r4c3_p6f5a_native_supplement.yml': '96baa316ed1fccc6c59264ce9e358619165c9376', 'tests/structural_organization/test_p8_2b_live_optional_public_service.py': '557029f1a8de7228c3025be80c5ade608686cb5a', 'tests/structural_organization/test_oi10_p7_1a_constructor_census.py': '4dbace3f7529f6c4c96f5dd2b4e4ea68599bcbcd'}
C09_4_MANIFEST = 'docs/audit-engine/AE-46-S1.58-C09-Regression-Review-and-Interactions.json'
C09_4_REPORT = 'docs/audit-engine/AE-46-S1.58-C09-Regression-Review-and-Interactions.md'
C09_4_ADDITIONS = {C09_4_MANIFEST, C09_4_REPORT}
C09_4_BLOB = 'd266be8f7f28298745c707634a82bcea086d0bc9'
C09_5_ORIGINALS = {'docs/audit-engine/AE-46-Milestone-Lineage.md': '9c6e22c5756fe7c343acf94b3b24d41748a8ab54', 'docs/audit-engine/AE-46-Operational-Improvement-Backlog.md': 'd56cb7d786dd19f53aef2198da725457c0d1525b', 'docs/audit-engine/AE-46-Structural-Organization-Roadmap.md': '613cdd90d03c6eed6163f120195d8769d463006d', 'tests/structural_organization/test_f2b6_cumulative_extraction_gate.py': '187d40a0d529784851812bf3e65d29f9a0f44dd9'}
C09_5_MANIFEST = 'docs/audit-engine/AE-46-S1.59-C09-Final-Decision-52370821439.json'
C09_5_REPORT = 'docs/audit-engine/AE-46-S1.59-C09-Final-Decision-52370821439.md'
C09_5_ADDITIONS = {C09_5_MANIFEST, C09_5_REPORT}
C09_5_BLOB = 'd2d3020891f7f9352eb4e40f0f9a8cefff7bca78'
EXPECTED_ENTRY_COUNT = 3156


def blob_id(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


P10_6_CACHE_SLOTS = 96
P10_6_CACHE_ROWS = 3196
P10_7F_ROW_BUDGET = 131072


def git_tree(rows):
    """Validate and form immutable pages in one pass over the supplied rows."""
    if type(rows) not in (list, tuple) or len(rows) > P10_6_CACHE_ROWS:
        return p10_2m_uncached(rows)
    pages = p10_7f_pages(rows)
    return p10_2m_uncached(rows) if pages is None else p10_2m_cached.lookup(pages)


def p10_7f_pages(rows):
    pages, block = [], []
    for row in rows:
        if type(row) not in (list, tuple) or len(row) != 3:
            return None
        path, mode, oid = row
        if (type(path) is not str or type(mode) is not str or type(oid) is not str
                or len(path) > 512 or len(mode) != 6 or len(oid) != 40):
            return None
        block.append((path, mode, oid))
        if len(block) == 64 or oid[-1] == "0":
            pages.append(tuple(block))
            block = []
    if block:
        pages.append(tuple(block))
    return tuple(pages)


def p10_7f_tree_cache(slots, budget):
    """Intern immutable runs of rows and evict complete snapshots under both limits."""
    from collections import OrderedDict, namedtuple
    from threading import RLock
    info = namedtuple("CacheInfo", "hits misses maxsize currsize")
    lock = RLock()
    entries, pool = OrderedDict(), {}
    hits = misses = retained = 0

    def cached(snapshot):
        return lookup(p10_7f_pages(snapshot))

    class PageKey(tuple):
        """Hash once for both lookup and recency updates. Equality compares every row."""
        def __hash__(self):
            return self.saved

    def lookup(key):
        nonlocal hits, misses, retained
        key = PageKey(key)
        key.saved = tuple.__hash__(key)
        with lock:
            value = entries.get(key)
            if value is not None:
                hits += 1
                entries.move_to_end(key)
                return value
            misses += 1
            snapshot = tuple(row for page in key for row in page)
            value = p10_2m_uncached(snapshot)
            if len(snapshot) > budget:
                return value
            # Serialization rejects duplicate paths before any retained
            # references change. Each nonempty page occurs at most once.
            canonical = []
            for page in key:
                ref = pool.get(page)
                if ref is None:
                    ref = pool[page] = [page, 0]
                    retained += len(page)
                ref[1] += 1
                canonical.append(ref[0])
            while len(entries) >= slots or retained > budget:
                expired, _ = entries.popitem(last=False)
                for page in expired:
                    ref = pool[page]
                    ref[1] -= 1
                    if not ref[1]:
                        del pool[page]
                        retained -= len(page)
            stored = PageKey(canonical)
            stored.saved = key.saved
            entries[stored] = value
            return value

    def clear():
        nonlocal hits, misses, retained
        with lock:
            entries.clear()
            pool.clear()
            hits = misses = retained = 0

    def status():
        with lock:
            return info(hits, misses, slots, len(entries))

    def usage():
        with lock:
            return retained, sum(len(page) for key in entries for page in key)

    cached.lookup = lookup
    cached.cache_clear = clear
    cached.cache_info = status
    cached.usage = usage
    return cached


p10_2m_cached = p10_7f_tree_cache(P10_6_CACHE_SLOTS, P10_7F_ROW_BUDGET)


def p10_2m_uncached(rows):
    """Independent Git tree serialization of regular tracked paths."""
    root = {}
    seen = set()
    for path, mode, oid in rows:
        assert path not in seen and mode in {"100644", "100755"}
        seen.add(path)
        parts = path.split("/")
        assert all(parts) and len(oid) == 40
        folder = root
        for part in parts[:-1]:
            folder = folder.setdefault(part, {})
            assert isinstance(folder, dict)
        assert parts[-1] not in folder
        folder[parts[-1]] = (mode, oid)
    def hash_folder(folder):
        payload = bytearray()
        for name, value in sorted(folder.items(), key=lambda item:
                                  item[0].encode("utf-8", "surrogateescape") +
                                  (b"/" if isinstance(item[1], dict) else b"")):
            mode, oid = ("40000", hash_folder(value)) if isinstance(value, dict) else value
            payload.extend(mode.encode("ascii") + b" " + name.encode("utf-8", "surrogateescape")
                           + b"\0" + bytes.fromhex(oid))
        return hashlib.sha1(b"tree " + str(len(payload)).encode("ascii") + b"\0" + payload).hexdigest()
    return hash_folder(root)


def tree_rows():
    raw = git(ROOT, "ls-tree", "-r", "-z", "--full-tree", "HEAD")
    rows = []
    for line in raw.split(b"\0"):
        if not line:
            continue
        header, path = line.split(b"\t", 1)
        mode, kind, oid = header.decode("ascii").split()
        assert kind == "blob" and mode in {"100644", "100755"}
        rows.append([path.decode("utf-8", "surrogateescape"), mode, oid])
    assert len({r[0] for r in rows}) == len(rows)
    return sorted(rows)


def restore_rows(rows, originals, additions):
    by_path = {r[0]: r for r in rows}
    assert len(by_path) == len(rows)
    assert set(originals) | additions <= set(by_path)
    assert not (set(originals) & additions)
    for path in set(originals) | additions:
        assert by_path[path][1] == "100644", path
    for path, oid in originals.items():
        assert by_path[path][2] != oid, path
        by_path[path] = [path, "100644", oid]
    for path in additions:
        del by_path[path]
    return sorted(by_path.values())


def reconstruct(rows, originals, additions, expected_tree):
    result = git_tree(restore_rows(rows, originals, additions))
    assert result == expected_tree
    return result


R4_2A_ENGINE_PATH = "audit_engine/semantic_audit/graph/analysis/engine.py"
R4_2A_HISTORICAL_ENGINE_BLOB = "ffd87a826eb67fe40f6a9a25d2b501410bc38511"
R4_2A_CURRENT_ENGINE_BLOB = "d3b30d6cf52cb8160eb936c9be0f5b8d6679b44c"


P6F4B_ENGINE_BLOB = "8f45666ca9423bc621026a464022da0d3e4ce636"
P6F4B_ENGINE_MIGRATION = "docs/audit-engine/regression-campaign/p6f4b-engine-migration.json"
P6F4B_ENGINE_MIGRATION_BLOB = "f9f890216366c87d613d09ae7112d0bad79a1841"


def p6f4b_inverse_engine(raw, manifest_raw=None):
    """Exact source migration before the existing R4.2a historical inverse."""
    if manifest_raw is None:
        manifest_raw = (ROOT / P6F4B_ENGINE_MIGRATION).read_bytes()
    assert blob_id(manifest_raw) == P6F4B_ENGINE_MIGRATION_BLOB
    record = json.loads(manifest_raw)
    assert record["schema"] == "oi10-p6f4b-engine-migration/v1"
    assert record["historical_commit"] == "272ea21b707c1e84ad89cd6d2c9a909abc538684"
    assert record["path"] == R4_2A_ENGINE_PATH
    assert record["historical_blob"] == R4_2A_CURRENT_ENGINE_BLOB
    assert record["current_blob"] == P6F4B_ENGINE_BLOB == blob_id(raw)
    restored = raw
    for edit in reversed(record["edits"]):
        before, after = edit["old"].encode(), edit["new"].encode()
        assert restored.count(after) == 1
        restored = restored.replace(after, before, 1)
    assert blob_id(restored) == R4_2A_CURRENT_ENGINE_BLOB
    forward = restored
    for edit in record["edits"]:
        before, after = edit["old"].encode(), edit["new"].encode()
        assert forward.count(before) == 1
        forward = forward.replace(before, after, 1)
    assert forward == raw
    return restored


def r4_2a_inverse_engine(raw):
    """Undo only the measured R4.2a analyzer ownership/close change.

    Validate exact current bytes, exact lifecycle wrapper and historical blob.
    No historical object or network access required.
    """
    if blob_id(raw) == P6F4B_ENGINE_BLOB:
        raw = p6f4b_inverse_engine(raw)
    assert blob_id(raw) == R4_2A_CURRENT_ENGINE_BLOB
    start = raw.index(b"        try:\n            self.graph = self.traversal_engine.graph")
    end = raw.index(b"\n    def _assert_snapshot_unchanged", start)
    wrapper = raw[start:end]
    assert wrapper == "        try:\n            self.graph = self.traversal_engine.graph\n            self._analyzers = {\n                QueryType.STRUCTURAL: StructuralAnalyzer(self.graph, traversal_engine=self.traversal_engine),\n                QueryType.DEPENDENCY: DependencyAnalyzer(self.graph, traversal_engine=self.traversal_engine),\n                QueryType.PATH: PathAnalyzer(self.graph, traversal_engine=self.traversal_engine),\n                QueryType.IMPACT: ImpactAnalyzer(self.graph, traversal_engine=self.traversal_engine),\n            }\n        except BaseException:\n            self.close()\n            raise\n\n    def close(self) -> None:\n        \"\"\"Release resources of the engine-owned traversal, if closable.\n\n        This does not publish or alter any analysis record. Callers must not\n        reuse a closed resource-owning traversal.\n        \"\"\"\n        close = getattr(self.traversal_engine, \"close\", None)\n        if callable(close):\n            close()\n".encode("ascii")
    inner = wrapper[len(b"        try:\n"):wrapper.index(b"\n        except BaseException:")]
    lines = inner.split(b"\n")
    assert all(not line or line.startswith(b"    ") for line in lines)
    restored = raw[:start] + b"\n".join(line[4:] if line else line for line in lines) + b"\n" + raw[end:]
    assert blob_id(restored) == R4_2A_HISTORICAL_ENGINE_BLOB
    return restored


def c09_5_predecessor_rows(rows):
    assert {p:h for p,mode,h in rows}.get(C09_5_MANIFEST)==C09_5_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in {P10_7H_WORKFLOW:c09_5_manifest()["workflow"]}.items())
    assert all(current.get(p) == h for p,h in c09_5_manifest()["after"].items())
    restored=restore_rows(rows,C09_5_ORIGINALS,C09_5_ADDITIONS)
    assert len(restored)==3154 and git_tree(restored)=="bf0ecfe9d8ad994473356be008bb1322f861cad5"
    return restored


def c09_5_manifest():
    data=(ROOT/C09_5_MANIFEST).read_bytes()
    assert blob_id(data)==C09_5_BLOB
    return json.loads(data)


def c09_5_parent_doc(path,rows):
    n,old,tail=c09_5_manifest()["prefixes"][path]
    raw=(ROOT/path).read_bytes()
    assert blob_id(raw)=={p:h for p,mode,h in rows}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==C09_5_ORIGINALS[path]
    return raw[:n]


def c09_4_predecessor_rows(rows):
    rows=c09_5_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(C09_4_MANIFEST)==C09_4_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in {P10_7H_WORKFLOW:c09_4_manifest()["workflow"]}.items())
    assert all(current.get(p) == h for p,h in c09_4_manifest()["after"].items())
    restored=restore_rows(rows,C09_4_ORIGINALS,C09_4_ADDITIONS)
    assert len(restored)==3152 and git_tree(restored)=="06ec11a4aff48e041f5cefd10e8a1176fc10407f"
    return restored


def c09_4_manifest():
    data=(ROOT/C09_4_MANIFEST).read_bytes()
    assert blob_id(data)==C09_4_BLOB
    return json.loads(data)


def c09_4_parent_doc(path,rows):
    n,old,tail=c09_4_manifest()["prefixes"][path]
    raw=c09_5_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in c09_5_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==C09_4_ORIGINALS[path]
    return raw[:n]


def c09_1a_predecessor_rows(rows):
    rows=c09_4_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(C09_1A_MANIFEST)==C09_1A_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in {P10_7H_WORKFLOW:c09_1a_manifest()["workflow"]}.items())
    restored=restore_rows(rows,C09_1A_ORIGINALS,C09_1A_ADDITIONS)
    assert len(restored)==3150 and git_tree(restored)=="99e1698d9c1df7efa908c77b407fe73e4343df39"
    return restored


def c09_1a_manifest():
    data=(ROOT/C09_1A_MANIFEST).read_bytes()
    assert blob_id(data)==C09_1A_BLOB
    return json.loads(data)


def c09_1a_parent_doc(path,rows):
    n,old,tail=c09_1a_manifest()["prefixes"][path]
    raw=c09_4_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in c09_4_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==C09_1A_ORIGINALS[path]
    return raw[:n]


def c09_1_predecessor_rows(rows):
    rows=c09_1a_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(C09_1_MANIFEST)==C09_1_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in {P10_7H_WORKFLOW:c09_1_manifest()["workflow"]}.items())
    restored=restore_rows(rows,C09_1_ORIGINALS,C09_1_ADDITIONS)
    assert len(restored)==3148 and git_tree(restored)=="db34ff19d30ec5206ffc830b95d95abf9cce5760"
    return restored


def c09_1_manifest():
    data=(ROOT/C09_1_MANIFEST).read_bytes()
    assert blob_id(data)==C09_1_BLOB
    return json.loads(data)


def c09_1_parent_doc(path,rows):
    n,old,tail=c09_1_manifest()["prefixes"][path]
    raw=c09_1a_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in c09_1a_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==C09_1_ORIGINALS[path]
    return raw[:n]


def p10_accept_predecessor_rows(rows):
    rows=c09_1_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_ACCEPT_MANIFEST)==P10_ACCEPT_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in {P10_7H_WORKFLOW:p10_accept_manifest()["workflow"]}.items())
    restored=restore_rows(rows,P10_ACCEPT_ORIGINALS,P10_ACCEPT_ADDITIONS)
    assert len(restored)==3146 and git_tree(restored)=="f4c431ecd454b2d3cc6cb1ee0da7793ffe162d42"
    return restored


def p10_accept_manifest():
    data=(ROOT/P10_ACCEPT_MANIFEST).read_bytes()
    assert blob_id(data)==P10_ACCEPT_BLOB
    return json.loads(data)


def p10_accept_parent_doc(path,rows):
    n,old,tail=p10_accept_manifest()["prefixes"][path]
    raw=c09_1_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in c09_1_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_ACCEPT_ORIGINALS[path]
    return raw[:n]


def p10_8_predecessor_rows(rows):
    rows=p10_accept_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_8_MANIFEST)==P10_8_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in {P10_7H_WORKFLOW:p10_8_manifest()["workflow"]}.items())
    restored=restore_rows(rows,P10_8_ORIGINALS,P10_8_ADDITIONS)
    assert len(restored)==3144 and git_tree(restored)=="d71477adeb6f9868564e0773fcf8a5e0c40ebe7c"
    return restored


def p10_8_manifest():
    data=(ROOT/P10_8_MANIFEST).read_bytes()
    assert blob_id(data)==P10_8_BLOB
    return json.loads(data)


def p10_8_parent_doc(path,rows):
    n,old,tail=p10_8_manifest()["prefixes"][path]
    raw=p10_accept_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_accept_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_8_ORIGINALS[path]
    return raw[:n]


def p10_7h_predecessor_rows(rows):
    rows=p10_8_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_7H_MANIFEST)==P10_7H_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in {P10_7H_WORKFLOW:p10_7h_manifest()["workflow"]}.items())
    restored=restore_rows(rows,P10_7H_ORIGINALS,P10_7H_ADDITIONS)
    assert len(restored)==3142 and git_tree(restored)=="5b93436d4194210057b4cc86d65b653b67959a89"
    return restored


def p10_7h_manifest():
    data=(ROOT/P10_7H_MANIFEST).read_bytes()
    assert blob_id(data)==P10_7H_BLOB
    return json.loads(data)


def p10_7h_parent_doc(path,rows):
    n,old,tail=p10_7h_manifest()["prefixes"][path]
    raw=p10_8_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_8_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_7H_ORIGINALS[path]
    return raw[:n]


def p10_7g_predecessor_rows(rows):
    rows=p10_7h_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_7G_MANIFEST)==P10_7G_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in {P10_7G_WORKFLOW:p10_7g_manifest()["workflow"]}.items())
    restored=restore_rows(rows,P10_7G_ORIGINALS,P10_7G_ADDITIONS)
    assert len(restored)==3140 and git_tree(restored)=="4bb5c07b5628f0241a7d286da5404e2309c0d6dc"
    return restored


def p10_7g_manifest():
    data=(ROOT/P10_7G_MANIFEST).read_bytes()
    assert blob_id(data)==P10_7G_BLOB
    return json.loads(data)


def p10_7g_parent_doc(path,rows):
    n,old,tail=p10_7g_manifest()["prefixes"][path]
    raw=p10_7h_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_7h_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_7G_ORIGINALS[path]
    return raw[:n]


def p10_7f_predecessor_rows(rows):
    rows=p10_7g_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_7F_MANIFEST)==P10_7F_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in {P10_7F_WORKFLOW:p10_7f_manifest()["workflow"]}.items())
    restored=restore_rows(rows,P10_7F_ORIGINALS,P10_7F_ADDITIONS)
    assert len(restored)==3138 and git_tree(restored)=="2d4beffe980811236a55b453546dd1e78dac76cd"
    return restored


def p10_7f_manifest():
    data=(ROOT/P10_7F_MANIFEST).read_bytes()
    assert blob_id(data)==P10_7F_BLOB
    return json.loads(data)


def p10_7f_parent_doc(path,rows):
    n,old,tail=p10_7f_manifest()["prefixes"][path]
    raw=p10_7g_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_7g_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_7F_ORIGINALS[path]
    return raw[:n]


def p10_7e_predecessor_rows(rows):
    rows=p10_7f_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_7E_MANIFEST)==P10_7E_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in {P10_7E_WORKFLOW:p10_7e_manifest()["workflow"]}.items())
    restored=restore_rows(rows,P10_7E_ORIGINALS,P10_7E_ADDITIONS)
    assert len(restored)==3136 and git_tree(restored)=="77171510942195c5bd8f497b45f68aa3a1151442"
    return restored


def p10_7e_manifest():
    data=(ROOT/P10_7E_MANIFEST).read_bytes()
    assert blob_id(data)==P10_7E_BLOB
    return json.loads(data)


def p10_7e_parent_doc(path,rows):
    n,old,tail=p10_7e_manifest()["prefixes"][path]
    raw=p10_7f_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_7f_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_7E_ORIGINALS[path]
    return raw[:n]


def p10_7d1_predecessor_rows(rows):
    rows=p10_7e_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_7D1_MANIFEST)==P10_7D1_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in p10_7d1_manifest()["after"].items())
    restored=restore_rows(rows,P10_7D1_ORIGINALS,P10_7D1_ADDITIONS)
    assert len(restored)==3134 and git_tree(restored)=="a8cfa22da463dadb0cc7810eef3308021d1abc91"
    return restored


def p10_7d1_manifest():
    data=(ROOT/P10_7D1_MANIFEST).read_bytes()
    assert blob_id(data)==P10_7D1_BLOB
    return json.loads(data)


def p10_7d1_parent_doc(path,rows):
    n,old,tail=p10_7d1_manifest()["prefixes"][path]
    raw=p10_7e_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_7e_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_7D1_ORIGINALS[path]
    return raw[:n]


def p10_7d_predecessor_rows(rows):
    rows=p10_7d1_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_7D_MANIFEST)==P10_7D_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in p10_7d_manifest()["after"].items())
    restored=restore_rows(rows,P10_7D_ORIGINALS,P10_7D_ADDITIONS)
    assert len(restored)==3132 and git_tree(restored)=="b8fd37e6769324459ee109c8fe6fa830bf8e384d"
    return restored


def p10_7d_manifest():
    data=(ROOT/P10_7D_MANIFEST).read_bytes()
    assert blob_id(data)==P10_7D_BLOB
    return json.loads(data)


def p10_7d_parent_doc(path,rows):
    n,old,tail=p10_7d_manifest()["prefixes"][path]
    raw=p10_7d1_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_7d1_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_7D_ORIGINALS[path]
    return raw[:n]


def p10_7c_predecessor_rows(rows):
    rows=p10_7d_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_7C_MANIFEST)==P10_7C_BLOB
    restored=restore_rows(rows,P10_7C_ORIGINALS,P10_7C_ADDITIONS)
    assert len(restored)==3130 and git_tree(restored)=="715604ca91d8ddf663a44b26340c3755e6193f77"
    return restored


def p10_7c_manifest():
    data=(ROOT/P10_7C_MANIFEST).read_bytes()
    assert blob_id(data)==P10_7C_BLOB
    return json.loads(data)


def p10_7c_parent_doc(path,rows):
    n,old,tail=p10_7c_manifest()["prefixes"][path]
    raw=p10_7d_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_7d_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_7C_ORIGINALS[path]
    return raw[:n]


def p10_7b_predecessor_rows(rows):
    rows=p10_7c_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_7B_MANIFEST)==P10_7B_BLOB
    restored=restore_rows(rows,P10_7B_ORIGINALS,P10_7B_ADDITIONS)
    assert len(restored)==3126 and git_tree(restored)=="48c50202e369aed4b950c1972d4670f3823346d4"
    return restored


def p10_7b_manifest():
    data=(ROOT/P10_7B_MANIFEST).read_bytes()
    assert blob_id(data)==P10_7B_BLOB
    return json.loads(data)


def p10_7b_parent_doc(path,rows):
    n,old,tail=p10_7b_manifest()["prefixes"][path]
    raw=p10_7c_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_7c_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_7B_ORIGINALS[path]
    return raw[:n]


def p10_7a1_predecessor_rows(rows):
    rows=p10_7b_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_7A1_MANIFEST)==P10_7A1_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in p10_7a1_manifest()["after"].items())
    restored=restore_rows(rows,P10_7A1_ORIGINALS,P10_7A1_ADDITIONS)
    assert len(restored)==3124 and git_tree(restored)=="19b0bbcfad4460301b69a7320f066631fb088832"
    return restored


def p10_7a1_manifest():
    data=(ROOT/P10_7A1_MANIFEST).read_bytes()
    assert blob_id(data)==P10_7A1_BLOB
    return json.loads(data)


def p10_7a1_parent_doc(path,rows):
    n,old,tail=p10_7a1_manifest()["prefixes"][path]
    raw=p10_7b_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_7b_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_7A1_ORIGINALS[path]
    return raw[:n]


def p10_7a_predecessor_rows(rows):
    rows=p10_7a1_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_7A_MANIFEST)==P10_7A_BLOB
    current = {p:h for p,_,h in rows}
    assert all(current.get(p) == h for p,h in p10_7a_manifest()["after"].items())
    restored=restore_rows(rows,P10_7A_ORIGINALS,P10_7A_ADDITIONS)
    assert len(restored)==3120 and git_tree(restored)=="d02b4f42ffae5e5f8b2bd7a93da102f309a0901b"
    return restored


def p10_7a_manifest():
    data=(ROOT/P10_7A_MANIFEST).read_bytes()
    assert blob_id(data)==P10_7A_BLOB
    return json.loads(data)


def p10_7a_parent_doc(path,rows):
    n,old,tail=p10_7a_manifest()["prefixes"][path]
    raw=p10_7a1_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_7a1_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_7A_ORIGINALS[path]
    return raw[:n]


def p10_7_predecessor_rows(rows):
    rows=p10_7a_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_7_MANIFEST)==P10_7_BLOB
    restored=restore_rows(rows,P10_7_ORIGINALS,P10_7_ADDITIONS)
    assert len(restored)==3117 and git_tree(restored)=="a81a10bbc467887dc05bff4a2321839ab26ed546"
    return restored


def p10_7_manifest():
    data=(ROOT/P10_7_MANIFEST).read_bytes()
    assert blob_id(data)==P10_7_BLOB
    return json.loads(data)


def p10_7_parent_doc(path,rows):
    n,old,tail=p10_7_manifest()["prefixes"][path]
    raw=p10_7a_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_7a_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_7_ORIGINALS[path]
    return raw[:n]


def p10_6_predecessor_rows(rows):
    rows=p10_7_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_6_MANIFEST)==P10_6_BLOB
    restored=restore_rows(rows,P10_6_ORIGINALS,P10_6_ADDITIONS)
    assert len(restored)==3115 and git_tree(restored)=="38d4900d4cd6bb709b94259bba1e603b53813b1b"
    return restored


def p10_6_manifest():
    data=(ROOT/P10_6_MANIFEST).read_bytes()
    assert blob_id(data)==P10_6_BLOB
    return json.loads(data)


def p10_6_parent_doc(path,rows):
    n,old,tail=p10_6_manifest()["prefixes"][path]
    raw=p10_7_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_7_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_6_ORIGINALS[path]
    return raw[:n]


def p10_4b_predecessor_rows(rows):
    rows=p10_6_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_4B_MANIFEST)==P10_4B_BLOB
    current = {p:h for p,mode,h in rows}
    assert all(current.get(p) == oid for p,oid in p10_4b_manifest()["after"].items())
    restored=restore_rows(rows,P10_4B_ORIGINALS,P10_4B_ADDITIONS)
    assert len(restored)==3113 and git_tree(restored)=="709415fe3a88c31e7f9e112b92f9183211f32b44"
    return restored


def p10_4b_manifest():
    data=(ROOT/P10_4B_MANIFEST).read_bytes()
    assert blob_id(data)==P10_4B_BLOB
    return json.loads(data)


def p10_4b_parent_doc(path,rows):
    n,old,tail=p10_4b_manifest()["prefixes"][path]
    raw=p10_6_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_6_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_4B_ORIGINALS[path]
    return raw[:n]


def p10_4a_predecessor_rows(rows):
    rows=p10_4b_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_4A_MANIFEST)==P10_4A_BLOB
    current = {p:h for p,mode,h in rows}
    assert all(current.get(p) == oid for p,oid in p10_4a_manifest()["after"].items())
    restored=restore_rows(rows,P10_4A_ORIGINALS,P10_4A_ADDITIONS)
    assert len(restored)==3111 and git_tree(restored)=="ab5612850e4afb784069aae1af5f8983bf5209b9"
    return restored


def p10_4a_manifest():
    data=(ROOT/P10_4A_MANIFEST).read_bytes()
    assert blob_id(data)==P10_4A_BLOB
    return json.loads(data)


def p10_4a_parent_doc(path,rows):
    n,old,tail=p10_4a_manifest()["prefixes"][path]
    raw=p10_4b_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_4b_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_4A_ORIGINALS[path]
    return raw[:n]


def p10_3b_predecessor_rows(rows):
    rows=p10_4a_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_3B_MANIFEST)==P10_3B_BLOB
    current = {p:h for p,mode,h in rows}
    assert all(current.get(p) == oid for p,oid in p10_3b_manifest()["after"].items())
    restored=restore_rows(rows,P10_3B_ORIGINALS,P10_3B_ADDITIONS)
    assert len(restored)==3109 and git_tree(restored)=="cde2fd847b7ffb5af8bfb288015eee914cdf0ac1"
    return restored


def p10_3b_manifest():
    data=(ROOT/P10_3B_MANIFEST).read_bytes()
    assert blob_id(data)==P10_3B_BLOB
    return json.loads(data)


def p10_3b_parent_doc(path,rows):
    n,old,tail=p10_3b_manifest()["prefixes"][path]
    raw=p10_4a_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_4a_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_3B_ORIGINALS[path]
    return raw[:n]


def p10_3a_predecessor_rows(rows):
    rows=p10_3b_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_3A_MANIFEST)==P10_3A_BLOB
    current = {p:h for p,mode,h in rows}
    assert all(current.get(p) == oid for p,oid in p10_3a_manifest()["after"].items())
    restored=restore_rows(rows,P10_3A_ORIGINALS,P10_3A_ADDITIONS)
    assert len(restored)==3107 and git_tree(restored)=="b6cf4ec48031ac9ae1fd7598405a0723ca975b6e"
    return restored


def p10_3a_manifest():
    data=(ROOT/P10_3A_MANIFEST).read_bytes()
    assert blob_id(data)==P10_3A_BLOB
    return json.loads(data)


def p10_3a_parent_doc(path,rows):
    n,old,tail=p10_3a_manifest()["prefixes"][path]
    raw=p10_3b_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_3b_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_3A_ORIGINALS[path]
    return raw[:n]


def p10_3_predecessor_rows(rows):
    rows=p10_3a_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_3_MANIFEST)==P10_3_BLOB
    restored=restore_rows(rows,P10_3_ORIGINALS,P10_3_ADDITIONS)
    assert len(restored)==3105 and git_tree(restored)=="a2d70d586fa7c79bf9ce5124aadf4368a4924755"
    return restored


def p10_3_manifest():
    data=(ROOT/P10_3_MANIFEST).read_bytes()
    assert blob_id(data)==P10_3_BLOB
    return json.loads(data)


def p10_3_parent_doc(path,rows):
    n,old,tail=p10_3_manifest()["prefixes"][path]
    raw=p10_3a_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_3a_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_3_ORIGINALS[path]
    return raw[:n]


def p10_2m_predecessor_rows(rows):
    rows=p10_3_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2M_MANIFEST)==P10_2M_BLOB
    restored=restore_rows(rows,P10_2M_ORIGINALS,P10_2M_ADDITIONS)
    assert len(restored)==3103 and git_tree(restored)=="b8b2d7cca00902b8cb2f0c29ac22847249bc6628"
    return restored


def p10_2m_manifest():
    data=(ROOT/P10_2M_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2M_BLOB
    return json.loads(data)


def p10_2m_parent_doc(path,rows):
    n,old,tail=p10_2m_manifest()["prefixes"][path]
    raw=p10_3_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_3_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2M_ORIGINALS[path]
    return raw[:n]


def p10_2l1_predecessor_rows(rows):
    rows=p10_2m_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2L1_MANIFEST)==P10_2L1_BLOB
    assert {p:h for p,mode,h in rows}.get(P9_2A_OI10) == p10_2l1_manifest()["replay"]["after"]
    restored=restore_rows(rows,P10_2L1_ORIGINALS,P10_2L1_ADDITIONS)
    assert len(restored)==3101 and git_tree(restored)=="2d17af7d62014e27d616581b319a60dd15e1e0a9"
    return restored


def p10_2l1_manifest():
    data=(ROOT/P10_2L1_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2L1_BLOB
    return json.loads(data)


def p10_2l1_parent_doc(path,rows):
    n,old,tail=p10_2l1_manifest()["prefixes"][path]
    raw=p10_2m_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2m_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2L1_ORIGINALS[path]
    return raw[:n]


def p10_2l_predecessor_rows(rows):
    rows=p10_2l1_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2L_MANIFEST)==P10_2L_BLOB
    restored=restore_rows(rows,P10_2L_ORIGINALS,P10_2L_ADDITIONS)
    assert len(restored)==3099 and git_tree(restored)=="15e1e4bbe51cd6c7a850bbd648ea8a3f90a98679"
    return restored


def p10_2l_manifest():
    data=(ROOT/P10_2L_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2L_BLOB
    return json.loads(data)


def p10_2l_parent_doc(path,rows):
    n,old,tail=p10_2l_manifest()["prefixes"][path]
    raw=p10_2l1_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2l1_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2L_ORIGINALS[path]
    return raw[:n]


def p10_2k2_predecessor_rows(rows):
    rows=p10_2l_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2K2_MANIFEST)==P10_2K2_BLOB
    current={p:h for p,mode,h in rows}
    assert all(current.get(p)==oid for p,oid in p10_2k2_manifest()["after"].items())
    restored=restore_rows(rows,P10_2K2_ORIGINALS,P10_2K2_ADDITIONS)
    assert len(restored)==3097 and git_tree(restored)=="b3c5aaca3dfd75f45a69fa4dec3ca5e597d44a62"
    return restored


def p10_2k2_manifest():
    data=(ROOT/P10_2K2_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2K2_BLOB
    return json.loads(data)


def p10_2k2_parent_doc(path,rows):
    n,old,tail=p10_2k2_manifest()["prefixes"][path]
    raw=p10_2l_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2l_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2K2_ORIGINALS[path]
    return raw[:n]


def p10_2k1_predecessor_rows(rows):
    rows=p10_2k2_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2K1_MANIFEST)==P10_2K1_BLOB
    current={p:h for p,mode,h in rows}
    assert all(current.get(p)==oid for p,oid in p10_2k1_manifest()["after"].items())
    restored=restore_rows(rows,P10_2K1_ORIGINALS,P10_2K1_ADDITIONS)
    assert len(restored)==3095 and git_tree(restored)=="35a8d388a06fb3b965ba2a5d0f9b86753126da16"
    return restored


def p10_2k1_manifest():
    data=(ROOT/P10_2K1_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2K1_BLOB
    return json.loads(data)


def p10_2k1_parent_doc(path,rows):
    n,old,tail=p10_2k1_manifest()["prefixes"][path]
    raw=p10_2k2_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2k2_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2K1_ORIGINALS[path]
    return raw[:n]


def p10_2k_predecessor_rows(rows):
    rows=p10_2k1_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2K_MANIFEST)==P10_2K_BLOB
    current={p:h for p,mode,h in rows}
    assert all(current.get(p)==oid for p,oid in p10_2k_manifest()["after"].items())
    restored=restore_rows(rows,P10_2K_ORIGINALS,P10_2K_ADDITIONS)
    assert len(restored)==3093 and git_tree(restored)=="591f03a7733324bccf921f729612202c3ce39236"
    return restored


def p10_2k_manifest():
    data=(ROOT/P10_2K_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2K_BLOB
    return json.loads(data)


def p10_2k_parent_doc(path,rows):
    n,old,tail=p10_2k_manifest()["prefixes"][path]
    raw=p10_2k1_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2k1_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2K_ORIGINALS[path]
    return raw[:n]


def p10_2j_predecessor_rows(rows):
    rows=p10_2k_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2J_MANIFEST)==P10_2J_BLOB
    restored=restore_rows(rows,P10_2J_ORIGINALS,P10_2J_ADDITIONS)
    assert len(restored)==3091 and git_tree(restored)=="4295fe5d0fdc816b2554eb795aee874ef889eb31"
    return restored


def p10_2j_manifest():
    data=(ROOT/P10_2J_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2J_BLOB
    return json.loads(data)


def p10_2j_parent_doc(path,rows):
    n,old,tail=p10_2j_manifest()["prefixes"][path]
    raw=p10_2k_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2k_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2J_ORIGINALS[path]
    return raw[:n]


def p10_2i4_predecessor_rows(rows):
    rows=p10_2j_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2I4_MANIFEST)==P10_2I4_BLOB
    restored=restore_rows(rows,P10_2I4_ORIGINALS,P10_2I4_ADDITIONS)
    assert len(restored)==3089 and git_tree(restored)=="020598802745cfe13628c8ad5f93b378b0d34360"
    return restored


def p10_2i4_manifest():
    data=(ROOT/P10_2I4_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2I4_BLOB
    return json.loads(data)


def p10_2i4_parent_doc(path,rows):
    n,old,tail=p10_2i4_manifest()["prefixes"][path]
    raw=p10_2j_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2j_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2I4_ORIGINALS[path]
    return raw[:n]


def p10_2h1_predecessor_rows(rows):
    rows=p10_2i4_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2H1_MANIFEST)==P10_2H1_BLOB
    current={p:h for p,mode,h in rows}
    assert all(current.get(p)==oid for p,oid in p10_2h1_manifest()["after"].items())
    restored=restore_rows(rows,P10_2H1_ORIGINALS,P10_2H1_ADDITIONS)
    assert len(restored)==3087 and git_tree(restored)=="fcaa9f2d051dd840f8478a0d16e775634e314bb1"
    return restored


def p10_2h1_manifest():
    data=(ROOT/P10_2H1_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2H1_BLOB
    return json.loads(data)


def p10_2h1_parent_doc(path,rows):
    n,old,tail=p10_2h1_manifest()["prefixes"][path]
    raw=p10_2i4_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2i4_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2H1_ORIGINALS[path]
    return raw[:n]


def p10_2h_predecessor_rows(rows):
    rows=p10_2h1_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2H_MANIFEST)==P10_2H_BLOB
    restored=restore_rows(rows,P10_2H_ORIGINALS,P10_2H_ADDITIONS)
    assert len(restored)==3085 and git_tree(restored)=="bdba1569f191832464b37ccbf975260992dd1e2d"
    return restored


def p10_2h_manifest():
    data=(ROOT/P10_2H_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2H_BLOB
    return json.loads(data)


def p10_2h_parent_doc(path,rows):
    n,old,tail=p10_2h_manifest()["prefixes"][path]
    raw=p10_2h1_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2h1_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2H_ORIGINALS[path]
    return raw[:n]


def p10_2g_predecessor_rows(rows):
    rows=p10_2h_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2G_MANIFEST)==P10_2G_BLOB
    restored=restore_rows(rows,P10_2G_ORIGINALS,P10_2G_ADDITIONS)
    assert len(restored)==3083 and git_tree(restored)=="36e1ba0e658d0143e9f8d0f1c444a5625b92aab2"
    return restored


def p10_2g_manifest():
    data=(ROOT/P10_2G_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2G_BLOB
    return json.loads(data)


def p10_2g_parent_doc(path,rows):
    n,old,tail=p10_2g_manifest()["prefixes"][path]
    raw=p10_2h_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2h_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2G_ORIGINALS[path]
    return raw[:n]


def p10_2f_predecessor_rows(rows):
    rows=p10_2g_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2F_MANIFEST)==P10_2F_BLOB
    restored=restore_rows(rows,P10_2F_ORIGINALS,P10_2F_ADDITIONS)
    assert len(restored)==3081 and git_tree(restored)=="d8f86c718214b612ea97b63ab242b28d382c5f9a"
    return restored


def p10_2f_manifest():
    data=(ROOT/P10_2F_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2F_BLOB
    return json.loads(data)


def p10_2f_parent_doc(path,rows):
    n,old,tail=p10_2f_manifest()["prefixes"][path]
    raw=p10_2g_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2g_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2F_ORIGINALS[path]
    return raw[:n]


def p10_2e_predecessor_rows(rows):
    rows=p10_2f_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2E_MANIFEST)==P10_2E_BLOB
    restored=restore_rows(rows,P10_2E_ORIGINALS,P10_2E_ADDITIONS)
    assert len(restored)==3079 and git_tree(restored)=="9f8c00bc145a744a3da13aa4e30144696849730a"
    return restored


def p10_2e_manifest():
    data=(ROOT/P10_2E_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2E_BLOB
    return json.loads(data)


def p10_2e_parent_doc(path,rows):
    n,old,tail=p10_2e_manifest()["prefixes"][path]
    raw=p10_2f_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2f_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2E_ORIGINALS[path]
    return raw[:n]


def p10_2d_predecessor_rows(rows):
    rows=p10_2e_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2D_MANIFEST)==P10_2D_BLOB
    restored=restore_rows(rows,P10_2D_ORIGINALS,P10_2D_ADDITIONS)
    assert len(restored)==3077 and git_tree(restored)=="0b5d1851e5b52fb76a7afeba12e5e12c6f8590fc"
    return restored


def p10_2d_manifest():
    data=(ROOT/P10_2D_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2D_BLOB
    return json.loads(data)


def p10_2d_parent_doc(path,rows):
    n,old,tail=p10_2d_manifest()["prefixes"][path]
    raw=p10_2e_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2e_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2D_ORIGINALS[path]
    return raw[:n]


def p10_2c_predecessor_rows(rows):
    rows=p10_2d_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2C_MANIFEST)==P10_2C_BLOB
    restored=restore_rows(rows,P10_2C_ORIGINALS,P10_2C_ADDITIONS)
    assert len(restored)==3075 and git_tree(restored)=="58c913db8b3004de0a92ceac75242e84ab9305cd"
    return restored


def p10_2c_manifest():
    data=(ROOT/P10_2C_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2C_BLOB
    return json.loads(data)


def p10_2c_parent_doc(path,rows):
    n,old,tail=p10_2c_manifest()["prefixes"][path]
    raw=p10_2d_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2d_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2C_ORIGINALS[path]
    return raw[:n]


def p10_2b_predecessor_rows(rows):
    rows=p10_2c_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2B_MANIFEST)==P10_2B_BLOB
    restored=restore_rows(rows,P10_2B_ORIGINALS,P10_2B_ADDITIONS)
    assert len(restored)==3073 and git_tree(restored)=="72e5ce53a011b209154a5296fb05d6539cd0026f"
    return restored


def p10_2b_manifest():
    data=(ROOT/P10_2B_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2B_BLOB
    return json.loads(data)


def p10_2b_parent_doc(path,rows):
    n,old,tail=p10_2b_manifest()["prefixes"][path]
    raw=p10_2c_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2c_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2B_ORIGINALS[path]
    return raw[:n]


def p10_2a_predecessor_rows(rows):
    rows=p10_2b_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2A_MANIFEST)==P10_2A_BLOB
    restored=restore_rows(rows,P10_2A_ORIGINALS,P10_2A_ADDITIONS)
    assert len(restored)==3071 and git_tree(restored)=="caaa80d05319b4953e27299dc580dd675ef377ba"
    return restored


def p10_2a_manifest():
    data=(ROOT/P10_2A_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2A_BLOB
    return json.loads(data)


def p10_2a_parent_doc(path,rows):
    n,old,tail=p10_2a_manifest()["prefixes"][path]
    raw=p10_2b_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2b_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2A_ORIGINALS[path]
    return raw[:n]


def p10_2_predecessor_rows(rows):
    rows=p10_2a_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_2_MANIFEST)==P10_2_BLOB
    restored=restore_rows(rows,P10_2_ORIGINALS,P10_2_ADDITIONS)
    assert len(restored)==3069 and git_tree(restored)=="b10cbae558827aedc6808fa8775b7ac53f185aa9"
    return restored


def p10_2_manifest():
    data=(ROOT/P10_2_MANIFEST).read_bytes()
    assert blob_id(data)==P10_2_BLOB
    return json.loads(data)


def p10_2_parent_doc(path,rows):
    n,old,tail=p10_2_manifest()["prefixes"][path]
    raw=p10_2a_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2a_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_2_ORIGINALS[path]
    return raw[:n]


def p10_1g_predecessor_rows(rows):
    rows=p10_2_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_1G_MANIFEST)==P10_1G_BLOB
    restored=restore_rows(rows,P10_1G_ORIGINALS,P10_1G_ADDITIONS)
    assert len(restored)==3067 and git_tree(restored)=="696af70949b49cfe2ca8fa85b2d77bbd2ac1ec51"
    return restored


def p10_1g_manifest():
    data=(ROOT/P10_1G_MANIFEST).read_bytes()
    assert blob_id(data)==P10_1G_BLOB
    return json.loads(data)


def p10_1g_parent_doc(path,rows):
    n,old,tail=p10_1g_manifest()["prefixes"][path]
    raw=p10_2_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_2_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_1G_ORIGINALS[path]
    return raw[:n]


def p10_1f_predecessor_rows(rows):
    rows=p10_1g_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_1F_MANIFEST)==P10_1F_BLOB
    restored=restore_rows(rows,P10_1F_ORIGINALS,P10_1F_ADDITIONS)
    assert len(restored)==3065 and git_tree(restored)=="b588f9e89fd07975e377989674ab5b6671897178"
    return restored


def p10_1f_manifest():
    data=(ROOT/P10_1F_MANIFEST).read_bytes()
    assert blob_id(data)==P10_1F_BLOB
    return json.loads(data)


def p10_1f_parent_doc(path,rows):
    n,old,tail=p10_1f_manifest()["prefixes"][path]
    raw=p10_1g_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_1g_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_1F_ORIGINALS[path]
    return raw[:n]


def p10_1e_predecessor_rows(rows):
    rows=p10_1f_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_1E_MANIFEST)==P10_1E_BLOB
    restored=restore_rows(rows,P10_1E_ORIGINALS,P10_1E_ADDITIONS)
    assert len(restored)==3063 and git_tree(restored)=="12e364ff9d423d73eb9a3fe2c63e25f08d6d3065"
    return restored


def p10_1e_manifest():
    data=(ROOT/P10_1E_MANIFEST).read_bytes()
    assert blob_id(data)==P10_1E_BLOB
    return json.loads(data)


def p10_1e_parent_doc(path,rows):
    n,old,tail=p10_1e_manifest()["prefixes"][path]
    raw=p10_1f_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_1f_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_1E_ORIGINALS[path]
    return raw[:n]


def p10_1d_predecessor_rows(rows):
    rows=p10_1e_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_1D_MANIFEST)==P10_1D_BLOB
    restored=restore_rows(rows,P10_1D_ORIGINALS,P10_1D_ADDITIONS)
    assert len(restored)==3061 and git_tree(restored)=="9279249b20e44ceef00614525c24cf05582b6779"
    return restored


def p10_1d_manifest():
    data=(ROOT/P10_1D_MANIFEST).read_bytes()
    assert blob_id(data)==P10_1D_BLOB
    return json.loads(data)


def p10_1d_parent_doc(path,rows):
    n,old,tail=p10_1d_manifest()["prefixes"][path]
    raw=p10_1e_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_1e_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_1D_ORIGINALS[path]
    return raw[:n]


def p10_1c_predecessor_rows(rows):
    rows=p10_1d_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_1C_MANIFEST)==P10_1C_BLOB
    restored=restore_rows(rows,P10_1C_ORIGINALS,P10_1C_ADDITIONS)
    assert len(restored)==3059 and git_tree(restored)=="6b94f86d99184d78188a33693ae38181b1a3ab14"
    return restored


def p10_1c_manifest():
    data=(ROOT/P10_1C_MANIFEST).read_bytes()
    assert blob_id(data)==P10_1C_BLOB
    return json.loads(data)


def p10_1c_parent_doc(path,rows):
    n,old,tail=p10_1c_manifest()["prefixes"][path]
    raw=p10_1d_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_1d_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_1C_ORIGINALS[path]
    return raw[:n]


def p10_1b_predecessor_rows(rows):
    rows=p10_1c_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_1B_MANIFEST)==P10_1B_BLOB
    restored=restore_rows(rows,P10_1B_ORIGINALS,P10_1B_ADDITIONS)
    assert len(restored)==3057 and git_tree(restored)=="fb1cfbaf293f0e5283e39a4f052f92e49261f27f"
    return restored


def p10_1b_manifest():
    data=(ROOT/P10_1B_MANIFEST).read_bytes()
    assert blob_id(data)==P10_1B_BLOB
    return json.loads(data)


def p10_1b_parent_doc(path,rows):
    n,old,tail=p10_1b_manifest()["prefixes"][path]
    raw=p10_1c_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_1c_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_1B_ORIGINALS[path]
    return raw[:n]


def p10_1a_predecessor_rows(rows):
    rows=p10_1b_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_1A_MANIFEST)==P10_1A_BLOB
    restored=restore_rows(rows,P10_1A_ORIGINALS,P10_1A_ADDITIONS)
    assert len(restored)==3055 and git_tree(restored)=="3438aade46c95d6c0f55470ccc56b87e047e1d3c"
    return restored


def p10_1a_manifest():
    data=(ROOT/P10_1A_MANIFEST).read_bytes()
    assert blob_id(data)==P10_1A_BLOB
    return json.loads(data)


def p10_1a_parent_doc(path,rows):
    n,old,tail=p10_1a_manifest()["prefixes"][path]
    raw=p10_1b_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_1b_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_1A_ORIGINALS[path]
    return raw[:n]


def p10_1_predecessor_rows(rows):
    rows=p10_1a_predecessor_rows(rows)
    assert {p:h for p,mode,h in rows}.get(P10_1_MANIFEST)==P10_1_BLOB
    restored=restore_rows(rows,P10_1_ORIGINALS,P10_1_ADDITIONS)
    assert len(restored)==3053 and git_tree(restored)=="87040bdc064260f44afc7e423c51d0681cecfc11"
    return restored


def p10_1_manifest():
    data=(ROOT/P10_1_MANIFEST).read_bytes()
    assert blob_id(data)==P10_1_BLOB
    return json.loads(data)


def p10_1_parent_doc(path,rows):
    n,old,tail=p10_1_manifest()["prefixes"][path]
    raw=p10_1a_parent_doc(path,rows)
    assert blob_id(raw)=={p:h for p,mode,h in p10_1a_predecessor_rows(rows)}[path]
    assert hashlib.sha256(raw[:n]).hexdigest()==old and hashlib.sha256(raw[n:]).hexdigest()==tail
    assert blob_id(raw[:n])==P10_1_ORIGINALS[path]
    return raw[:n]


def p10_0_predecessor_rows(rows):
    rows=p10_1_predecessor_rows(rows)
    by_path={p:oid for p,mode,oid in rows}
    assert len(by_path)==len(rows)
    assert by_path.get(P10_0_MANIFEST)==P10_0_MANIFEST_BLOB
    restored=restore_rows(rows,P10_0_ORIGINALS,P10_0_ADDITIONS)
    assert len(restored)==3051 and git_tree(restored)==P10_0_PREDECESSOR_TREE
    return restored


def p9_3_predecessor_rows(rows):
    rows=p10_0_predecessor_rows(rows)
    by_path={p:oid for p,mode,oid in rows}
    assert len(by_path)==len(rows)
    assert by_path.get(P9_3_MANIFEST)==P9_3_MANIFEST_BLOB
    restored=restore_rows(rows,P9_3_ORIGINALS,P9_3_ADDITIONS)
    assert len(restored)==3049 and git_tree(restored)==P9_3_PREDECESSOR_TREE
    return restored


def p9_2a_predecessor_rows(rows):
    rows=p9_3_predecessor_rows(rows)
    by_path={p:oid for p,mode,oid in rows}
    assert len(by_path)==len(rows)
    assert by_path.get(P9_2A_MANIFEST)==P9_2A_MANIFEST_BLOB
    restored=restore_rows(rows,P9_2A_ORIGINALS,P9_2A_ADDITIONS)
    assert len(restored)==3047 and git_tree(restored)==P9_2A_FAILED_TREE
    return restored


def p9_2_predecessor_rows(rows):
    rows=p9_2a_predecessor_rows(rows)
    by_path = {p: oid for p,mode,oid in rows}
    assert len(by_path) == len(rows)
    assert by_path.get(P9_2_MANIFEST) == P9_2_MANIFEST_BLOB
    assert set(P9_2_REMOVED).isdisjoint(by_path)
    restored = restore_rows(rows + [[p,"100644",oid] for p,oid in P9_2_REMOVED.items()],
                            P9_2_ORIGINALS, P9_2_ADDITIONS)
    assert git_tree(restored) == P9_2_PREDECESSOR_TREE
    return restored


def p9_1_predecessor_rows(rows):
    return p9_1_restore_predecessor_rows(p9_2_predecessor_rows(rows))


def p9_1_restore_predecessor_rows(rows):
    by_path = {p: oid for p,mode,oid in rows}
    assert len(by_path) == len(rows)
    assert by_path.get(P9_1_MANIFEST) == P9_1_MANIFEST_BLOB
    restored = restore_rows(rows, P9_1_ORIGINALS, P9_1_ADDITIONS)
    assert git_tree(restored) == P9_1_PREDECESSOR_TREE
    return restored


def p8_4_predecessor_rows(rows):
    return p8_4_restore_predecessor_rows(p9_1_predecessor_rows(rows))


def p8_4_restore_predecessor_rows(rows):
    by_path = {p: oid for p,mode,oid in rows}
    assert len(by_path) == len(rows)
    assert by_path.get(P8_4_MANIFEST) == P8_4_MANIFEST_BLOB
    restored = restore_rows(rows, P8_4_ORIGINALS, P8_4_ADDITIONS)
    assert git_tree(restored) == P8_4_PREDECESSOR_TREE
    return restored


def p8_3a_predecessor_rows(rows):
    rows = p8_4_predecessor_rows(rows)
    by_path = {p: oid for p,mode,oid in rows}
    assert len(by_path) == len(rows)
    assert by_path.get(P8_3A_MANIFEST) == P8_3A_MANIFEST_BLOB
    restored = restore_rows(rows, P8_3A_ORIGINALS, P8_3A_ADDITIONS)
    assert git_tree(restored) == P8_3A_PREDECESSOR_TREE
    return restored


def p8_3_predecessor_rows(rows):
    rows = p8_3a_predecessor_rows(rows)
    by_path = {p: oid for p,mode,oid in rows}
    assert len(by_path) == len(rows)
    assert by_path.get(P8_3_FIXTURE) == P8_3_FIXTURE_BLOB
    assert by_path.get(P8_3_MANIFEST) == P8_3_MANIFEST_BLOB
    restored = restore_rows(rows, P8_3_ORIGINALS, P8_3_ADDITIONS)
    assert git_tree(restored) == P8_3_PREDECESSOR_TREE
    return restored


def p8_2c_predecessor_rows(rows):
    rows = p8_3_predecessor_rows(rows)
    rows = restore_rows(rows, P8_2C_ORIGINALS, P8_2C_ADDITIONS)
    assert git_tree(rows) == P8_2C_PREDECESSOR_TREE
    return rows


def p8_2b1_predecessor_rows(rows):
    rows = p8_2c_predecessor_rows(rows)
    rows = restore_rows(rows, P8_2B1_ORIGINALS, P8_2B1_ADDITIONS)
    assert git_tree(rows) == P8_2B1_PREDECESSOR_TREE
    return rows


def p8_2b_predecessor_rows(rows):
    rows = p8_2b1_predecessor_rows(rows)
    rows = restore_rows(rows, P8_2B_ORIGINALS, P8_2B_ADDITIONS)
    assert git_tree(rows) == P8_2B_PREDECESSOR_TREE
    return rows


def p8_2a_predecessor_rows(rows):
    rows = p8_2b_predecessor_rows(rows)
    rows = restore_rows(rows, P8_2A_ORIGINALS, P8_2A_ADDITIONS)
    assert git_tree(rows) == P8_2A_PREDECESSOR_TREE
    return rows


def p8_prefix_to_p7_consolidation(rows):
    """Shared exact newest-to-oldest prefix for both historical consumers.

    Keep every intermediate tree assertion. A new stage must extend this
    prefix, rather than independently updating each older consumer.
    """
    rows = p8_2a_predecessor_rows(rows)
    rows = restore_rows(rows, P8_1A_ORIGINALS, P8_1A_ADDITIONS)
    assert git_tree(rows) == P8_1A_PREDECESSOR_TREE
    rows = restore_rows(rows, P8_1_ORIGINALS, P8_1_ADDITIONS)
    assert git_tree(rows) == P8_1_PREDECESSOR_TREE
    rows = restore_rows(rows, P8_0_ORIGINALS, P8_0_ADDITIONS)
    assert git_tree(rows) == P8_0_PREDECESSOR_TREE
    return rows


def r3d5_measured_rows(rows):
    rows = p8_prefix_to_p7_consolidation(rows)
    rows = restore_rows(rows, OI10_P7_C_ORIGINALS, OI10_P7_C_ADDITIONS)
    assert git_tree(rows) == OI10_P7_C_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_4_4_ORIGINALS, OI10_P7_4_4_ADDITIONS)
    assert git_tree(rows) == OI10_P7_4_4_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_4_3_ORIGINALS, OI10_P7_4_3_ADDITIONS)
    assert git_tree(rows) == OI10_P7_4_3_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_4_2_ORIGINALS, OI10_P7_4_2_ADDITIONS)
    assert git_tree(rows) == OI10_P7_4_2_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_4_1_ORIGINALS, OI10_P7_4_1_ADDITIONS)
    assert git_tree(rows) == OI10_P7_4_1_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_3_4_ORIGINALS, OI10_P7_3_4_ADDITIONS)
    assert git_tree(rows) == OI10_P7_3_4_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_3_3_ORIGINALS, OI10_P7_3_3_ADDITIONS)
    assert git_tree(rows) == OI10_P7_3_3_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_3_2_ORIGINALS, OI10_P7_3_2_ADDITIONS)
    assert git_tree(rows) == OI10_P7_3_2_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_3_1_ORIGINALS, OI10_P7_3_1_ADDITIONS)
    assert git_tree(rows) == OI10_P7_3_1_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_2_5_ORIGINALS, OI10_P7_2_5_ADDITIONS)
    assert git_tree(rows) == OI10_P7_2_5_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_2_4_ORIGINALS, OI10_P7_2_4_ADDITIONS)
    assert git_tree(rows) == OI10_P7_2_4_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_2_3_ORIGINALS, OI10_P7_2_3_ADDITIONS)
    assert git_tree(rows) == OI10_P7_2_3_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_2_2_ORIGINALS, OI10_P7_2_2_ADDITIONS)
    assert git_tree(rows) == OI10_P7_2_2_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_2_1_ORIGINALS, OI10_P7_2_1_ADDITIONS)
    assert git_tree(rows) == OI10_P7_2_1_PREDECESSOR_TREE
    rows = restore_rows(rows, AE46_LINEAGE_ORIGINALS, AE46_LINEAGE_ADDITIONS)
    assert git_tree(rows) == AE46_LINEAGE_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1F_3_ORIGINALS, OI10_P7_1F_3_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1F_3_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1F_2_ORIGINALS, OI10_P7_1F_2_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1F_2_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1F_1_ORIGINALS, OI10_P7_1F_1_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1F_1_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_13_ORIGINALS, OI10_P7_1E_13_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_13_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_12_ORIGINALS, OI10_P7_1E_12_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_12_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_11_ORIGINALS, OI10_P7_1E_11_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_11_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_10_ORIGINALS, OI10_P7_1E_10_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_10_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_9_ORIGINALS, OI10_P7_1E_9_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_9_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_8_ORIGINALS, OI10_P7_1E_8_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_8_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_7_ORIGINALS, OI10_P7_1E_7_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_7_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_6_ORIGINALS, OI10_P7_1E_6_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_6_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_5_ORIGINALS, OI10_P7_1E_5_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_5_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_4_ORIGINALS, OI10_P7_1E_4_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_4_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_3_ORIGINALS, OI10_P7_1E_3_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_3_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_2_ORIGINALS, OI10_P7_1E_2_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_2_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1E_1_ORIGINALS, OI10_P7_1E_1_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1E_1_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1D_36_ORIGINALS, OI10_P7_1D_36_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1D_36_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1D_35_ORIGINALS, OI10_P7_1D_35_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1D_35_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1D_34_ORIGINALS, OI10_P7_1D_34_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1D_34_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1D_33_ORIGINALS, OI10_P7_1D_33_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1D_33_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1D_32_ORIGINALS, OI10_P7_1D_32_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1D_32_PREDECESSOR_TREE
    rows = restore_rows(rows, OI10_P7_1D_31A_ORIGINALS, OI10_P7_1D_31A_ADDITIONS)
    assert git_tree(rows) == OI10_P7_1D_31A_PREDECESSOR_TREE
    accepted_p7_1d_30 = restore_rows(rows, OI10_P7_1D_31_ORIGINALS, OI10_P7_1D_31_ADDITIONS)
    assert git_tree(accepted_p7_1d_30) == OI10_P7_1D_31_PREDECESSOR_TREE
    accepted_p7_1d_29 = restore_rows(accepted_p7_1d_30, OI10_P7_1D_30_ORIGINALS, OI10_P7_1D_30_ADDITIONS)
    assert git_tree(accepted_p7_1d_29) == OI10_P7_1D_30_PREDECESSOR_TREE
    accepted_p7_1d_28 = restore_rows(accepted_p7_1d_29, OI10_P7_1D_29_ORIGINALS, OI10_P7_1D_29_ADDITIONS)
    assert git_tree(accepted_p7_1d_28) == OI10_P7_1D_29_PREDECESSOR_TREE
    accepted_p7_1d_27 = restore_rows(accepted_p7_1d_28, OI10_P7_1D_28_ORIGINALS, OI10_P7_1D_28_ADDITIONS)
    assert git_tree(accepted_p7_1d_27) == OI10_P7_1D_28_PREDECESSOR_TREE
    accepted_p7_1d_26 = restore_rows(accepted_p7_1d_27, OI10_P7_1D_27_ORIGINALS, OI10_P7_1D_27_ADDITIONS)
    assert git_tree(accepted_p7_1d_26) == OI10_P7_1D_27_PREDECESSOR_TREE
    accepted_p7_1d_25 = restore_rows(accepted_p7_1d_26, OI10_P7_1D_26_ORIGINALS, OI10_P7_1D_26_ADDITIONS)
    assert git_tree(accepted_p7_1d_25) == OI10_P7_1D_26_PREDECESSOR_TREE
    accepted_p7_1d_24 = restore_rows(accepted_p7_1d_25, OI10_P7_1D_25_ORIGINALS, OI10_P7_1D_25_ADDITIONS)
    assert git_tree(accepted_p7_1d_24) == OI10_P7_1D_25_PREDECESSOR_TREE
    accepted_p7_1d_23 = restore_rows(accepted_p7_1d_24, OI10_P7_1D_24_ORIGINALS, OI10_P7_1D_24_ADDITIONS)
    assert git_tree(accepted_p7_1d_23) == OI10_P7_1D_24_PREDECESSOR_TREE
    accepted_p7_1d_22 = restore_rows(accepted_p7_1d_23, OI10_P7_1D_23_ORIGINALS, OI10_P7_1D_23_ADDITIONS)
    assert git_tree(accepted_p7_1d_22) == OI10_P7_1D_23_PREDECESSOR_TREE
    accepted_p7_1d_21 = restore_rows(accepted_p7_1d_22, OI10_P7_1D_22_ORIGINALS, OI10_P7_1D_22_ADDITIONS)
    assert git_tree(accepted_p7_1d_21) == OI10_P7_1D_22_PREDECESSOR_TREE
    accepted_p7_1d_20 = restore_rows(accepted_p7_1d_21, OI10_P7_1D_21_ORIGINALS, OI10_P7_1D_21_ADDITIONS)
    assert git_tree(accepted_p7_1d_20) == OI10_P7_1D_21_PREDECESSOR_TREE
    accepted_p7_1d_19 = restore_rows(accepted_p7_1d_20, OI10_P7_1D_20_ORIGINALS, OI10_P7_1D_20_ADDITIONS)
    assert git_tree(accepted_p7_1d_19) == OI10_P7_1D_20_PREDECESSOR_TREE
    accepted_p7_1d_18 = restore_rows(accepted_p7_1d_19, OI10_P7_1D_19_ORIGINALS, OI10_P7_1D_19_ADDITIONS)
    assert git_tree(accepted_p7_1d_18) == OI10_P7_1D_19_PREDECESSOR_TREE
    accepted_p7_1d_17 = restore_rows(accepted_p7_1d_18, OI10_P7_1D_18_ORIGINALS, OI10_P7_1D_18_ADDITIONS)
    assert git_tree(accepted_p7_1d_17) == OI10_P7_1D_18_PREDECESSOR_TREE
    accepted_p7_1d_16 = restore_rows(accepted_p7_1d_17, OI10_P7_1D_17_ORIGINALS, OI10_P7_1D_17_ADDITIONS)
    assert git_tree(accepted_p7_1d_16) == OI10_P7_1D_17_PREDECESSOR_TREE
    accepted_p7_1d_15 = restore_rows(accepted_p7_1d_16, OI10_P7_1D_16_ORIGINALS, OI10_P7_1D_16_ADDITIONS)
    assert git_tree(accepted_p7_1d_15) == OI10_P7_1D_16_PREDECESSOR_TREE
    accepted_p7_1d_14a = restore_rows(accepted_p7_1d_15, OI10_P7_1D_15_ORIGINALS, OI10_P7_1D_15_ADDITIONS)
    assert git_tree(accepted_p7_1d_14a) == OI10_P7_1D_15_PREDECESSOR_TREE
    failed_p7_1d_14 = restore_rows(accepted_p7_1d_14a, OI10_P7_1D_14A_ORIGINALS, OI10_P7_1D_14A_ADDITIONS)
    assert git_tree(failed_p7_1d_14) == OI10_P7_1D_14A_FAILED_TREE
    accepted_p7_1d_13 = restore_rows(failed_p7_1d_14, OI10_P7_1D_14_ORIGINALS, OI10_P7_1D_14_ADDITIONS)
    assert git_tree(accepted_p7_1d_13) == OI10_P7_1D_14_PREDECESSOR_TREE
    accepted_p7_1d_12 = restore_rows(accepted_p7_1d_13, OI10_P7_1D_13_ORIGINALS, OI10_P7_1D_13_ADDITIONS)
    assert git_tree(accepted_p7_1d_12) == OI10_P7_1D_13_PREDECESSOR_TREE
    accepted_p7_1d_11 = restore_rows(accepted_p7_1d_12, OI10_P7_1D_12_ORIGINALS, OI10_P7_1D_12_ADDITIONS)
    assert git_tree(accepted_p7_1d_11) == OI10_P7_1D_12_PREDECESSOR_TREE
    accepted_p7_1d_10 = restore_rows(accepted_p7_1d_11, OI10_P7_1D_11_ORIGINALS, OI10_P7_1D_11_ADDITIONS)
    assert git_tree(accepted_p7_1d_10) == OI10_P7_1D_11_PREDECESSOR_TREE
    accepted_p7_1d_9 = restore_rows(accepted_p7_1d_10, OI10_P7_1D_10_ORIGINALS, OI10_P7_1D_10_ADDITIONS)
    assert git_tree(accepted_p7_1d_9) == OI10_P7_1D_10_PREDECESSOR_TREE
    accepted_p7_1d_8 = restore_rows(accepted_p7_1d_9, OI10_P7_1D_9_ORIGINALS, OI10_P7_1D_9_ADDITIONS)
    assert git_tree(accepted_p7_1d_8) == OI10_P7_1D_9_PREDECESSOR_TREE
    accepted_p7_1d_7 = restore_rows(accepted_p7_1d_8, OI10_P7_1D_8_ORIGINALS, OI10_P7_1D_8_ADDITIONS)
    assert git_tree(accepted_p7_1d_7) == OI10_P7_1D_8_PREDECESSOR_TREE
    accepted_p7_1d_6 = restore_rows(accepted_p7_1d_7, OI10_P7_1D_7_ORIGINALS, OI10_P7_1D_7_ADDITIONS)
    assert git_tree(accepted_p7_1d_6) == OI10_P7_1D_7_PREDECESSOR_TREE
    accepted_p7_1d_5 = restore_rows(accepted_p7_1d_6, OI10_P7_1D_6_ORIGINALS, OI10_P7_1D_6_ADDITIONS)
    assert git_tree(accepted_p7_1d_5) == OI10_P7_1D_6_PREDECESSOR_TREE
    accepted_p7_1d_4 = restore_rows(accepted_p7_1d_5, OI10_P7_1D_5_ORIGINALS, OI10_P7_1D_5_ADDITIONS)
    assert git_tree(accepted_p7_1d_4) == OI10_P7_1D_5_PREDECESSOR_TREE
    accepted_p7_1d_3 = restore_rows(accepted_p7_1d_4, OI10_P7_1D_4_ORIGINALS, OI10_P7_1D_4_ADDITIONS)
    assert git_tree(accepted_p7_1d_3) == OI10_P7_1D_4_PREDECESSOR_TREE
    accepted_p7_1d_2a = restore_rows(accepted_p7_1d_3, OI10_P7_1D_3_ORIGINALS, OI10_P7_1D_3_ADDITIONS)
    assert git_tree(accepted_p7_1d_2a) == OI10_P7_1D_3_PREDECESSOR_TREE
    failed_p7_1d_2 = restore_rows(accepted_p7_1d_2a, OI10_P7_1D_2A_ORIGINALS, OI10_P7_1D_2A_ADDITIONS)
    assert git_tree(failed_p7_1d_2) == OI10_P7_1D_2A_FAILED_TREE
    accepted_p7_1d_1 = restore_rows(failed_p7_1d_2, OI10_P7_1D_2_ORIGINALS, OI10_P7_1D_2_ADDITIONS)
    assert git_tree(accepted_p7_1d_1) == OI10_P7_1D_2_PREDECESSOR_TREE
    accepted_p7_1c_8 = restore_rows(accepted_p7_1d_1, OI10_P7_1D_1_ORIGINALS, OI10_P7_1D_1_ADDITIONS)
    assert git_tree(accepted_p7_1c_8) == OI10_P7_1D_1_PREDECESSOR_TREE
    intervening = restore_rows(accepted_p7_1c_8, OI10_P7_1C_8_ORIGINALS, OI10_P7_1C_8_ADDITIONS)
    assert not (set(OI10_P7_1C_8_REMOVED) & {r[0] for r in intervening})
    intervening = sorted(intervening + [[path, "100644", oid]
                                       for path, oid in OI10_P7_1C_8_REMOVED.items()])
    assert git_tree(intervening) == OI10_P7_1C_8_INTERVENING_TREE
    accepted_p7_1c_5 = restore_rows(intervening, {}, OI10_P7_1C_8_INTERVENING_ADDITIONS)
    assert git_tree(accepted_p7_1c_5) == OI10_P7_1C_8_ACCEPTED_TREE
    accepted_p7_1c_residual = restore_rows(accepted_p7_1c_5, OI10_P7_1C_FIXTURE_ORIGINALS, OI10_P7_1C_FIXTURE_ADDITIONS)
    assert git_tree(accepted_p7_1c_residual) == OI10_P7_1C_FIXTURE_PREDECESSOR_TREE
    accepted_p7_1c_behavior = restore_rows(accepted_p7_1c_residual, OI10_P7_1C_RESIDUAL_ORIGINALS, OI10_P7_1C_RESIDUAL_ADDITIONS)
    assert git_tree(accepted_p7_1c_behavior) == OI10_P7_1C_RESIDUAL_PREDECESSOR_TREE
    accepted_oi16_c1 = restore_rows(accepted_p7_1c_behavior, OI10_P7_1C_BEHAVIOR_ORIGINALS, OI10_P7_1C_BEHAVIOR_ADDITIONS)
    assert git_tree(accepted_oi16_c1) == OI10_P7_1C_BEHAVIOR_PREDECESSOR_TREE
    accepted_p7_1c_route = restore_rows(accepted_oi16_c1, OI16_C1_ORIGINALS, OI16_C1_ADDITIONS)
    assert git_tree(accepted_p7_1c_route) == OI16_C1_PREDECESSOR_TREE
    accepted_p7_1c_measurement = restore_rows(accepted_p7_1c_route, OI10_P7_1C_ROUTE_ORIGINALS, OI10_P7_1C_ROUTE_ADDITIONS)
    assert git_tree(accepted_p7_1c_measurement) == OI10_P7_1C_ROUTE_PREDECESSOR_TREE
    accepted_p7_1b_closure = restore_rows(accepted_p7_1c_measurement, OI10_P7_1C_MEASUREMENT_ORIGINALS, OI10_P7_1C_MEASUREMENT_ADDITIONS)
    assert git_tree(accepted_p7_1b_closure) == OI10_P7_1C_MEASUREMENT_PREDECESSOR_TREE
    accepted_remaining_effect = restore_rows(accepted_p7_1b_closure, OI10_P7_1B_CLOSURE_ORIGINALS, OI10_P7_1B_CLOSURE_ADDITIONS)
    assert git_tree(accepted_remaining_effect) == OI10_P7_1B_CLOSURE_PREDECESSOR_TREE
    accepted_audit_effect = restore_rows(accepted_remaining_effect, OI10_P7_1B_REMAINING_EFFECT_ORIGINALS, OI10_P7_1B_REMAINING_EFFECT_ADDITIONS)
    assert git_tree(accepted_audit_effect) == OI10_P7_1B_REMAINING_EFFECT_PREDECESSOR_TREE
    accepted_graph_effect = restore_rows(accepted_audit_effect, OI10_P7_1B_AUDIT_EFFECT_ORIGINALS, OI10_P7_1B_AUDIT_EFFECT_ADDITIONS)
    assert git_tree(accepted_graph_effect) == OI10_P7_1B_AUDIT_EFFECT_PREDECESSOR_TREE
    accepted_p7_1b_triage = restore_rows(accepted_graph_effect, OI10_P7_1B_EFFECT_ORIGINALS, OI10_P7_1B_EFFECT_ADDITIONS)
    assert git_tree(accepted_p7_1b_triage) == OI10_P7_1B_EFFECT_PREDECESSOR_TREE
    published_p7_1b_transport = restore_rows(accepted_p7_1b_triage, OI10_P7_1B_TRIAGE_ORIGINALS, OI10_P7_1B_TRIAGE_ADDITIONS)
    assert git_tree(published_p7_1b_transport) == OI10_P7_1B_TRIAGE_PREDECESSOR_TREE
    failed_p7_1b_measurement = restore_rows(published_p7_1b_transport, OI10_P7_1B_TRANSPORT_ORIGINALS, OI10_P7_1B_TRANSPORT_ADDITIONS)
    assert git_tree(failed_p7_1b_measurement) == OI10_P7_1B_TRANSPORT_FAILED_TREE
    accepted_p7_1a_closure = restore_rows(failed_p7_1b_measurement, OI10_P7_1B_MEASUREMENT_ORIGINALS, OI10_P7_1B_MEASUREMENT_ADDITIONS)
    assert git_tree(accepted_p7_1a_closure) == OI10_P7_1B_MEASUREMENT_PREDECESSOR_TREE
    accepted_dynamic_37 = restore_rows(accepted_p7_1a_closure, OI10_P7_1A_CLOSURE_ORIGINALS, OI10_P7_1A_CLOSURE_ADDITIONS)
    assert git_tree(accepted_dynamic_37) == OI10_P7_1A_CLOSURE_PREDECESSOR_TREE
    accepted_dynamic_36 = restore_rows(accepted_dynamic_37, OI10_P7_1A_DYNAMIC_37_ORIGINALS, OI10_P7_1A_DYNAMIC_37_ADDITIONS)
    assert git_tree(accepted_dynamic_36) == OI10_P7_1A_DYNAMIC_37_PREDECESSOR_TREE
    accepted_dynamic_35 = restore_rows(accepted_dynamic_36, OI10_P7_1A_DYNAMIC_36_ORIGINALS, OI10_P7_1A_DYNAMIC_36_ADDITIONS)
    assert git_tree(accepted_dynamic_35) == OI10_P7_1A_DYNAMIC_36_PREDECESSOR_TREE
    accepted_dynamic_34 = restore_rows(accepted_dynamic_35, OI10_P7_1A_DYNAMIC_35_ORIGINALS, OI10_P7_1A_DYNAMIC_35_ADDITIONS)
    assert git_tree(accepted_dynamic_34) == OI10_P7_1A_DYNAMIC_35_PREDECESSOR_TREE
    accepted_dynamic_33 = restore_rows(accepted_dynamic_34, OI10_P7_1A_DYNAMIC_34_ORIGINALS, OI10_P7_1A_DYNAMIC_34_ADDITIONS)
    assert git_tree(accepted_dynamic_33) == OI10_P7_1A_DYNAMIC_34_PREDECESSOR_TREE
    accepted_test_factory_32 = restore_rows(accepted_dynamic_33, OI10_P7_1A_DYNAMIC_33_ORIGINALS, OI10_P7_1A_DYNAMIC_33_ADDITIONS)
    assert git_tree(accepted_test_factory_32) == OI10_P7_1A_DYNAMIC_33_PREDECESSOR_TREE
    accepted_test_factory_31 = restore_rows(accepted_test_factory_32, OI10_P7_1A_TEST_FACTORY_32_ORIGINALS, OI10_P7_1A_TEST_FACTORY_32_ADDITIONS)
    assert git_tree(accepted_test_factory_31) == OI10_P7_1A_TEST_FACTORY_32_PREDECESSOR_TREE
    accepted_test_factory_30 = restore_rows(accepted_test_factory_31, OI10_P7_1A_TEST_FACTORY_31_ORIGINALS, OI10_P7_1A_TEST_FACTORY_31_ADDITIONS)
    assert git_tree(accepted_test_factory_30) == OI10_P7_1A_TEST_FACTORY_31_PREDECESSOR_TREE
    accepted_test_factory_29 = restore_rows(accepted_test_factory_30, OI10_P7_1A_TEST_FACTORY_30_ORIGINALS, OI10_P7_1A_TEST_FACTORY_30_ADDITIONS)
    assert git_tree(accepted_test_factory_29) == OI10_P7_1A_TEST_FACTORY_30_PREDECESSOR_TREE
    accepted_test_factory_28 = restore_rows(accepted_test_factory_29, OI10_P7_1A_TEST_FACTORY_29_ORIGINALS, OI10_P7_1A_TEST_FACTORY_29_ADDITIONS)
    assert git_tree(accepted_test_factory_28) == OI10_P7_1A_TEST_FACTORY_29_PREDECESSOR_TREE
    accepted_test_factory_27 = restore_rows(accepted_test_factory_28, OI10_P7_1A_TEST_FACTORY_28_ORIGINALS, OI10_P7_1A_TEST_FACTORY_28_ADDITIONS)
    assert git_tree(accepted_test_factory_27) == OI10_P7_1A_TEST_FACTORY_28_PREDECESSOR_TREE
    accepted_test_factory_26 = restore_rows(accepted_test_factory_27, OI10_P7_1A_TEST_FACTORY_27_ORIGINALS, OI10_P7_1A_TEST_FACTORY_27_ADDITIONS)
    assert git_tree(accepted_test_factory_26) == OI10_P7_1A_TEST_FACTORY_27_PREDECESSOR_TREE
    accepted_test_factory_25 = restore_rows(accepted_test_factory_26, OI10_P7_1A_TEST_FACTORY_26_ORIGINALS, OI10_P7_1A_TEST_FACTORY_26_ADDITIONS)
    assert git_tree(accepted_test_factory_25) == OI10_P7_1A_TEST_FACTORY_26_PREDECESSOR_TREE
    accepted_test_factory_24 = restore_rows(accepted_test_factory_25, OI10_P7_1A_TEST_FACTORY_25_ORIGINALS, OI10_P7_1A_TEST_FACTORY_25_ADDITIONS)
    assert git_tree(accepted_test_factory_24) == OI10_P7_1A_TEST_FACTORY_25_PREDECESSOR_TREE
    accepted_test_factory_23 = restore_rows(accepted_test_factory_24, OI10_P7_1A_TEST_FACTORY_24_ORIGINALS, OI10_P7_1A_TEST_FACTORY_24_ADDITIONS)
    assert git_tree(accepted_test_factory_23) == OI10_P7_1A_TEST_FACTORY_24_PREDECESSOR_TREE
    accepted_test_factory_22 = restore_rows(accepted_test_factory_23, OI10_P7_1A_TEST_FACTORY_23_ORIGINALS, OI10_P7_1A_TEST_FACTORY_23_ADDITIONS)
    assert git_tree(accepted_test_factory_22) == OI10_P7_1A_TEST_FACTORY_23_PREDECESSOR_TREE
    accepted_test_factory_21 = restore_rows(accepted_test_factory_22, OI10_P7_1A_TEST_FACTORY_22_ORIGINALS, OI10_P7_1A_TEST_FACTORY_22_ADDITIONS)
    assert git_tree(accepted_test_factory_21) == OI10_P7_1A_TEST_FACTORY_22_PREDECESSOR_TREE
    accepted_test_factory_20 = restore_rows(accepted_test_factory_21, OI10_P7_1A_TEST_FACTORY_21_ORIGINALS, OI10_P7_1A_TEST_FACTORY_21_ADDITIONS)
    assert git_tree(accepted_test_factory_20) == OI10_P7_1A_TEST_FACTORY_21_PREDECESSOR_TREE
    accepted_test_factory_19 = restore_rows(accepted_test_factory_20, OI10_P7_1A_TEST_FACTORY_20_ORIGINALS, OI10_P7_1A_TEST_FACTORY_20_ADDITIONS)
    assert git_tree(accepted_test_factory_19) == OI10_P7_1A_TEST_FACTORY_20_PREDECESSOR_TREE
    accepted_test_factory_18 = restore_rows(accepted_test_factory_19, OI10_P7_1A_TEST_FACTORY_19_ORIGINALS, OI10_P7_1A_TEST_FACTORY_19_ADDITIONS)
    assert git_tree(accepted_test_factory_18) == OI10_P7_1A_TEST_FACTORY_19_PREDECESSOR_TREE
    accepted_test_factory_17 = restore_rows(accepted_test_factory_18, OI10_P7_1A_TEST_FACTORY_18_ORIGINALS, OI10_P7_1A_TEST_FACTORY_18_ADDITIONS)
    assert git_tree(accepted_test_factory_17) == OI10_P7_1A_TEST_FACTORY_18_PREDECESSOR_TREE
    accepted_test_factory_16 = restore_rows(accepted_test_factory_17, OI10_P7_1A_TEST_FACTORY_17_ORIGINALS, OI10_P7_1A_TEST_FACTORY_17_ADDITIONS)
    assert git_tree(accepted_test_factory_16) == OI10_P7_1A_TEST_FACTORY_17_PREDECESSOR_TREE
    accepted_test_factory_15 = restore_rows(accepted_test_factory_16, OI10_P7_1A_TEST_FACTORY_16_ORIGINALS, OI10_P7_1A_TEST_FACTORY_16_ADDITIONS)
    assert git_tree(accepted_test_factory_15) == OI10_P7_1A_TEST_FACTORY_16_PREDECESSOR_TREE
    accepted_test_factory_14 = restore_rows(accepted_test_factory_15, OI10_P7_1A_TEST_FACTORY_15_ORIGINALS, OI10_P7_1A_TEST_FACTORY_15_ADDITIONS)
    assert git_tree(accepted_test_factory_14) == OI10_P7_1A_TEST_FACTORY_15_PREDECESSOR_TREE
    accepted_test_factory_13 = restore_rows(accepted_test_factory_14, OI10_P7_1A_TEST_FACTORY_14_ORIGINALS, OI10_P7_1A_TEST_FACTORY_14_ADDITIONS)
    assert git_tree(accepted_test_factory_13) == OI10_P7_1A_TEST_FACTORY_14_PREDECESSOR_TREE
    accepted_test_factory_12 = restore_rows(accepted_test_factory_13, OI10_P7_1A_TEST_FACTORY_13_ORIGINALS, OI10_P7_1A_TEST_FACTORY_13_ADDITIONS)
    assert git_tree(accepted_test_factory_12) == OI10_P7_1A_TEST_FACTORY_13_PREDECESSOR_TREE
    accepted_test_factory_11 = restore_rows(accepted_test_factory_12, OI10_P7_1A_TEST_FACTORY_12_ORIGINALS, OI10_P7_1A_TEST_FACTORY_12_ADDITIONS)
    assert git_tree(accepted_test_factory_11) == OI10_P7_1A_TEST_FACTORY_12_PREDECESSOR_TREE
    accepted_test_factory_10 = restore_rows(accepted_test_factory_11, OI10_P7_1A_TEST_FACTORY_11_ORIGINALS, OI10_P7_1A_TEST_FACTORY_11_ADDITIONS)
    assert git_tree(accepted_test_factory_10) == OI10_P7_1A_TEST_FACTORY_11_PREDECESSOR_TREE
    accepted_test_factory_9 = restore_rows(accepted_test_factory_10, OI10_P7_1A_TEST_FACTORY_10_ORIGINALS, OI10_P7_1A_TEST_FACTORY_10_ADDITIONS)
    assert git_tree(accepted_test_factory_9) == OI10_P7_1A_TEST_FACTORY_10_PREDECESSOR_TREE
    accepted_test_factory_8 = restore_rows(accepted_test_factory_9, OI10_P7_1A_TEST_FACTORY_9_ORIGINALS, OI10_P7_1A_TEST_FACTORY_9_ADDITIONS)
    assert git_tree(accepted_test_factory_8) == OI10_P7_1A_TEST_FACTORY_9_PREDECESSOR_TREE
    accepted_test_factory_7 = restore_rows(accepted_test_factory_8, OI10_P7_1A_TEST_FACTORY_8_ORIGINALS, OI10_P7_1A_TEST_FACTORY_8_ADDITIONS)
    assert git_tree(accepted_test_factory_7) == OI10_P7_1A_TEST_FACTORY_8_PREDECESSOR_TREE
    accepted_test_factory_6 = restore_rows(accepted_test_factory_7, OI10_P7_1A_TEST_FACTORY_7_ORIGINALS, OI10_P7_1A_TEST_FACTORY_7_ADDITIONS)
    assert git_tree(accepted_test_factory_6) == OI10_P7_1A_TEST_FACTORY_7_PREDECESSOR_TREE
    accepted_test_factory_5 = restore_rows(accepted_test_factory_6, OI10_P7_1A_TEST_FACTORY_6_ORIGINALS, OI10_P7_1A_TEST_FACTORY_6_ADDITIONS)
    assert git_tree(accepted_test_factory_5) == OI10_P7_1A_TEST_FACTORY_6_PREDECESSOR_TREE
    accepted_test_factory_4 = restore_rows(accepted_test_factory_5, OI10_P7_1A_TEST_FACTORY_5_ORIGINALS, OI10_P7_1A_TEST_FACTORY_5_ADDITIONS)
    assert git_tree(accepted_test_factory_4) == OI10_P7_1A_TEST_FACTORY_5_PREDECESSOR_TREE
    accepted_test_factory_3 = restore_rows(accepted_test_factory_4, OI10_P7_1A_TEST_FACTORY_4_ORIGINALS, OI10_P7_1A_TEST_FACTORY_4_ADDITIONS)
    assert git_tree(accepted_test_factory_3) == OI10_P7_1A_TEST_FACTORY_4_PREDECESSOR_TREE
    accepted_test_factory_2 = restore_rows(accepted_test_factory_3, OI10_P7_1A_TEST_FACTORY_3_ORIGINALS, OI10_P7_1A_TEST_FACTORY_3_ADDITIONS)
    assert git_tree(accepted_test_factory_2) == OI10_P7_1A_TEST_FACTORY_3_PREDECESSOR_TREE
    accepted_test_factory_1 = restore_rows(accepted_test_factory_2, OI10_P7_1A_TEST_FACTORY_2_ORIGINALS, OI10_P7_1A_TEST_FACTORY_2_ADDITIONS)
    assert git_tree(accepted_test_factory_1) == OI10_P7_1A_TEST_FACTORY_2_PREDECESSOR_TREE
    accepted_tools_research_3 = restore_rows(accepted_test_factory_1, OI10_P7_1A_TEST_FACTORY_1_ORIGINALS, OI10_P7_1A_TEST_FACTORY_1_ADDITIONS)
    assert git_tree(accepted_tools_research_3) == OI10_P7_1A_TEST_FACTORY_1_PREDECESSOR_TREE
    accepted_tools_research_2 = restore_rows(accepted_tools_research_3, OI10_P7_1A_TOOLS_RESEARCH_FACTORY_3_ORIGINALS, OI10_P7_1A_TOOLS_RESEARCH_FACTORY_3_ADDITIONS)
    assert git_tree(accepted_tools_research_2) == OI10_P7_1A_TOOLS_RESEARCH_FACTORY_3_PREDECESSOR_TREE
    accepted_tools_research_1 = restore_rows(accepted_tools_research_2, OI10_P7_1A_TOOLS_RESEARCH_FACTORY_2_ORIGINALS, OI10_P7_1A_TOOLS_RESEARCH_FACTORY_2_ADDITIONS)
    assert git_tree(accepted_tools_research_1) == OI10_P7_1A_TOOLS_RESEARCH_FACTORY_2_PREDECESSOR_TREE
    accepted_replacement_3 = restore_rows(accepted_tools_research_1, OI10_P7_1A_TOOLS_RESEARCH_FACTORY_1_ORIGINALS, OI10_P7_1A_TOOLS_RESEARCH_FACTORY_1_ADDITIONS)
    assert git_tree(accepted_replacement_3) == OI10_P7_1A_TOOLS_RESEARCH_FACTORY_1_PREDECESSOR_TREE
    accepted_replacement_2 = restore_rows(accepted_replacement_3, OI10_P7_1A_OPERATIONAL_REPLACEMENT_3_ORIGINALS, OI10_P7_1A_OPERATIONAL_REPLACEMENT_3_ADDITIONS)
    assert git_tree(accepted_replacement_2) == OI10_P7_1A_OPERATIONAL_REPLACEMENT_3_PREDECESSOR_TREE
    accepted_replacement_1 = restore_rows(accepted_replacement_2, OI10_P7_1A_OPERATIONAL_REPLACEMENT_2_ORIGINALS, OI10_P7_1A_OPERATIONAL_REPLACEMENT_2_ADDITIONS)
    assert git_tree(accepted_replacement_1) == OI10_P7_1A_OPERATIONAL_REPLACEMENT_2_PREDECESSOR_TREE
    accepted_operational_deepcopy = restore_rows(accepted_replacement_1, OI10_P7_1A_OPERATIONAL_REPLACEMENT_1_ORIGINALS, OI10_P7_1A_OPERATIONAL_REPLACEMENT_1_ADDITIONS)
    assert git_tree(accepted_operational_deepcopy) == OI10_P7_1A_OPERATIONAL_REPLACEMENT_1_PREDECESSOR_TREE
    accepted_ae29_deepcopy = restore_rows(accepted_operational_deepcopy, OI10_P7_1A_REMAINING_OPERATIONAL_DEEPCOPY_ORIGINALS, OI10_P7_1A_REMAINING_OPERATIONAL_DEEPCOPY_ADDITIONS)
    assert git_tree(accepted_ae29_deepcopy) == OI10_P7_1A_REMAINING_OPERATIONAL_DEEPCOPY_PREDECESSOR_TREE
    accepted_decision_proposal = restore_rows(accepted_ae29_deepcopy, OI10_P7_1A_AE29_DEEPCOPY_ORIGINALS, OI10_P7_1A_AE29_DEEPCOPY_ADDITIONS)
    assert git_tree(accepted_decision_proposal) == OI10_P7_1A_AE29_DEEPCOPY_PREDECESSOR_TREE
    accepted_analysis_evidence = restore_rows(accepted_decision_proposal, OI10_P7_1A_DECISION_PROPOSAL_DEEPCOPY_ORIGINALS, OI10_P7_1A_DECISION_PROPOSAL_DEEPCOPY_ADDITIONS)
    assert git_tree(accepted_analysis_evidence) == OI10_P7_1A_DECISION_PROPOSAL_DEEPCOPY_PREDECESSOR_TREE
    accepted_backend_deepcopy = restore_rows(accepted_analysis_evidence, OI10_P7_1A_ANALYSIS_EVIDENCE_DEEPCOPY_ORIGINALS, OI10_P7_1A_ANALYSIS_EVIDENCE_DEEPCOPY_ADDITIONS)
    assert git_tree(accepted_backend_deepcopy) == OI10_P7_1A_ANALYSIS_EVIDENCE_DEEPCOPY_PREDECESSOR_TREE
    accepted_indirect_factory = restore_rows(accepted_backend_deepcopy, OI10_P7_1A_BACKEND_DEEPCOPY_ORIGINALS, OI10_P7_1A_BACKEND_DEEPCOPY_ADDITIONS)
    assert git_tree(accepted_indirect_factory) == OI10_P7_1A_BACKEND_DEEPCOPY_PREDECESSOR_TREE
    accepted_direct_ledger = restore_rows(accepted_indirect_factory, OI10_P7_1A_INDIRECT_FACTORY_ORIGINALS, OI10_P7_1A_INDIRECT_FACTORY_ADDITIONS)
    assert git_tree(accepted_direct_ledger) == OI10_P7_1A_INDIRECT_FACTORY_PREDECESSOR_TREE
    accepted_structural = restore_rows(accepted_direct_ledger, OI10_P7_1A_DIRECT_LEDGER_ORIGINALS, OI10_P7_1A_DIRECT_LEDGER_ADDITIONS)
    assert git_tree(accepted_structural) == OI10_P7_1A_DIRECT_LEDGER_PREDECESSOR_TREE
    accepted_semantic = restore_rows(accepted_structural, OI10_P7_1A_STRUCTURAL_TEST_ORIGINALS, OI10_P7_1A_STRUCTURAL_TEST_ADDITIONS)
    assert git_tree(accepted_semantic) == OI10_P7_1A_STRUCTURAL_TEST_PREDECESSOR_TREE
    accepted_scientific = restore_rows(accepted_semantic, OI10_P7_1A_SEMANTIC_GRAPH_TEST_ORIGINALS, OI10_P7_1A_SEMANTIC_GRAPH_TEST_ADDITIONS)
    assert git_tree(accepted_scientific) == OI10_P7_1A_SEMANTIC_GRAPH_TEST_PREDECESSOR_TREE
    accepted_native = restore_rows(accepted_scientific, OI10_P7_1A_SCIENTIFIC_TEST_ORIGINALS, OI10_P7_1A_SCIENTIFIC_TEST_ADDITIONS)
    assert git_tree(accepted_native) == OI10_P7_1A_SCIENTIFIC_TEST_PREDECESSOR_TREE
    accepted_audit = restore_rows(accepted_native, OI10_P7_1A_NATIVE_TEST_ORIGINALS, OI10_P7_1A_NATIVE_TEST_ADDITIONS)
    assert git_tree(accepted_audit) == OI10_P7_1A_NATIVE_TEST_PREDECESSOR_TREE
    accepted_verification = restore_rows(accepted_audit, OI10_P7_1A_AUDIT_TEST_ORIGINALS, OI10_P7_1A_AUDIT_TEST_ADDITIONS)
    assert git_tree(accepted_verification) == OI10_P7_1A_AUDIT_TEST_PREDECESSOR_TREE
    accepted_evolution = restore_rows(accepted_verification, OI10_P7_1A_VERIFICATION_TEST_ORIGINALS, OI10_P7_1A_VERIFICATION_TEST_ADDITIONS)
    assert git_tree(accepted_evolution) == OI10_P7_1A_VERIFICATION_TEST_PREDECESSOR_TREE
    accepted_tools = restore_rows(accepted_evolution, OI10_P7_1A_EVOLUTION_TEST_ORIGINALS, OI10_P7_1A_EVOLUTION_TEST_ADDITIONS)
    assert git_tree(accepted_tools) == OI10_P7_1A_EVOLUTION_TEST_PREDECESSOR_TREE
    accepted_classification = restore_rows(accepted_tools, OI10_P7_1A_TOOL_ORIGINALS, OI10_P7_1A_TOOL_ADDITIONS)
    assert git_tree(accepted_classification) == OI10_P7_1A_TOOL_PREDECESSOR_TREE
    accepted_p7_1a = restore_rows(accepted_classification, OI10_P7_1A_CLASSIFIED_ORIGINALS, OI10_P7_1A_CLASSIFIED_ADDITIONS)
    assert git_tree(accepted_p7_1a) == OI10_P7_1A_CLASSIFIED_PREDECESSOR_TREE
    failed_p7_1a = restore_rows(accepted_p7_1a, OI10_P7_1A_SCOPE_ORIGINALS, OI10_P7_1A_SCOPE_ADDITIONS)
    assert git_tree(failed_p7_1a) == OI10_P7_1A_SCOPE_FAILED_TREE
    qualified_p7_1a = restore_rows(failed_p7_1a, OI10_P7_1A_SCAN_ORIGINALS, OI10_P7_1A_SCAN_ADDITIONS)
    assert git_tree(qualified_p7_1a) == OI10_P7_1A_SCAN_PREDECESSOR_TREE
    qualified_p6f5c = restore_rows(qualified_p7_1a, OI10_P7_1A_ORIGINALS, OI10_P7_1A_ADDITIONS)
    assert git_tree(qualified_p6f5c) == OI10_P7_1A_PREDECESSOR_TREE
    diagnostic_p6f5b = restore_rows(qualified_p6f5c, OI10_R4C3P6F5C_ORIGINALS, OI10_R4C3P6F5C_ADDITIONS)
    assert git_tree(diagnostic_p6f5b) == OI10_R4C3P6F5B_DIAGNOSTIC_TREE
    diagnostic_p6f5a_native = restore_rows(diagnostic_p6f5b, OI10_R4C3P6F5B_ORIGINALS, OI10_R4C3P6F5B_ADDITIONS)
    assert git_tree(diagnostic_p6f5a_native) == OI10_R4C3P6F5A_NATIVE_DIAGNOSTIC_TREE
    diagnostic_p6f5a = restore_rows(diagnostic_p6f5a_native, OI10_R4C3P6F5A_NATIVE_ORIGINALS, OI10_R4C3P6F5A_NATIVE_ADDITIONS)
    assert git_tree(diagnostic_p6f5a) == OI10_R4C3P6F5A_DIAGNOSTIC_TREE
    diagnostic_p6f4f = restore_rows(diagnostic_p6f5a, OI10_R4C3P6F5A_ORIGINALS, OI10_R4C3P6F5A_ADDITIONS)
    assert git_tree(diagnostic_p6f4f) == OI10_R4C3P6F4F_DIAGNOSTIC_TREE
    diagnostic_p6f4e = restore_rows(diagnostic_p6f4f, OI10_R4C3P6F4F_ORIGINALS, OI10_R4C3P6F4F_ADDITIONS)
    assert git_tree(diagnostic_p6f4e) == OI10_R4C3P6F4E_DIAGNOSTIC_TREE
    diagnostic_p6f4d = restore_rows(diagnostic_p6f4e, OI10_R4C3P6F4E_ORIGINALS, OI10_R4C3P6F4E_ADDITIONS)
    assert git_tree(diagnostic_p6f4d) == OI10_R4C3P6F4D_DIAGNOSTIC_TREE
    qualified_p6f4c = restore_rows(diagnostic_p6f4d, OI10_R4C3P6F4D_ORIGINALS, OI10_R4C3P6F4D_ADDITIONS)
    assert git_tree(qualified_p6f4c) == OI10_R4C3P6F4C_QUALIFIED_TREE
    qualified_p6f4b1 = restore_rows(qualified_p6f4c, OI10_R4C3P6F4C_ORIGINALS, OI10_R4C3P6F4C_ADDITIONS)
    assert git_tree(qualified_p6f4b1) == OI10_R4C3P6F4B1_QUALIFIED_TREE
    observed_p6f4b = restore_rows(qualified_p6f4b1, OI10_R4C3P6F4B1_ORIGINALS, OI10_R4C3P6F4B1_ADDITIONS)
    assert git_tree(observed_p6f4b) == OI10_R4C3P6F4B_OBSERVED_TREE
    specified_p6f4a = restore_rows(observed_p6f4b, OI10_R4C3P6F4B_ORIGINALS, OI10_R4C3P6F4B_ADDITIONS)
    assert git_tree(specified_p6f4a) == OI10_R4C3P6F4A_SPEC_TREE
    observed_p6f3c = restore_rows(specified_p6f4a, OI10_R4C3P6F4A_ORIGINALS, OI10_R4C3P6F4A_ADDITIONS)
    assert git_tree(observed_p6f3c) == OI10_R4C3P6F3C_OBSERVED_TREE
    observed_p6f3b = restore_rows(observed_p6f3c, OI10_R4C3P6F3C_ORIGINALS, OI10_R4C3P6F3C_ADDITIONS)
    assert git_tree(observed_p6f3b) == OI10_R4C3P6F3B_OBSERVED_TREE
    qualified_p6f3a = restore_rows(observed_p6f3b, OI10_R4C3P6F3B_ORIGINALS, OI10_R4C3P6F3B_ADDITIONS)
    assert git_tree(qualified_p6f3a) == OI10_R4C3P6F3A_QUALIFIED_TREE
    observed_p6f3 = restore_rows(qualified_p6f3a, OI10_R4C3P6F3A_ORIGINALS, OI10_R4C3P6F3A_ADDITIONS)
    assert git_tree(observed_p6f3) == OI10_R4C3P6F3_OBSERVED_TREE
    specified_p6f2 = restore_rows(observed_p6f3, OI10_R4C3P6F3_ORIGINALS, OI10_R4C3P6F3_ADDITIONS)
    assert git_tree(specified_p6f2) == OI10_R4C3P6F2_SPEC_TREE
    observed_p6f1b = restore_rows(specified_p6f2, OI10_R4C3P6F2_ORIGINALS, OI10_R4C3P6F2_ADDITIONS)
    assert git_tree(observed_p6f1b) == OI10_R4C3P6F1B_OBSERVED_TREE
    observed_p6f1 = restore_rows(observed_p6f1b, OI10_R4C3P6F1B_ORIGINALS, OI10_R4C3P6F1B_ADDITIONS)
    assert git_tree(observed_p6f1) == OI10_R4C3P6F1_OBSERVED_TREE
    measured_p6e3 = restore_rows(observed_p6f1, OI10_R4C3P6F1_ORIGINALS, OI10_R4C3P6F1_ADDITIONS)
    assert git_tree(measured_p6e3) == OI10_R4C3P6E3_MEASURED_TREE
    measured_p6e = restore_rows(measured_p6e3, OI10_R4C3P6E3_ORIGINALS, OI10_R4C3P6E3_ADDITIONS)
    assert git_tree(measured_p6e) == OI10_R4C3P6E_MEASURED_TREE
    observed_p6d = restore_rows(measured_p6e, OI10_R4C3P6E_ORIGINALS, OI10_R4C3P6E_ADDITIONS)
    assert git_tree(observed_p6d) == OI10_R4C3P6D_OBSERVED_TREE
    measured_p6c = restore_rows(observed_p6d, OI10_R4C3P6D_ORIGINALS, OI10_R4C3P6D_ADDITIONS)
    assert git_tree(measured_p6c) == OI10_R4C3P6C_MEASURED_TREE
    measured_p6b = restore_rows(measured_p6c, OI10_R4C3P6C_ORIGINALS, OI10_R4C3P6C_ADDITIONS)
    assert git_tree(measured_p6b) == OI10_R4C3P6B_MEASURED_TREE
    measured_p6a = restore_rows(measured_p6b, OI10_R4C3P6B_ORIGINALS, OI10_R4C3P6B_ADDITIONS)
    assert git_tree(measured_p6a) == OI10_R4C3P6A_MEASURED_TREE
    measured_p6 = restore_rows(measured_p6a, OI10_R4C3P6A_ORIGINALS, OI10_R4C3P6A_ADDITIONS)
    assert git_tree(measured_p6) == OI10_R4C3P6_MEASURED_TREE
    measured_promotion = restore_rows(measured_p6, OI10_R4C3P6_ORIGINALS, OI10_R4C3P6_ADDITIONS)
    assert git_tree(measured_promotion) == OI10_R4C3_MEASURED_TREE
    measured_full_checkpoint = restore_rows(measured_promotion, OI10_R4C3_ORIGINALS, OI10_R4C3_ADDITIONS)
    assert git_tree(measured_full_checkpoint) == OI10_R4C2C2_MEASURED_TREE
    measured_checkpoint = restore_rows(measured_full_checkpoint, OI10_R4C2C2_ORIGINALS, OI10_R4C2C2_ADDITIONS)
    assert git_tree(measured_checkpoint) == OI10_R4C2C1_MEASURED_TREE
    measured_terminal = restore_rows(measured_checkpoint, OI10_R4C2C1_ORIGINALS, OI10_R4C2C1_ADDITIONS)
    assert git_tree(measured_terminal) == OI10_R4C2B2_MEASURED_TREE
    measured_bound = restore_rows(measured_terminal, OI10_R4C2B2_ORIGINALS, OI10_R4C2B2_ADDITIONS)
    assert git_tree(measured_bound) == OI10_R4C2B1_MEASURED_TREE
    measured_journal = restore_rows(measured_bound, OI10_R4C2B1_ORIGINALS, OI10_R4C2B1_ADDITIONS)
    assert git_tree(measured_journal) == OI10_R4C2A_MEASURED_TREE
    measured_model = restore_rows(measured_journal, OI10_R4C2A_ORIGINALS, OI10_R4C2A_ADDITIONS)
    assert git_tree(measured_model) == OI10_R4C1_MEASURED_TREE
    measured_route = restore_rows(measured_model, OI10_R4C1_ORIGINALS, OI10_R4C1_ADDITIONS)
    assert git_tree(measured_route) == OI10_R4B_MEASURED_TREE
    decision_base = restore_rows(measured_route, OI10_R4B_ORIGINALS, OI10_R4B_ADDITIONS)
    assert git_tree(decision_base) == OI10_R4B_BASE_TREE
    accepted_detached = restore_rows(decision_base, OI10_R4A_ORIGINALS, OI10_R4A_ADDITIONS)
    assert git_tree(accepted_detached) == OI10_R3E5_ACCEPTANCE_TREE
    measured_detached = restore_rows(accepted_detached, OI10_R3E5_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(measured_detached) == OI10_R3E5_MEASURED_TREE
    measured_lifecycle = restore_rows(measured_detached, OI10_R3E5_ORIGINALS, OI10_R3E5_ADDITIONS)
    assert git_tree(measured_lifecycle) == OI10_R3E4_MEASURED_TREE
    measured_preparation = restore_rows(measured_lifecycle, OI10_R3E4_ORIGINALS, OI10_R3E4_ADDITIONS)
    assert git_tree(measured_preparation) == OI10_R3E3_MEASURED_TREE
    accepted_admission = restore_rows(measured_preparation, OI10_R3E3_ORIGINALS, OI10_R3E3_ADDITIONS)
    assert git_tree(accepted_admission) == OI10_R3E3_BASE_TREE
    measured_admission = restore_rows(accepted_admission, OI10_R3E2_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(measured_admission) == OI10_R3E2_MEASURED_TREE
    failed_admission = restore_rows(measured_admission, OI10_R3E2_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_admission) == OI10_R3E2_FAILED_TREE
    accepted_consumer = restore_rows(failed_admission, OI10_R3E2_ORIGINALS, OI10_R3E2_ADDITIONS)
    assert git_tree(accepted_consumer) == OI10_R3E2_BASE_TREE
    measured_consumer = restore_rows(accepted_consumer, OI10_R3E1_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(measured_consumer) == OI10_R3E1_MEASURED_TREE
    base = restore_rows(measured_consumer, OI10_R3E1_ORIGINALS, OI10_R3E1_ADDITIONS)
    assert git_tree(base) == OI10_R3E1_BASE_TREE
    measured = restore_rows(base, OI10_R3D5_ACCEPTANCE_ORIGINALS, OI10_R3D5_ACCEPTANCE_ADDITIONS)
    assert git_tree(measured) == OI10_R3D5_MEASURED_TREE
    return measured


def oi09_r2a_producer_rows(rows):
    """Reconstruct producer and failed qualification tree without historical objects.

    Future HEAD deltas must be inverted to this correction baseline here or by
    the shared predecessor-prefix chain before either consumer uses these rows.
    """
    measured_oi10_r3d5 = r3d5_measured_rows(rows)
    measured_oi10_r3d4 = restore_rows(measured_oi10_r3d5, OI10_R3D5_ORIGINALS, OI10_R3D5_ADDITIONS)
    assert git_tree(measured_oi10_r3d4) == OI10_R3D5_BASE_TREE
    measured_oi10_r3d3 = restore_rows(measured_oi10_r3d4, OI10_R3D4_ORIGINALS, OI10_R3D4_ADDITIONS)
    assert git_tree(measured_oi10_r3d3) == OI10_R3D4_BASE_TREE
    measured_oi10_r3d2 = restore_rows(measured_oi10_r3d3, OI10_R3D3_ORIGINALS, OI10_R3D3_ADDITIONS)
    assert git_tree(measured_oi10_r3d2) == OI10_R3D3_BASE_TREE
    measured_oi10_r3d1 = restore_rows(measured_oi10_r3d2, OI10_R3D2_ORIGINALS, OI10_R3D2_ADDITIONS)
    assert git_tree(measured_oi10_r3d1) == OI10_R3D2_BASE_TREE
    measured_oi10_r3c5 = restore_rows(measured_oi10_r3d1, OI10_R3D1_ORIGINALS, OI10_R3D1_ADDITIONS)
    assert git_tree(measured_oi10_r3c5) == OI10_R3D1_BASE_TREE
    measured_oi10_r3c4b = restore_rows(measured_oi10_r3c5, OI10_R3C5_ORIGINALS, OI10_R3C5_ADDITIONS)
    assert git_tree(measured_oi10_r3c4b) == OI10_R3C5_BASE_TREE
    measured_oi10_r3c4a_c1 = restore_rows(measured_oi10_r3c4b, OI10_R3C4B_ORIGINALS, OI10_R3C4B_ADDITIONS)
    assert git_tree(measured_oi10_r3c4a_c1) == OI10_R3C4B_BASE_TREE
    failed_oi10_r3c4a = restore_rows(measured_oi10_r3c4a_c1, OI10_R3C4A_C1_ORIGINALS, OI10_R3C4A_C1_ADDITIONS)
    assert git_tree(failed_oi10_r3c4a) == OI10_R3C4A_C1_FAILED_TREE
    measured_oi10_r3c3 = restore_rows(failed_oi10_r3c4a, OI10_R3C4A_ORIGINALS, OI10_R3C4A_ADDITIONS)
    assert git_tree(measured_oi10_r3c3) == OI10_R3C4A_BASE_TREE
    measured_oi10_r3c2 = restore_rows(measured_oi10_r3c3, OI10_R3C3_ORIGINALS, OI10_R3C3_ADDITIONS)
    assert git_tree(measured_oi10_r3c2) == OI10_R3C3_BASE_TREE
    measured_oi10_r3c1 = restore_rows(measured_oi10_r3c2, OI10_R3C2_ORIGINALS, OI10_R3C2_ADDITIONS)
    assert git_tree(measured_oi10_r3c1) == OI10_R3C2_BASE_TREE
    measured_oi10_r3b = restore_rows(measured_oi10_r3c1, OI10_R3C1_ORIGINALS, OI10_R3C1_ADDITIONS)
    assert git_tree(measured_oi10_r3b) == OI10_R3C1_BASE_TREE
    measured_oi10_r3a = restore_rows(measured_oi10_r3b, OI10_R3B_ORIGINALS, OI10_R3B_ADDITIONS)
    assert git_tree(measured_oi10_r3a) == OI10_R3B_BASE_TREE
    measured_oi10_r2 = restore_rows(measured_oi10_r3a, OI10_R3A_ORIGINALS, OI10_R3A_ADDITIONS)
    assert git_tree(measured_oi10_r2) == OI10_R3A_BASE_TREE
    failed_oi10_r2 = restore_rows(measured_oi10_r2, OI10_R2_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_oi10_r2) == OI10_R2_FAILED_TREE
    measured_oi10_r1 = restore_rows(failed_oi10_r2, OI10_R2_ORIGINALS, OI10_R2_ADDITIONS)
    assert git_tree(measured_oi10_r1) == OI10_R2_BASE_TREE
    measured_r4_3b = restore_rows(measured_oi10_r1, OI10_R1_ORIGINALS, OI10_R1_ADDITIONS)
    assert git_tree(measured_r4_3b) == OI10_R1_BASE_TREE
    failed_r4_3b = restore_rows(measured_r4_3b, OI09_R4_3B_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_r4_3b) == OI09_R4_3B_FAILED_TREE
    measured_r4_3a = restore_rows(failed_r4_3b, OI09_R4_3B_ORIGINALS, OI09_R4_3B_ADDITIONS)
    assert git_tree(measured_r4_3a) == OI09_R4_3B_BASE_TREE
    failed_r4_3a = restore_rows(measured_r4_3a, OI09_R4_3A_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_r4_3a) == OI09_R4_3A_FAILED_TREE
    measured_r4_2b = restore_rows(failed_r4_3a, OI09_R4_3A_ORIGINALS, OI09_R4_3A_ADDITIONS)
    assert git_tree(measured_r4_2b) == OI09_R4_3A_BASE_TREE
    measured_r4_2a = restore_rows(measured_r4_2b, OI09_R4_2B_ORIGINALS, OI09_R4_2B_ADDITIONS)
    assert git_tree(measured_r4_2a) == OI09_R4_2B_BASE_TREE
    failed_r4_2a = restore_rows(measured_r4_2a, OI09_R4_2A_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_r4_2a) == OI09_R4_2A_FAILED_TREE
    measured_r4_1 = restore_rows(failed_r4_2a, OI09_R4_2A_ORIGINALS, OI09_R4_2A_ADDITIONS)
    assert git_tree(measured_r4_1) == OI09_R4_2A_BASE_TREE
    pre_review_r4_1 = restore_rows(measured_r4_1, OI09_R4_1_REVIEW_ORIGINALS, set())
    assert git_tree(pre_review_r4_1) == OI09_R4_1_PRE_REVIEW_TREE
    measured_r3_3 = restore_rows(pre_review_r4_1, OI09_R4_1_ORIGINALS, OI09_R4_1_ADDITIONS)
    assert git_tree(measured_r3_3) == OI09_R4_1_MEASURED_TREE
    measured_r3_2c2 = restore_rows(measured_r3_3, OI09_R3_3_ORIGINALS, OI09_R3_3_ADDITIONS)
    assert git_tree(measured_r3_2c2) == OI09_R3_3_MEASURED_TREE
    pre_review_r3_2c2 = restore_rows(measured_r3_2c2, OI09_R3_2C2_REVIEW_ORIGINALS, set())
    assert git_tree(pre_review_r3_2c2) == OI09_R3_2C2_PRE_REVIEW_TREE
    measured_r3_2c1 = restore_rows(pre_review_r3_2c2, OI09_R3_2C2_ORIGINALS, OI09_R3_2C2_ADDITIONS)
    assert git_tree(measured_r3_2c1) == OI09_R3_2C2_MEASURED_TREE
    pre_review_r3_2c1 = restore_rows(measured_r3_2c1, OI09_R3_2C1_REVIEW_ORIGINALS, set())
    assert git_tree(pre_review_r3_2c1) == OI09_R3_2C1_PRE_REVIEW_TREE
    measured_r3_2b = restore_rows(pre_review_r3_2c1, OI09_R3_2C1_ORIGINALS, OI09_R3_2C1_ADDITIONS)
    assert git_tree(measured_r3_2b) == OI09_R3_2C1_MEASURED_TREE
    measured_r3_2a = restore_rows(measured_r3_2b, OI09_R3_2B_ORIGINALS, OI09_R3_2B_ADDITIONS)
    assert git_tree(measured_r3_2a) == OI09_R3_2B_MEASURED_TREE
    measured_r3_1 = restore_rows(measured_r3_2a, OI09_R3_2A_ORIGINALS, OI09_R3_2A_ADDITIONS)
    assert git_tree(measured_r3_1) == OI09_R3_2A_MEASURED_TREE
    failed_r3_1 = restore_rows(measured_r3_1, OI09_R3_1_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_r3_1) == OI09_R3_1_FAILED_TREE
    measured_r3_0 = restore_rows(failed_r3_1, OI09_R3_1_ORIGINALS, OI09_R3_1_ADDITIONS)
    assert git_tree(measured_r3_0) == OI09_R3_1_MEASURED_TREE
    measured_r2b3 = restore_rows(measured_r3_0, OI09_R3_0_ORIGINALS, OI09_R3_0_ADDITIONS)
    assert git_tree(measured_r2b3) == OI09_R3_0_MEASURED_TREE
    measured_r2b2 = restore_rows(measured_r2b3, OI09_R2B3_ORIGINALS, OI09_R2B3_ADDITIONS)
    assert git_tree(measured_r2b2) == OI09_R2B3_MEASURED_TREE
    corrected = restore_rows(measured_r2b2, OI09_R2B2_ORIGINALS, OI09_R2B2_ADDITIONS)
    assert git_tree(corrected) == OI09_R2B2_MEASURED_TREE
    failed = restore_rows(corrected, OI09_R2B1_CORRECTION_ORIGINALS, set())
    assert git_tree(failed) == OI09_R2B1_FAILED_TREE
    producer = restore_rows(failed, OI09_R2B1_ORIGINALS, OI09_R2B1_ADDITIONS)
    assert git_tree(producer) == OI09_R2B1_MEASURED_TREE
    return failed, producer


def f2k6b2d2b_historical_rows(measured_oi09_r2a, record_testsuite_property=lambda *_: None):
    """Reconstruct measured F2k.6B.2d.2b rows using the existing pinned chain."""
    measured_oi09_r1 = restore_rows(measured_oi09_r2a, OI09_R2A_ORIGINALS, OI09_R2A_ADDITIONS)
    assert git_tree(measured_oi09_r1) == OI09_R2A_MEASURED_TREE
    record_testsuite_property("oi09_r2a_reconstructed_measured_r1_tree", OI09_R2A_MEASURED_TREE)
    measured_f2k6d3b = restore_rows(measured_oi09_r1, OI09_R1_ORIGINALS, OI09_R1_ADDITIONS)
    assert git_tree(measured_f2k6d3b) == OI09_R1_MEASURED_TREE
    record_testsuite_property("oi09_r1_reconstructed_measured_f2k6d3b_tree", OI09_R1_MEASURED_TREE)
    measured_f2k6d3a = restore_rows(measured_f2k6d3b, F2K6D3B_ORIGINALS, F2K6D3B_ADDITIONS)
    assert git_tree(measured_f2k6d3a) == F2K6D3B_MEASURED_TREE
    record_testsuite_property("f2k6d3b_reconstructed_measured_tree", F2K6D3B_MEASURED_TREE)
    second_correction_parent = restore_rows(measured_f2k6d3a, F2K6D3_SECOND_CORRECTION_ORIGINALS, set())
    assert git_tree(second_correction_parent) == F2K6D3_SECOND_CORRECTION_PARENT_TREE
    record_testsuite_property("f2k6d3_second_correction_reconstructed_parent_tree", F2K6D3_SECOND_CORRECTION_PARENT_TREE)
    first_corrected_f2k6d3 = restore_rows(second_correction_parent, F2K6D3_SECOND_CORRECTION_OI_ORIGINAL, set())
    assert git_tree(first_corrected_f2k6d3) == F2K6D3_FIRST_CORRECTED_TESTED_TREE
    record_testsuite_property("f2k6d3_second_correction_reconstructed_measured_tree", F2K6D3_FIRST_CORRECTED_TESTED_TREE)
    failed_f2k6d3 = restore_rows(first_corrected_f2k6d3, F2K6D3_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_f2k6d3) == F2K6D3_FAILED_TREE
    record_testsuite_property("f2k6d3_correction_reconstructed_failed_tree", F2K6D3_FAILED_TREE)
    parent_f2k6d3 = restore_rows(failed_f2k6d3, F2K6D3_ORIGINALS, F2K6D3_ADDITIONS)
    assert git_tree(parent_f2k6d3) == F2K6D3_PARENT_TREE
    record_testsuite_property("f2k6d3_reconstructed_concurrent_parent_tree", F2K6D3_PARENT_TREE)
    central_f2k6d2 = restore_rows(parent_f2k6d3, F2K6D3_CENTRAL_OI_ORIGINAL, set())
    assert git_tree(central_f2k6d2) == F2K6D2_CENTRAL_TESTED_TREE
    record_testsuite_property("f2k6d3_reconstructed_central_f2k6d2_tree", F2K6D2_CENTRAL_TESTED_TREE)
    native_f2k6d2 = restore_rows(central_f2k6d2, F2K6D3_NATIVE_OI_ORIGINAL, set())
    assert git_tree(native_f2k6d2) == F2K6D2_NATIVE_TESTED_TREE
    record_testsuite_property("f2k6d3_reconstructed_native_f2k6d2_tree", F2K6D2_NATIVE_TESTED_TREE)
    refinement_parent_f2k6d2 = restore_rows(native_f2k6d2, F2K6D2_REFINEMENT_ORIGINALS, set())
    assert git_tree(refinement_parent_f2k6d2) == F2K6D2_REFINEMENT_PARENT_TREE
    record_testsuite_property("f2k6d2_refinement_reconstructed_concurrent_parent_tree", F2K6D2_REFINEMENT_PARENT_TREE)
    draft_f2k6d2 = restore_rows(refinement_parent_f2k6d2, F2K6D2_REFINEMENT_CONCURRENT_OI_ORIGINAL, set())
    assert git_tree(draft_f2k6d2) == F2K6D2_DRAFT_TREE
    record_testsuite_property("f2k6d2_refinement_reconstructed_draft_tree", F2K6D2_DRAFT_TREE)
    parent_f2k6d2 = restore_rows(draft_f2k6d2, F2K6D2_ORIGINALS, F2K6D2_ADDITIONS)
    assert git_tree(parent_f2k6d2) == F2K6D2_PARENT_TREE
    record_testsuite_property("f2k6d2_reconstructed_concurrent_parent_tree", F2K6D2_PARENT_TREE)
    tested_f2k6d1 = restore_rows(parent_f2k6d2, F2K6D2_CONCURRENT_OI_ORIGINAL, set())
    assert git_tree(tested_f2k6d1) == F2K6D1_TESTED_TREE
    record_testsuite_property("f2k6d2_reconstructed_f2k6d1_tested_tree", F2K6D1_TESTED_TREE)
    parent_f2k6d1 = restore_rows(tested_f2k6d1, F2K6D1_ORIGINALS, F2K6D1_ADDITIONS)
    assert git_tree(parent_f2k6d1) == F2K6D1_PARENT_TREE
    record_testsuite_property("f2k6d1_reconstructed_concurrent_parent_tree", F2K6D1_PARENT_TREE)
    tested_f2k6c4 = restore_rows(parent_f2k6d1, F2K6D1_CONCURRENT_OI_ORIGINAL, set())
    assert git_tree(tested_f2k6c4) == F2K6C4_TESTED_TREE
    record_testsuite_property("f2k6d1_reconstructed_f2k6c4_tested_tree", F2K6C4_TESTED_TREE)
    draft_f2k6c4 = restore_rows(tested_f2k6c4, F2K6C4_REFINEMENT_ORIGINALS, set())
    assert git_tree(draft_f2k6c4) == F2K6C4_DRAFT_TREE
    record_testsuite_property("f2k6c4_refinement_reconstructed_draft_tree", F2K6C4_DRAFT_TREE)
    tested_f2k6c3 = restore_rows(draft_f2k6c4, F2K6C4_ORIGINALS, F2K6C4_ADDITIONS)
    assert git_tree(tested_f2k6c3) == F2K6C3_TESTED_TREE
    record_testsuite_property("f2k6c4_reconstructed_f2k6c3_tested_tree", F2K6C3_TESTED_TREE)
    tested_f2k6c2 = restore_rows(tested_f2k6c3, F2K6C3_ORIGINALS, F2K6C3_ADDITIONS)
    assert git_tree(tested_f2k6c2) == F2K6C2_TESTED_TREE
    record_testsuite_property("f2k6c3_reconstructed_f2k6c2_tested_tree", F2K6C2_TESTED_TREE)
    draft_f2k6c2 = restore_rows(tested_f2k6c2, F2K6C2_REFINEMENT_ORIGINALS, set())
    assert git_tree(draft_f2k6c2) == F2K6C2_DRAFT_TREE
    record_testsuite_property("f2k6c2_refinement_reconstructed_draft_tree", F2K6C2_DRAFT_TREE)
    tested_f2k6c1 = restore_rows(draft_f2k6c2, F2K6C2_ORIGINALS, F2K6C2_ADDITIONS)
    assert git_tree(tested_f2k6c1) == F2K6C1_TESTED_TREE
    record_testsuite_property("f2k6c2_reconstructed_f2k6c1_tested_tree", F2K6C1_TESTED_TREE)
    failed_f2k6c1 = restore_rows(tested_f2k6c1, F2K6C1_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_f2k6c1) == F2K6C1_FAILED_TREE
    record_testsuite_property("f2k6c1_correction_reconstructed_failed_tree", F2K6C1_FAILED_TREE)
    tested_f2k6b2e = restore_rows(failed_f2k6c1, F2K6C1_ORIGINALS, F2K6C1_ADDITIONS)
    assert git_tree(tested_f2k6b2e) == F2K6B2E_TESTED_TREE
    record_testsuite_property("f2k6c1_reconstructed_f2k6b2e_tested_tree", F2K6B2E_TESTED_TREE)
    tested_f2k6b2d2d = restore_rows(tested_f2k6b2e, F2K6B2E_ORIGINALS, F2K6B2E_ADDITIONS)
    assert git_tree(tested_f2k6b2d2d) == F2K6B2D2D_TESTED_TREE
    record_testsuite_property("f2k6b2e_reconstructed_f2k6b2d2d_tested_tree", F2K6B2D2D_TESTED_TREE)
    tested_f2k6b2d2c = restore_rows(tested_f2k6b2d2d, F2K6B2D2D_ORIGINALS, F2K6B2D2D_ADDITIONS)
    assert git_tree(tested_f2k6b2d2c) == F2K6B2D2C_TESTED_TREE
    record_testsuite_property("f2k6b2d2d_reconstructed_f2k6b2d2c_tested_tree", F2K6B2D2C_TESTED_TREE)
    tested_f2k6b2d2b = restore_rows(tested_f2k6b2d2c, F2K6B2D2C_ORIGINALS, F2K6B2D2C_ADDITIONS)
    assert git_tree(tested_f2k6b2d2b) == F2K6B2D2B_TESTED_TREE
    record_testsuite_property("f2k6b2d2c_reconstructed_f2k6b2d2b_tested_tree", F2K6B2D2B_TESTED_TREE)
    return tested_f2k6b2d2b


def test_pre_extraction_tree_is_exactly_pinned(record_testsuite_property):
    original_record=record_testsuite_property
    reverse_receipts={}
    def record_testsuite_property(name,value):
        if name.startswith("oi10_p7_1d_") and "reconstructed" in name and not name.startswith("oi10_p7_1d_36_"):
            assert name not in reverse_receipts
            reverse_receipts[name]=value
        original_record(name,value)
    rows = tree_rows()
    assert len(rows) == EXPECTED_ENTRY_COUNT
    failed_oi09_r2b1, measured_oi09_r2a = oi09_r2a_producer_rows(rows)
    record_testsuite_property("p9_2_reconstructed_accepted_p9_1_tree", P9_2_PREDECESSOR_TREE)
    record_testsuite_property("p9_1_reconstructed_accepted_p8_4_tree", P9_1_PREDECESSOR_TREE)
    record_testsuite_property("p8_4_reconstructed_accepted_p8_3a_tree", P8_4_PREDECESSOR_TREE)
    record_testsuite_property("p8_3a_reconstructed_failed_p8_3_tree", P8_3A_PREDECESSOR_TREE)
    record_testsuite_property("p8_3_reconstructed_accepted_p8_2c_tree", P8_3_PREDECESSOR_TREE)
    record_testsuite_property("p8_2c_reconstructed_accepted_p8_2b1_tree", P8_2C_PREDECESSOR_TREE)
    record_testsuite_property("p8_2b1_reconstructed_failed_p8_2b_tree", P8_2B1_PREDECESSOR_TREE)
    record_testsuite_property("p8_2b_reconstructed_accepted_p8_2a_tree", P8_2B_PREDECESSOR_TREE)
    record_testsuite_property("p8_2a_reconstructed_accepted_p8_1a_tree", P8_2A_PREDECESSOR_TREE)
    record_testsuite_property("p8_1a_reconstructed_failed_p8_1_tree", P8_1A_PREDECESSOR_TREE)
    record_testsuite_property("p8_1_reconstructed_p8_0_tree", P8_1_PREDECESSOR_TREE)
    record_testsuite_property("p8_0_reconstructed_p7_consolidation_tree", P8_0_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_consolidation_reconstructed_p7_4_4_tree", OI10_P7_C_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_4_4_reconstructed_p7_4_3_tree", OI10_P7_4_4_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_4_3_reconstructed_p7_4_2_tree", OI10_P7_4_3_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_4_2_reconstructed_p7_4_1_tree", OI10_P7_4_2_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_4_1_reconstructed_p7_3_4_tree", OI10_P7_4_1_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_3_4_reconstructed_p7_3_3_tree", OI10_P7_3_4_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_3_3_reconstructed_p7_3_2_tree", OI10_P7_3_3_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_3_2_reconstructed_p7_3_1_tree", OI10_P7_3_2_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_3_1_reconstructed_p7_2_5_tree", OI10_P7_3_1_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_2_5_reconstructed_p7_2_4_tree", OI10_P7_2_5_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_2_4_reconstructed_p7_2_3_tree", OI10_P7_2_4_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_2_3_reconstructed_p7_2_2_tree", OI10_P7_2_3_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_2_2_reconstructed_p7_2_1_tree", OI10_P7_2_2_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_2_1_reconstructed_lineage_tree", OI10_P7_2_1_PREDECESSOR_TREE)
    record_testsuite_property("ae46_lineage_reconstructed_p7_1f_3_candidate_tree", AE46_LINEAGE_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1f_3_reconstructed_p7_1f_2_tree", OI10_P7_1F_3_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1f_2_reconstructed_p7_1f_1_tree", OI10_P7_1F_2_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1f_1_reconstructed_p7_1e_13_tree", OI10_P7_1F_1_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_13_reconstructed_p7_1e_12_tree", OI10_P7_1E_13_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_12_reconstructed_p7_1e_11_tree", OI10_P7_1E_12_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_11_reconstructed_p7_1e_10_tree", OI10_P7_1E_11_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_10_reconstructed_p7_1e_9_tree", OI10_P7_1E_10_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_9_reconstructed_p7_1e_8_tree", OI10_P7_1E_9_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_8_reconstructed_p7_1e_7_tree", OI10_P7_1E_8_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_7_reconstructed_p7_1e_6_tree", OI10_P7_1E_7_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_6_reconstructed_p7_1e_5_tree", OI10_P7_1E_6_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_5_reconstructed_p7_1e_4_tree", OI10_P7_1E_5_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_4_reconstructed_p7_1e_3_tree", OI10_P7_1E_4_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_3_reconstructed_p7_1e_2_tree", OI10_P7_1E_3_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_2_reconstructed_p7_1e_1_tree", OI10_P7_1E_2_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1e_1_reconstructed_p7_1d_36_tree", OI10_P7_1E_1_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_36_reconstructed_p7_1d_35_tree", OI10_P7_1D_36_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_35_reconstructed_p7_1d_34_tree", OI10_P7_1D_35_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_34_reconstructed_p7_1d_33_tree", OI10_P7_1D_34_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_33_reconstructed_p7_1d_32_tree", OI10_P7_1D_33_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_32_reconstructed_p7_1d_31a_tree", OI10_P7_1D_32_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_31a_reconstructed_failed_p7_1d_31_tree", OI10_P7_1D_31A_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_31_reconstructed_p7_1d_30_tree", OI10_P7_1D_31_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_30_reconstructed_p7_1d_29_tree", OI10_P7_1D_30_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_29_reconstructed_p7_1d_28_tree", OI10_P7_1D_29_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_28_reconstructed_p7_1d_27_tree", OI10_P7_1D_28_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_27_reconstructed_p7_1d_26_tree", OI10_P7_1D_27_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_26_reconstructed_p7_1d_25_tree", OI10_P7_1D_26_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_25_reconstructed_p7_1d_24_tree", OI10_P7_1D_25_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_24_reconstructed_p7_1d_23_tree", OI10_P7_1D_24_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_23_reconstructed_p7_1d_22_tree", OI10_P7_1D_23_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_22_reconstructed_p7_1d_21_tree", OI10_P7_1D_22_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_21_reconstructed_p7_1d_20_tree", OI10_P7_1D_21_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_20_reconstructed_p7_1d_19_tree", OI10_P7_1D_20_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_19_reconstructed_p7_1d_18_tree", OI10_P7_1D_19_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_18_reconstructed_p7_1d_17_tree", OI10_P7_1D_18_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_17_reconstructed_p7_1d_16_tree", OI10_P7_1D_17_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_16_reconstructed_p7_1d_15_tree", OI10_P7_1D_16_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_15_reconstructed_p7_1d_14a_tree", OI10_P7_1D_15_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_14a_reconstructed_failed_p7_1d_14_tree", OI10_P7_1D_14A_FAILED_TREE)
    record_testsuite_property("oi10_p7_1d_14_reconstructed_p7_1d_13_tree", OI10_P7_1D_14_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_13_reconstructed_p7_1d_12_tree", OI10_P7_1D_13_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_12_reconstructed_p7_1d_11_tree", OI10_P7_1D_12_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_11_reconstructed_p7_1d_10_tree", OI10_P7_1D_11_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_10_reconstructed_p7_1d_9_tree", OI10_P7_1D_10_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_9_reconstructed_p7_1d_8_tree", OI10_P7_1D_9_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_8_reconstructed_p7_1d_7_tree", OI10_P7_1D_8_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_7_reconstructed_p7_1d_6_tree", OI10_P7_1D_7_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_6_reconstructed_p7_1d_5_tree", OI10_P7_1D_6_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_5_reconstructed_p7_1d_4_tree", OI10_P7_1D_5_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_4_reconstructed_p7_1d_3_tree", OI10_P7_1D_4_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_3_reconstructed_p7_1d_2a_tree", OI10_P7_1D_3_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_2a_reconstructed_failed_tree", OI10_P7_1D_2A_FAILED_TREE)
    record_testsuite_property("oi10_p7_1d_2_reconstructed_p7_1d_1_tree", OI10_P7_1D_2_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1d_1_reconstructed_p7_1c_8_tree", OI10_P7_1D_1_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1c_8_reconstructed_intervening_tree", OI10_P7_1C_8_INTERVENING_TREE)
    record_testsuite_property("oi10_p7_1c_8_reconstructed_accepted_tree", OI10_P7_1C_8_ACCEPTED_TREE)
    record_testsuite_property("oi10_p7_1c_fixture_reconstructed_residual_tree", OI10_P7_1C_FIXTURE_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1c_residual_reconstructed_behavior_tree", OI10_P7_1C_RESIDUAL_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1c_behavior_reconstructed_oi16_c1_tree", OI10_P7_1C_BEHAVIOR_PREDECESSOR_TREE)
    record_testsuite_property("oi16_c1_reconstructed_p7_1c_route_tree", OI16_C1_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1c_route_reconstructed_measurement_tree", OI10_P7_1C_ROUTE_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1c_measurement_reconstructed_p7_1b_tree", OI10_P7_1C_MEASUREMENT_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1b_closure_reconstructed_remaining_effect_tree", OI10_P7_1B_CLOSURE_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1b_remaining_effect_reconstructed_audit_effect_tree", OI10_P7_1B_REMAINING_EFFECT_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1b_audit_effect_reconstructed_graph_effect_tree", OI10_P7_1B_AUDIT_EFFECT_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1b_effect_reconstructed_accepted_triage_tree", OI10_P7_1B_EFFECT_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1b_triage_reconstructed_published_transport_tree", OI10_P7_1B_TRIAGE_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1b_transport_reconstructed_failed_measurement_tree", OI10_P7_1B_TRANSPORT_FAILED_TREE)
    record_testsuite_property("oi10_p7_1b_measurement_reconstructed_p7_1a_closure_tree", OI10_P7_1B_MEASUREMENT_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_closure_reconstructed_dynamic_37_tree", OI10_P7_1A_CLOSURE_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_dynamic_37_reconstructed_dynamic_36_tree", OI10_P7_1A_DYNAMIC_37_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_dynamic_36_reconstructed_dynamic_35_tree", OI10_P7_1A_DYNAMIC_36_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_dynamic_35_reconstructed_dynamic_34_tree", OI10_P7_1A_DYNAMIC_35_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_dynamic_34_reconstructed_dynamic_33_tree", OI10_P7_1A_DYNAMIC_34_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_dynamic_33_reconstructed_test_factory_32_tree", OI10_P7_1A_DYNAMIC_33_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_32_reconstructed_test_factory_31_tree", OI10_P7_1A_TEST_FACTORY_32_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_31_reconstructed_test_factory_30_tree", OI10_P7_1A_TEST_FACTORY_31_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_30_reconstructed_test_factory_29_tree", OI10_P7_1A_TEST_FACTORY_30_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_29_reconstructed_test_factory_28_tree", OI10_P7_1A_TEST_FACTORY_29_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_28_reconstructed_test_factory_27_tree", OI10_P7_1A_TEST_FACTORY_28_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_27_reconstructed_test_factory_26_tree", OI10_P7_1A_TEST_FACTORY_27_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_26_reconstructed_test_factory_25_tree", OI10_P7_1A_TEST_FACTORY_26_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_25_reconstructed_test_factory_24_tree", OI10_P7_1A_TEST_FACTORY_25_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_24_reconstructed_test_factory_23_tree", OI10_P7_1A_TEST_FACTORY_24_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_23_reconstructed_test_factory_22_tree", OI10_P7_1A_TEST_FACTORY_23_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_22_reconstructed_test_factory_21_tree", OI10_P7_1A_TEST_FACTORY_22_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_21_reconstructed_test_factory_20_tree", OI10_P7_1A_TEST_FACTORY_21_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_20_reconstructed_test_factory_19_tree", OI10_P7_1A_TEST_FACTORY_20_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_19_reconstructed_test_factory_18_tree", OI10_P7_1A_TEST_FACTORY_19_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_18_reconstructed_test_factory_17_tree", OI10_P7_1A_TEST_FACTORY_18_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_17_reconstructed_test_factory_16_tree", OI10_P7_1A_TEST_FACTORY_17_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_16_reconstructed_test_factory_15_tree", OI10_P7_1A_TEST_FACTORY_16_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_15_reconstructed_test_factory_14_tree", OI10_P7_1A_TEST_FACTORY_15_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_14_reconstructed_test_factory_13_tree", OI10_P7_1A_TEST_FACTORY_14_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_13_reconstructed_test_factory_12_tree", OI10_P7_1A_TEST_FACTORY_13_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_12_reconstructed_test_factory_11_tree", OI10_P7_1A_TEST_FACTORY_12_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_11_reconstructed_test_factory_10_tree", OI10_P7_1A_TEST_FACTORY_11_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_10_reconstructed_test_factory_9_tree", OI10_P7_1A_TEST_FACTORY_10_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_9_reconstructed_test_factory_8_tree", OI10_P7_1A_TEST_FACTORY_9_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_8_reconstructed_test_factory_7_tree", OI10_P7_1A_TEST_FACTORY_8_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_7_reconstructed_test_factory_6_tree", OI10_P7_1A_TEST_FACTORY_7_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_6_reconstructed_test_factory_5_tree", OI10_P7_1A_TEST_FACTORY_6_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_5_reconstructed_test_factory_4_tree", OI10_P7_1A_TEST_FACTORY_5_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_4_reconstructed_test_factory_3_tree", OI10_P7_1A_TEST_FACTORY_4_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_3_reconstructed_test_factory_2_tree", OI10_P7_1A_TEST_FACTORY_3_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_2_reconstructed_test_factory_1_tree", OI10_P7_1A_TEST_FACTORY_2_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_test_factory_1_reconstructed_tools_research_3_tree", OI10_P7_1A_TEST_FACTORY_1_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_tools_research_factory_3_reconstructed_tools_research_2_tree", OI10_P7_1A_TOOLS_RESEARCH_FACTORY_3_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_tools_research_factory_2_reconstructed_tools_research_1_tree", OI10_P7_1A_TOOLS_RESEARCH_FACTORY_2_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_tools_research_factory_1_reconstructed_replacement_3_tree", OI10_P7_1A_TOOLS_RESEARCH_FACTORY_1_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_operational_replacement_3_reconstructed_replacement_2_tree", OI10_P7_1A_OPERATIONAL_REPLACEMENT_3_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_operational_replacement_2_reconstructed_replacement_1_tree", OI10_P7_1A_OPERATIONAL_REPLACEMENT_2_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_operational_replacement_1_reconstructed_deepcopy_tree", OI10_P7_1A_OPERATIONAL_REPLACEMENT_1_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_remaining_operational_deepcopy_reconstructed_ae29_tree", OI10_P7_1A_REMAINING_OPERATIONAL_DEEPCOPY_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_ae29_deepcopy_reconstructed_decision_proposal_tree", OI10_P7_1A_AE29_DEEPCOPY_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_decision_proposal_deepcopy_reconstructed_analysis_tree", OI10_P7_1A_DECISION_PROPOSAL_DEEPCOPY_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_analysis_evidence_deepcopy_reconstructed_backend_tree", OI10_P7_1A_ANALYSIS_EVIDENCE_DEEPCOPY_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_backend_deepcopy_reconstructed_indirect_factory_tree", OI10_P7_1A_BACKEND_DEEPCOPY_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_indirect_factory_reconstructed_direct_ledger_tree", OI10_P7_1A_INDIRECT_FACTORY_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_direct_ledger_reconstructed_structural_tree", OI10_P7_1A_DIRECT_LEDGER_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_structural_reconstructed_semantic_tree", OI10_P7_1A_STRUCTURAL_TEST_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_semantic_graph_reconstructed_scientific_tree", OI10_P7_1A_SEMANTIC_GRAPH_TEST_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_scientific_reconstructed_native_tree", OI10_P7_1A_SCIENTIFIC_TEST_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_native_reconstructed_audit_tree", OI10_P7_1A_NATIVE_TEST_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_audit_reconstructed_verification_tree", OI10_P7_1A_AUDIT_TEST_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_verification_reconstructed_evolution_tree", OI10_P7_1A_VERIFICATION_TEST_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_evolution_reconstructed_tool_tree", OI10_P7_1A_EVOLUTION_TEST_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_tool_reconstructed_classification_tree", OI10_P7_1A_TOOL_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_classified_reconstructed_accepted_tree", OI10_P7_1A_CLASSIFIED_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_scope_reconstructed_failed_tree", OI10_P7_1A_SCOPE_FAILED_TREE)
    record_testsuite_property("oi10_p7_1a_scan_reconstructed_predecessor", OI10_P7_1A_SCAN_PREDECESSOR_TREE)
    record_testsuite_property("oi10_p7_1a_reconstructed_qualified_p6f5c_tree", OI10_P7_1A_PREDECESSOR_TREE)
    record_testsuite_property("oi10_r4c3p6f5c_reconstructed_p6f5b_diagnostic_tree", OI10_R4C3P6F5B_DIAGNOSTIC_TREE)
    record_testsuite_property("oi10_r4c3p6f5b_reconstructed_p6f5a_native_diagnostic_tree", OI10_R4C3P6F5A_NATIVE_DIAGNOSTIC_TREE)
    record_testsuite_property("oi10_r4c3p6f5a_native_reconstructed_p6f5a_diagnostic_tree", OI10_R4C3P6F5A_DIAGNOSTIC_TREE)
    record_testsuite_property("oi10_r4c3p6f5a_reconstructed_p6f4f_diagnostic_tree", OI10_R4C3P6F4F_DIAGNOSTIC_TREE)
    record_testsuite_property("oi10_r4c3p6f4f_reconstructed_p6f4e_diagnostic_tree", OI10_R4C3P6F4E_DIAGNOSTIC_TREE)
    record_testsuite_property("oi10_r4c3p6f4e_reconstructed_p6f4d_diagnostic_tree", OI10_R4C3P6F4D_DIAGNOSTIC_TREE)
    record_testsuite_property("oi10_r4c3p6f4d_reconstructed_qualified_p6f4c_tree", OI10_R4C3P6F4C_QUALIFIED_TREE)
    record_testsuite_property("oi10_r4c3p6f4c_reconstructed_qualified_p6f4b1_tree", OI10_R4C3P6F4B1_QUALIFIED_TREE)
    record_testsuite_property("oi10_r4c3p6f4b1_reconstructed_observed_p6f4b_tree", OI10_R4C3P6F4B_OBSERVED_TREE)
    record_testsuite_property("oi10_r4c3p6f4b_reconstructed_specified_p6f4a_tree", OI10_R4C3P6F4A_SPEC_TREE)
    record_testsuite_property("oi10_r4c3p6f4a_reconstructed_observed_p6f3c_tree", OI10_R4C3P6F3C_OBSERVED_TREE)
    record_testsuite_property("oi10_r4c3p6f3c_reconstructed_observed_p6f3b_tree", OI10_R4C3P6F3B_OBSERVED_TREE)
    record_testsuite_property("oi10_r4c3p6f3b_reconstructed_qualified_p6f3a_tree", OI10_R4C3P6F3A_QUALIFIED_TREE)
    record_testsuite_property("oi10_r4c3p6f3a_reconstructed_observed_p6f3_tree", OI10_R4C3P6F3_OBSERVED_TREE)
    record_testsuite_property("oi10_r4c3p6f3_reconstructed_specified_p6f2_tree", OI10_R4C3P6F2_SPEC_TREE)
    record_testsuite_property("oi10_r4c3p6f2_reconstructed_observed_p6f1b_tree", OI10_R4C3P6F1B_OBSERVED_TREE)
    record_testsuite_property("oi10_r4c3p6f1b_reconstructed_observed_p6f1_tree", OI10_R4C3P6F1_OBSERVED_TREE)
    record_testsuite_property("oi10_r4c3p6f1_reconstructed_measured_p6e3_tree", OI10_R4C3P6E3_MEASURED_TREE)
    record_testsuite_property("oi10_r4c3p6e3_reconstructed_measured_p6e_tree", OI10_R4C3P6E_MEASURED_TREE)
    record_testsuite_property("oi10_r4c3p6e_reconstructed_observed_p6d_tree", OI10_R4C3P6D_OBSERVED_TREE)
    record_testsuite_property("oi10_r4c3p6d_reconstructed_measured_p6c_tree", OI10_R4C3P6C_MEASURED_TREE)
    record_testsuite_property("oi10_r4c3p6c_reconstructed_measured_p6b_tree", OI10_R4C3P6B_MEASURED_TREE)
    record_testsuite_property("oi10_r4c3p6b_reconstructed_measured_p6a_tree", OI10_R4C3P6A_MEASURED_TREE)
    record_testsuite_property("oi10_r4c3p6a_reconstructed_measured_p6_tree", OI10_R4C3P6_MEASURED_TREE)
    record_testsuite_property("oi10_r4c3p6_reconstructed_measured_promotion_tree", OI10_R4C3_MEASURED_TREE)
    record_testsuite_property("oi10_r4c3_reconstructed_measured_r4c2c2_tree", OI10_R4C2C2_MEASURED_TREE)
    record_testsuite_property("oi10_r4c2c2_reconstructed_measured_r4c2c1_tree", OI10_R4C2C1_MEASURED_TREE)
    record_testsuite_property("oi10_r4c2c1_reconstructed_measured_r4c2b2_tree", OI10_R4C2B2_MEASURED_TREE)
    record_testsuite_property("oi10_r4c2b2_reconstructed_measured_r4c2b1_tree", OI10_R4C2B1_MEASURED_TREE)
    record_testsuite_property("oi10_r4c2b1_reconstructed_measured_r4c2a_tree", OI10_R4C2A_MEASURED_TREE)
    record_testsuite_property("oi10_r4c2a_reconstructed_measured_r4c1_tree", OI10_R4C1_MEASURED_TREE)
    record_testsuite_property("oi10_r4c1_reconstructed_measured_r4b_tree", OI10_R4B_MEASURED_TREE)
    record_testsuite_property("oi10_r4b_reconstructed_decision_tree", OI10_R4B_BASE_TREE)
    record_testsuite_property("oi10_r4b_reconstructed_r3e5_acceptance_tree", OI10_R3E5_ACCEPTANCE_TREE)
    record_testsuite_property("oi10_r4b_reconstructed_measured_r3e5_tree", OI10_R3E5_MEASURED_TREE)
    record_testsuite_property("oi10_r3e5_reconstructed_measured_r3e4_tree", OI10_R3E4_MEASURED_TREE)
    record_testsuite_property("oi10_r3e4_reconstructed_measured_r3e3_tree", OI10_R3E3_MEASURED_TREE)
    record_testsuite_property("oi10_r3e3_reconstructed_acceptance_base_tree", OI10_R3E3_BASE_TREE)
    record_testsuite_property("oi10_r3e3_reconstructed_measured_r3e2_tree", OI10_R3E2_MEASURED_TREE)
    record_testsuite_property("oi10_r3e2_correction_reconstructed_failed_tree", OI10_R3E2_FAILED_TREE)
    record_testsuite_property("oi10_r3e2_reconstructed_acceptance_base_tree", OI10_R3E2_BASE_TREE)
    record_testsuite_property("oi10_r3e2_reconstructed_measured_r3e1_tree", OI10_R3E1_MEASURED_TREE)
    record_testsuite_property("oi10_r3e1_reconstructed_decision_base_tree", OI10_R3E1_BASE_TREE)
    record_testsuite_property("oi10_r3e1_reconstructed_measured_r3d5_tree", OI10_R3D5_MEASURED_TREE)
    record_testsuite_property("oi10_r3d5_reconstructed_measured_r3d4_tree", OI10_R3D5_BASE_TREE)
    record_testsuite_property("oi10_r3d4_reconstructed_measured_r3d3_tree", OI10_R3D4_BASE_TREE)
    record_testsuite_property("oi10_r3d3_reconstructed_measured_r3d2_tree", OI10_R3D3_BASE_TREE)
    record_testsuite_property("oi10_r3d2_reconstructed_measured_r3d1_tree", OI10_R3D2_BASE_TREE)
    record_testsuite_property("oi10_r3d1_reconstructed_measured_r3c5_tree", OI10_R3D1_BASE_TREE)
    record_testsuite_property("oi10_r3c5_reconstructed_measured_r3c4b_tree", OI10_R3C5_BASE_TREE)
    record_testsuite_property("oi10_r3c4b_reconstructed_measured_r3c4a_c1_tree", OI10_R3C4B_BASE_TREE)
    record_testsuite_property("oi10_r3c4a_c1_reconstructed_failed_r3c4a_tree", OI10_R3C4A_C1_FAILED_TREE)
    record_testsuite_property("oi10_r3c4a_reconstructed_measured_r3c3_tree", OI10_R3C4A_BASE_TREE)
    record_testsuite_property("oi10_r3c3_reconstructed_measured_r3c2_tree", OI10_R3C3_BASE_TREE)
    record_testsuite_property("oi10_r3c2_reconstructed_measured_r3c1_tree", OI10_R3C2_BASE_TREE)
    record_testsuite_property("oi10_r3c1_reconstructed_measured_r3b_tree", OI10_R3C1_BASE_TREE)
    record_testsuite_property("oi10_r3b_reconstructed_measured_r3a_tree", OI10_R3B_BASE_TREE)
    record_testsuite_property("oi10_r3a_reconstructed_measured_r2_tree", OI10_R3A_BASE_TREE)
    record_testsuite_property("oi10_r2_reconstructed_failed_tree", OI10_R2_FAILED_TREE)
    record_testsuite_property("oi10_r2_reconstructed_measured_r1_tree", OI10_R2_BASE_TREE)
    record_testsuite_property("oi10_r1_reconstructed_measured_r4_3b_tree", OI10_R1_BASE_TREE)
    record_testsuite_property("oi09_r4_3b_reconstructed_failed_tree", OI09_R4_3B_FAILED_TREE)
    record_testsuite_property("oi09_r4_3b_reconstructed_measured_r4_3a_tree", OI09_R4_3B_BASE_TREE)
    record_testsuite_property("oi09_r4_3a_reconstructed_failed_tree", OI09_R4_3A_FAILED_TREE)
    record_testsuite_property("oi09_r4_3a_reconstructed_measured_r4_2b_tree", OI09_R4_3A_BASE_TREE)
    record_testsuite_property("oi09_r4_2b_reconstructed_measured_r4_2a_tree", OI09_R4_2B_BASE_TREE)
    record_testsuite_property("oi09_r4_2a_reconstructed_failed_tree", OI09_R4_2A_FAILED_TREE)
    record_testsuite_property("oi09_r4_2a_reconstructed_measured_r4_1_tree", OI09_R4_2A_BASE_TREE)
    record_testsuite_property("oi09_r4_1_review_reconstructed_unmeasured_tree", OI09_R4_1_PRE_REVIEW_TREE)
    record_testsuite_property("oi09_r4_1_reconstructed_measured_r3_3_tree", OI09_R4_1_MEASURED_TREE)
    record_testsuite_property("oi09_r3_3_reconstructed_measured_r3_2c2_tree", OI09_R3_3_MEASURED_TREE)
    record_testsuite_property("oi09_r3_2c2_review_reconstructed_unmeasured_tree", OI09_R3_2C2_PRE_REVIEW_TREE)
    record_testsuite_property("oi09_r3_2c2_reconstructed_measured_r3_2c1_tree", OI09_R3_2C2_MEASURED_TREE)
    record_testsuite_property("oi09_r3_2c1_review_reconstructed_unmeasured_tree", OI09_R3_2C1_PRE_REVIEW_TREE)
    record_testsuite_property("oi09_r3_2c1_reconstructed_measured_r3_2b_tree", OI09_R3_2C1_MEASURED_TREE)
    record_testsuite_property("oi09_r3_2b_reconstructed_measured_r3_2a_tree", OI09_R3_2B_MEASURED_TREE)
    record_testsuite_property("oi09_r3_2a_reconstructed_measured_r3_1_tree", OI09_R3_2A_MEASURED_TREE)
    record_testsuite_property("oi09_r3_1_correction_reconstructed_failed_tree", OI09_R3_1_FAILED_TREE)
    record_testsuite_property("oi09_r3_1_reconstructed_measured_r3_0_tree", OI09_R3_1_MEASURED_TREE)
    record_testsuite_property("oi09_r3_0_reconstructed_measured_r2b3_tree", OI09_R3_0_MEASURED_TREE)
    record_testsuite_property("oi09_r2b3_reconstructed_measured_r2b2_tree", OI09_R2B3_MEASURED_TREE)
    record_testsuite_property("oi09_r2b2_reconstructed_measured_r2b1_tree", OI09_R2B2_MEASURED_TREE)
    record_testsuite_property("oi09_r2b1_correction_reconstructed_failed_tree", git_tree(failed_oi09_r2b1))
    record_testsuite_property("oi09_r2b1_reconstructed_measured_r2a_tree", OI09_R2B1_MEASURED_TREE)
    tested_f2k6b2d2b = f2k6b2d2b_historical_rows(measured_oi09_r2a, record_testsuite_property)
    tested_f2k6b2d2a = restore_rows(tested_f2k6b2d2b, F2K6B2D2B_ORIGINALS, F2K6B2D2B_ADDITIONS)
    assert git_tree(tested_f2k6b2d2a) == F2K6B2D2A_TESTED_TREE
    record_testsuite_property("f2k6b2d2b_reconstructed_f2k6b2d2a_tested_tree", F2K6B2D2A_TESTED_TREE)
    tested_f2k6b2d1 = restore_rows(tested_f2k6b2d2a, F2K6B2D2A_ORIGINALS, F2K6B2D2A_ADDITIONS)
    assert git_tree(tested_f2k6b2d1) == F2K6B2D1_TESTED_TREE
    record_testsuite_property("f2k6b2d2a_reconstructed_f2k6b2d1_tested_tree", F2K6B2D1_TESTED_TREE)
    failed_f2k6b2d1 = restore_rows(tested_f2k6b2d1, F2K6B2D1_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_f2k6b2d1) == F2K6B2D1_FAILED_TREE
    record_testsuite_property("f2k6b2d1_reconstructed_failed_tree", F2K6B2D1_FAILED_TREE)
    tested_f2k6b2abc = restore_rows(failed_f2k6b2d1, F2K6B2D1_ORIGINALS, F2K6B2D1_ADDITIONS)
    assert git_tree(tested_f2k6b2abc) == F2K6B2ABC_TESTED_TREE
    record_testsuite_property("f2k6b2d1_reconstructed_f2k6b2abc_tested_tree", F2K6B2ABC_TESTED_TREE)
    tested_f2k6b1 = restore_rows(tested_f2k6b2abc, F2K6B2_ORIGINALS, F2K6B2_ADDITIONS)
    assert git_tree(tested_f2k6b1) == F2K6B1_TESTED_TREE
    record_testsuite_property("f2k6b2_reconstructed_f2k6b1_tested_tree", F2K6B1_TESTED_TREE)
    tested_f2k6a = restore_rows(tested_f2k6b1, F2K6B_ORIGINALS, F2K6B_ADDITIONS)
    assert git_tree(tested_f2k6a) == F2K6A_TESTED_TREE
    record_testsuite_property("f2k6b_reconstructed_f2k6a_tested_tree", F2K6A_TESTED_TREE)
    tested_f2k5e = restore_rows(tested_f2k6a, F2K6_ORIGINALS, F2K6_ADDITIONS)
    assert git_tree(tested_f2k5e) == F2K5E_TESTED_TREE
    record_testsuite_property("f2k6_reconstructed_f2k5e_tested_tree", F2K5E_TESTED_TREE)
    tested_f2k5d = restore_rows(tested_f2k5e, F2K5E_ORIGINALS, F2K5E_ADDITIONS)
    assert git_tree(tested_f2k5d) == F2K5D_TESTED_TREE
    record_testsuite_property("f2k5e_reconstructed_f2k5d_tested_tree", F2K5D_TESTED_TREE)
    accepted_f2k5c = restore_rows(tested_f2k5d, F2K5D_ORIGINALS, F2K5D_ADDITIONS)
    assert git_tree(accepted_f2k5c) == F2K5C_ACCEPTANCE_TREE
    record_testsuite_property("f2k5d_reconstructed_f2k5c_acceptance_tree", F2K5C_ACCEPTANCE_TREE)
    tested_f2k5c = restore_rows(accepted_f2k5c, F2K5C_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(tested_f2k5c) == F2K5C_TESTED_TREE
    record_testsuite_property("f2k5c_acceptance_reconstructed_tested_tree", F2K5C_TESTED_TREE)
    accepted_f2k5b = restore_rows(tested_f2k5c, F2K5C_ORIGINALS, F2K5C_ADDITIONS)
    assert git_tree(accepted_f2k5b) == F2K5B_ACCEPTANCE_TREE
    record_testsuite_property("f2k5c_reconstructed_f2k5b_acceptance_tree", F2K5B_ACCEPTANCE_TREE)
    tested_f2k5b = restore_rows(accepted_f2k5b, F2K5B_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(tested_f2k5b) == F2K5B_TESTED_TREE
    record_testsuite_property("f2k5b_acceptance_reconstructed_tested_tree", F2K5B_TESTED_TREE)
    accepted_f2k5a = restore_rows(tested_f2k5b, F2K5B_ORIGINALS, F2K5B_ADDITIONS)
    assert git_tree(accepted_f2k5a) == F2K5A_ACCEPTANCE_TREE
    record_testsuite_property("f2k5b_reconstructed_f2k5a_acceptance_tree", F2K5A_ACCEPTANCE_TREE)
    tested_f2k5a = restore_rows(accepted_f2k5a, F2K5A_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(tested_f2k5a) == F2K5A_TESTED_TREE
    record_testsuite_property("f2k5a_acceptance_reconstructed_tested_tree", F2K5A_TESTED_TREE)
    planned_f2k4 = restore_rows(tested_f2k5a, F2K5A_ORIGINALS, F2K5A_ADDITIONS)
    assert git_tree(planned_f2k4) == F2K4_PLAN_TREE
    record_testsuite_property("f2k5a_reconstructed_f2k4_plan_tree", F2K4_PLAN_TREE)
    reviewed_f2k3 = restore_rows(planned_f2k4, F2K4_PLAN_ORIGINALS, set())
    assert git_tree(reviewed_f2k3) == F2K3_REVIEW_TREE
    record_testsuite_property("f2k4_reconstructed_f2k3_review_tree", F2K3_REVIEW_TREE)
    reviewed_f2k2 = restore_rows(reviewed_f2k3, F2K3_REVIEW_ORIGINALS, set())
    assert git_tree(reviewed_f2k2) == F2K2_REVIEW_TREE
    record_testsuite_property("f2k3_reconstructed_f2k2_review_tree", F2K2_REVIEW_TREE)
    tested_f2k1 = restore_rows(reviewed_f2k2, F2K2_REVIEW_ORIGINALS, set())
    assert git_tree(tested_f2k1) == F2K1_TESTED_TREE
    record_testsuite_property("f2k2_reconstructed_f2k1_tested_tree", F2K1_TESTED_TREE)
    pre_f2k1 = restore_rows(tested_f2k1, F2K1_ORIGINALS, F2K1_ADDITIONS)
    assert git_tree(pre_f2k1) == F2K1_BASE_TREE
    record_testsuite_property("f2k1_reconstructed_base_tree", F2K1_BASE_TREE)
    tested_f2j5 = restore_rows(pre_f2k1, F2J5_CLOSURE_ORIGINALS, set())
    assert git_tree(tested_f2j5) == F2J5_TESTED_TREE
    record_testsuite_property("f2j5_reconstructed_tested_tree", F2J5_TESTED_TREE)
    pre_f2j5 = restore_rows(tested_f2j5, F2J5_ADJUDICATION_ORIGINALS, set())
    assert git_tree(pre_f2j5) == F2J5_PRE_ADJUDICATION_TREE
    record_testsuite_property("f2j5_reconstructed_pre_adjudication_tree", F2J5_PRE_ADJUDICATION_TREE)
    pre_specialized_f2j4 = restore_rows(pre_f2j5, F2J4_SPECIALIZED_RECORD_ORIGINALS, set())
    assert git_tree(pre_specialized_f2j4) == F2J4_PRE_SPECIALIZED_RECORD_TREE
    record_testsuite_property("f2j4_reconstructed_pre_specialized_record_tree", F2J4_PRE_SPECIALIZED_RECORD_TREE)
    pre_contract_f2j4 = restore_rows(pre_specialized_f2j4, F2J4_CONTRACT_RECORD_ORIGINALS, set())
    assert git_tree(pre_contract_f2j4) == F2J4_PRE_CONTRACT_RECORD_TREE
    record_testsuite_property("f2j4_reconstructed_pre_contract_record_tree", F2J4_PRE_CONTRACT_RECORD_TREE)
    pre_pinned_f2j4 = restore_rows(pre_contract_f2j4, F2J4_PINNED_RECORD_ORIGINALS, set())
    assert git_tree(pre_pinned_f2j4) == F2J4_PRE_PINNED_RECORD_TREE
    record_testsuite_property("f2j4_reconstructed_pre_pinned_record_tree", F2J4_PRE_PINNED_RECORD_TREE)
    pre_orchestration_f2j4 = restore_rows(pre_pinned_f2j4, F2J4_ORCHESTRATION_DECISION_ORIGINALS, set())
    assert git_tree(pre_orchestration_f2j4) == F2J4_PRE_ORCHESTRATION_DECISION_TREE
    record_testsuite_property("f2j4_reconstructed_pre_orchestration_decision_tree", F2J4_PRE_ORCHESTRATION_DECISION_TREE)
    pre_residual_f2j4 = restore_rows(pre_orchestration_f2j4, F2J4_RESIDUAL_RECORD_ORIGINALS, set())
    assert git_tree(pre_residual_f2j4) == F2J4_PRE_RESIDUAL_RECORD_TREE
    record_testsuite_property("f2j4_reconstructed_pre_residual_record_tree", F2J4_PRE_RESIDUAL_RECORD_TREE)
    pre_paired_f2j4 = restore_rows(pre_residual_f2j4, F2J4_PAIRED_RECORD_ORIGINALS, set())
    assert git_tree(pre_paired_f2j4) == F2J4_PRE_PAIRED_RECORD_TREE
    record_testsuite_property("f2j4_reconstructed_pre_paired_record_tree", F2J4_PRE_PAIRED_RECORD_TREE)
    corrected_f2j4 = restore_rows(pre_paired_f2j4, F2J4_MEASURED_ORIGINALS, set())
    assert git_tree(corrected_f2j4) == F2J4_CORRECTED_TESTED_TREE
    record_testsuite_property("f2j4_reconstructed_corrected_tested_tree", F2J4_CORRECTED_TESTED_TREE)
    failed_f2j4 = restore_rows(corrected_f2j4, F2J4_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_f2j4) == F2J4_FAILED_TREE
    record_testsuite_property("f2j4_reconstructed_failed_tree", F2J4_FAILED_TREE)
    accepted_f2j3 = restore_rows(failed_f2j4, F2J4_ORIGINALS, F2J4_ADDITIONS)
    assert git_tree(accepted_f2j3) == F2J4_BASE_TREE
    record_testsuite_property("f2j4_reconstructed_accepted_f2j3_tree", F2J4_BASE_TREE)
    tested_f2j3 = restore_rows(accepted_f2j3, F2J3_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(tested_f2j3) == F2J3_TESTED_TREE
    record_testsuite_property("f2j3_reconstructed_tested_tree", F2J3_TESTED_TREE)
    extended_f2j2 = restore_rows(tested_f2j3, F2J3_ORIGINALS, F2J3_ADDITIONS)
    assert git_tree(extended_f2j2) == F2J3_BASE_TREE
    record_testsuite_property("f2j3_reconstructed_extended_research_tree", F2J3_BASE_TREE)
    prior_f2j2 = restore_rows(extended_f2j2, F2J2_EXTENDED_RESEARCH_ORIGINALS, set())
    assert git_tree(prior_f2j2) == F2J2_FIRST_RESEARCH_TREE
    record_testsuite_property("f2j2_reconstructed_first_research_tree", F2J2_FIRST_RESEARCH_TREE)
    tested_f2j1 = restore_rows(prior_f2j2, F2J2_RESEARCH_ORIGINALS, set())
    assert git_tree(tested_f2j1) == F2J1_TESTED_TREE
    record_testsuite_property("f2j2_reconstructed_f2j1_tested_tree", F2J1_TESTED_TREE)
    pre_f2j1 = restore_rows(tested_f2j1, F2J1_ORIGINALS, F2J1_ADDITIONS)
    assert git_tree(pre_f2j1) == F2J1_BASE_TREE
    record_testsuite_property("f2j1_reconstructed_base_tree", F2J1_BASE_TREE)
    tested_f2i4 = restore_rows(pre_f2j1, F2I4_CLOSURE_RECORD_ORIGINALS, set())
    assert git_tree(tested_f2i4) == F2I4_TESTED_TREE
    record_testsuite_property("f2i4_reconstructed_tested_tree", F2I4_TESTED_TREE)
    prior_contract = restore_rows(tested_f2i4, F2I4_RECONCILIATION_ORIGINALS, set())
    assert git_tree(prior_contract) == F2I3A_PRIOR_CONTRACT_TREE
    record_testsuite_property("f2i4_reconstructed_prior_contract_tree", F2I3A_PRIOR_CONTRACT_TREE)
    prior_pinned = restore_rows(prior_contract, F2I3A_CONTRACT_RECORD_ORIGINALS, set())
    assert git_tree(prior_pinned) == F2I3A_PRIOR_PINNED_TREE
    record_testsuite_property("f2i3a_reconstructed_prior_pinned_tree", F2I3A_PRIOR_PINNED_TREE)
    prior_residual = restore_rows(prior_pinned, F2I3A_PINNED_RECORD_ORIGINALS, set())
    assert git_tree(prior_residual) == F2I3A_PRIOR_RESIDUAL_TREE
    record_testsuite_property("f2i3a_reconstructed_prior_residual_tree", F2I3A_PRIOR_RESIDUAL_TREE)
    prior_diagnostic = restore_rows(prior_residual, F2I3A_RESIDUAL_RECORD_ORIGINALS, set())
    assert git_tree(prior_diagnostic) == F2I3A_PRIOR_DIAGNOSTIC_TREE
    record_testsuite_property("f2i3a_reconstructed_prior_diagnostic_tree", F2I3A_PRIOR_DIAGNOSTIC_TREE)
    corrected_f2i3a = restore_rows(prior_diagnostic, F2I3A_DIAGNOSTIC_RECORD_ORIGINALS, set())
    assert git_tree(corrected_f2i3a) == F2I3A_CORRECTED_TESTED_TREE
    record_testsuite_property("f2i3a_reconstructed_corrected_tested_tree", F2I3A_CORRECTED_TESTED_TREE)
    failed_f2i3a = restore_rows(corrected_f2i3a, F2I3A_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_f2i3a) == F2I3A_FAILED_TREE
    record_testsuite_property("f2i3a_reconstructed_failed_tree", F2I3A_FAILED_TREE)
    pre_f2i3a = restore_rows(failed_f2i3a, F2I3A_ORIGINALS, F2I3A_ADDITIONS)
    assert git_tree(pre_f2i3a) == F2I3A_BASE_TREE
    record_testsuite_property("f2i3a_reconstructed_parent_tree", F2I3A_BASE_TREE)
    tested_f2i2 = restore_rows(pre_f2i3a, F2I2_TESTED_BACKLOG, set())
    assert git_tree(tested_f2i2) == F2I2_TESTED_TREE
    record_testsuite_property("f2i3a_reconstructed_f2i2_tested_tree", F2I2_TESTED_TREE)
    tested_f2i1 = restore_rows(tested_f2i2, F2I2_ORIGINALS, F2I2_ADDITIONS)
    assert git_tree(tested_f2i1) == F2I1_TESTED_TREE
    record_testsuite_property("f2i2_reconstructed_tested_tree", F2I1_TESTED_TREE)
    failed_f2i1 = restore_rows(tested_f2i1, F2I1_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_f2i1) == F2I1_FAILED_TREE
    record_testsuite_property("f2i1_reconstructed_failed_tree", F2I1_FAILED_TREE)
    closed_f2h5 = restore_rows(failed_f2i1, F2I1_ORIGINALS, F2I1_ADDITIONS)
    assert git_tree(closed_f2h5) == F2H5_CLOSURE_TREE
    record_testsuite_property("f2i1_reconstructed_closure_tree", F2H5_CLOSURE_TREE)
    tested_f2h3 = restore_rows(closed_f2h5, F2H5_CLOSURE_ORIGINALS, set())
    assert git_tree(tested_f2h3) == F2H3_TESTED_TREE
    record_testsuite_property("f2i1_reconstructed_tested_tree", F2H3_TESTED_TREE)
    tested_f2h2 = restore_rows(tested_f2h3, F2H3_ORIGINALS, F2H3_ADDITIONS)
    assert git_tree(tested_f2h2) == F2H2_TESTED_TREE
    record_testsuite_property("f2h3_reconstructed_tested_tree", F2H2_TESTED_TREE)
    tested_f2h1 = restore_rows(tested_f2h2, F2H2_ORIGINALS, F2H2_ADDITIONS)
    assert git_tree(tested_f2h1) == F2H1_TESTED_TREE
    record_testsuite_property("f2h2_reconstructed_tested_tree", F2H1_TESTED_TREE)
    closed_f2g5 = restore_rows(tested_f2h1, F2H1_ORIGINALS, F2H1_ADDITIONS)
    assert git_tree(closed_f2g5) == F2G5_CLOSURE_TREE
    record_testsuite_property("f2h1_reconstructed_closure_tree", F2G5_CLOSURE_TREE)
    tested_f2g4 = restore_rows(closed_f2g5, F2G5_CLOSURE_ORIGINALS, set())
    assert git_tree(tested_f2g4) == F2G4_TESTED_TREE
    record_testsuite_property("f2h1_reconstructed_tested_tree", F2G4_TESTED_TREE)
    tested_f2g3r4 = restore_rows(tested_f2g4, F2G4_ORIGINALS, F2G4_ADDITIONS)
    assert git_tree(tested_f2g3r4) == F2G3R4_TESTED_TREE
    record_testsuite_property("f2g4_reconstructed_tested_tree", F2G3R4_TESTED_TREE)
    tested_f2g3r3 = restore_rows(tested_f2g3r4, F2G3R4_ORIGINALS, F2G3R4_ADDITIONS)
    assert git_tree(tested_f2g3r3) == F2G3R3_TESTED_TREE
    record_testsuite_property("f2g3_r4_reconstructed_tested_tree", F2G3R3_TESTED_TREE)
    failed_f2g3r3 = restore_rows(tested_f2g3r3, F2G3R3_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_f2g3r3) == F2G3R3_FAILED_TREE
    record_testsuite_property("f2g3_r3_reconstructed_failed_tree", F2G3R3_FAILED_TREE)
    tested_f2g3r2 = restore_rows(failed_f2g3r3, F2G3R3_ORIGINALS, F2G3R3_ADDITIONS)
    assert git_tree(tested_f2g3r2) == F2G3R2_TESTED_TREE
    record_testsuite_property("f2g3_r3_reconstructed_tested_tree", F2G3R2_TESTED_TREE)
    tested_f2g3 = restore_rows(tested_f2g3r2, F2G3R2_ORIGINALS, F2G3R2_ADDITIONS)
    assert git_tree(tested_f2g3) == F2G3_TESTED_TREE
    record_testsuite_property("f2g3_r2_reconstructed_tested_tree", F2G3_TESTED_TREE)
    tested_f2g2 = restore_rows(tested_f2g3, F2G3_ORIGINALS, F2G3_ADDITIONS)
    assert git_tree(tested_f2g2) == F2G2_TESTED_TREE
    record_testsuite_property("f2g3_reconstructed_f2g2_tested_tree", F2G2_TESTED_TREE)
    second_failed_f2g2 = restore_rows(tested_f2g2, F2G2_SECOND_CORRECTION_ORIGINALS, set())
    assert git_tree(second_failed_f2g2) == F2G2_SECOND_FAILED_TREE
    record_testsuite_property("f2g2_reconstructed_second_failed_tree", F2G2_SECOND_FAILED_TREE)
    failed_f2g2 = restore_rows(second_failed_f2g2, F2G2_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_f2g2) == F2G2_FAILED_TREE
    record_testsuite_property("f2g2_reconstructed_failed_tree", F2G2_FAILED_TREE)
    tested_f2g1 = restore_rows(failed_f2g2, F2G2_ORIGINALS, F2G2_ADDITIONS)
    assert git_tree(tested_f2g1) == F2G1_TESTED_TREE
    record_testsuite_property("f2g2_reconstructed_f2g1_tested_tree", F2G1_TESTED_TREE)
    tested_f2f4 = restore_rows(tested_f2g1, F2G1_ORIGINALS, F2G1_ADDITIONS)
    assert git_tree(tested_f2f4) == F2F4_TESTED_TREE
    record_testsuite_property("f2g1_reconstructed_f2f4_tested_tree", F2F4_TESTED_TREE)
    tested_f2f3 = restore_rows(tested_f2f4, F2F4_ORIGINALS, F2F4_ADDITIONS)
    assert git_tree(tested_f2f3) == F2F3_TESTED_TREE
    record_testsuite_property("f2f4_reconstructed_f2f3_tested_tree", F2F3_TESTED_TREE)
    accepted_f2f2 = restore_rows(tested_f2f3, F2F3_ORIGINALS, F2F3_ADDITIONS)
    assert git_tree(accepted_f2f2) == F2F2_ACCEPTED_TREE
    record_testsuite_property("f2f3_reconstructed_f2f2_acceptance_tree", F2F2_ACCEPTED_TREE)
    tested_f2f2 = restore_rows(accepted_f2f2, F2F2_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(tested_f2f2) == F2F2_TESTED_TREE
    record_testsuite_property("f2f2_reconstructed_accepted_tested_tree", F2F2_TESTED_TREE)
    accepted_f2f1_record = restore_rows(tested_f2f2, F2F2_ORIGINALS, F2F2_ADDITIONS)
    assert git_tree(accepted_f2f1_record) == F2F1_ACCEPTED_TREE
    record_testsuite_property("f2f2_reconstructed_f2f1_acceptance_tree", F2F1_ACCEPTED_TREE)
    accepted_f2f1 = restore_rows(accepted_f2f1_record, F2F1_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(accepted_f2f1) == F2F1_TESTED_TREE
    record_testsuite_property("f2f1_reconstructed_accepted_tested_tree", F2F1_TESTED_TREE)
    failed_f2f1 = restore_rows(accepted_f2f1, F2F1_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_f2f1) == F2F1_FAILED_TREE
    record_testsuite_property("f2f1_reconstructed_failed_tree", F2F1_FAILED_TREE)
    accepted_f2e5_record = restore_rows(failed_f2f1, F2F1_ORIGINALS, F2F1_ADDITIONS)
    assert git_tree(accepted_f2e5_record) == F2E5_ACCEPTED_TREE
    record_testsuite_property("f2f1_reconstructed_f2e5_acceptance_tree", F2E5_ACCEPTED_TREE)
    accepted_f2e4_record = restore_rows(accepted_f2e5_record, F2E5_ORIGINALS, set())
    assert git_tree(accepted_f2e4_record) == F2E4_ACCEPTED_TREE
    record_testsuite_property("f2e5_reconstructed_f2e4_acceptance_tree", F2E4_ACCEPTED_TREE)
    accepted_f2e4 = restore_rows(accepted_f2e4_record, F2E4_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(accepted_f2e4) == F2E4_TESTED_TREE
    record_testsuite_property("f2e4_reconstructed_accepted_tested_tree", F2E4_TESTED_TREE)
    accepted_f2e3_record = restore_rows(accepted_f2e4, F2E4_ORIGINALS, F2E4_ADDITIONS)
    assert git_tree(accepted_f2e3_record) == F2E3_ACCEPTED_TREE
    record_testsuite_property("f2e4_reconstructed_f2e3_acceptance_tree", F2E3_ACCEPTED_TREE)
    accepted_f2e3 = restore_rows(accepted_f2e3_record, F2E3_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(accepted_f2e3) == F2E3_TESTED_TREE
    record_testsuite_property("f2e3_reconstructed_accepted_tested_tree", F2E3_TESTED_TREE)
    failed_f2e3 = restore_rows(accepted_f2e3, F2E3_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_f2e3) == F2E3_FAILED_TREE
    record_testsuite_property("f2e3_reconstructed_failed_tree", F2E3_FAILED_TREE)
    pre_refinement = restore_rows(failed_f2e3, F2E3_REFINEMENT_ORIGINALS, set())
    assert git_tree(pre_refinement) == F2E3_PRE_REFINEMENT_TREE
    record_testsuite_property("f2e3_reconstructed_pre_refinement_tree", F2E3_PRE_REFINEMENT_TREE)
    accepted_f2e2_record = restore_rows(pre_refinement, F2E3_ORIGINALS, F2E3_ADDITIONS)
    assert git_tree(accepted_f2e2_record) == F2E2_ACCEPTED_TREE
    record_testsuite_property("f2e3_reconstructed_f2e2_acceptance_tree", F2E2_ACCEPTED_TREE)
    accepted_f2e2 = restore_rows(accepted_f2e2_record, F2E2_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(accepted_f2e2) == F2E2_TESTED_TREE
    record_testsuite_property("f2e2_reconstructed_accepted_tested_tree", F2E2_TESTED_TREE)
    accepted_f2e1 = restore_rows(accepted_f2e2, F2E2_ORIGINALS, F2E2_ADDITIONS)
    assert git_tree(accepted_f2e1) == F2E1_TESTED_TREE
    record_testsuite_property("f2e2_reconstructed_f2e1_tested_tree", F2E1_TESTED_TREE)
    accepted_f2d5 = restore_rows(accepted_f2e1, F2E1_ORIGINALS, F2E1_ADDITIONS)
    assert git_tree(accepted_f2d5) == F2D5_ACCEPTED_TREE
    record_testsuite_property("f2e1_reconstructed_accepted_f2d5_tree", F2D5_ACCEPTED_TREE)
    accepted_tested = restore_rows(accepted_f2d5, F2D5_ACCEPTANCE_ORIGINALS, set())
    assert git_tree(accepted_tested) == F2D5_TESTED_TREE
    record_testsuite_property("f2d5_reconstructed_accepted_tested_tree", F2D5_TESTED_TREE)
    failed_candidate = restore_rows(accepted_tested, F2D5_CORRECTION_ORIGINALS, set())
    assert git_tree(failed_candidate) == F2D5_FAILED_TREE
    record_testsuite_property("f2d5_reconstructed_failed_candidate_tree", F2D5_FAILED_TREE)
    f2d4 = restore_rows(failed_candidate, F2D5_ORIGINALS, F2D5_ADDITIONS)
    assert git_tree(f2d4) == F2D4_TREE
    record_testsuite_property("f2d5_reconstructed_f2d4_tree", F2D4_TREE)
    f2d3 = restore_rows(f2d4, F2D4_ORIGINALS, F2D4_ADDITIONS)
    assert git_tree(f2d3) == F2D3_TREE
    record_testsuite_property("f2d4_reconstructed_f2d3_tree", F2D3_TREE)
    f2d2 = restore_rows(f2d3, F2D3_ORIGINALS, F2D3_ADDITIONS)
    assert git_tree(f2d2) == F2D2_TREE
    record_testsuite_property("f2d3_reconstructed_f2d2_tree", F2D2_TREE)
    f2d1 = restore_rows(f2d2, F2D2_ORIGINALS, F2D2_ADDITIONS)
    assert git_tree(f2d1) == F2D1_TESTED_TREE
    record_testsuite_property("f2d2_reconstructed_f2d1_tree", F2D1_TESTED_TREE)
    assert reconstruct(f2d1, F2D_ORIGINALS, F2D_ADDITIONS, F2D_BASE_TREE) == F2D_BASE_TREE
    accepted = restore_rows(f2d1, F2D_ORIGINALS, F2D_ADDITIONS)
    assert reconstruct(accepted, F2C_ACCEPTANCE_ORIGINALS, F2C_ACCEPTANCE_ADDITIONS,
                       F2C_TESTED_TREE) == F2C_TESTED_TREE
    tested = restore_rows(accepted, F2C_ACCEPTANCE_ORIGINALS, F2C_ACCEPTANCE_ADDITIONS)
    assert reconstruct(tested, ORIGINALS, ADDITIONS, BASELINE_TREE) == BASELINE_TREE
    record_testsuite_property("f2d1_protected_delta", json.dumps({
        "baseline": F2D_BASE, "baseline_tree": F2D_BASE_TREE,
        "modified": F2D_ORIGINALS, "added": sorted(F2D_ADDITIONS),
        "reconstructed_f2c_tested_tree": F2C_TESTED_TREE,
        "reconstructed_pre_f2c_tree": BASELINE_TREE,
    }, sort_keys=True))
    actual = git(ROOT, "rev-parse", "HEAD^{tree}").decode().strip()
    assert git_tree(rows) == actual
    assert {r[0] for r in rows if r[0].startswith("graph_engine/queries/")} == {
        NEUTRAL, "graph_engine/queries/__init__.py", "graph_engine/queries/membership.py"}
    record_testsuite_property("f2c_authorized_tree_delta", json.dumps({
        "baseline": BASELINE, "baseline_tree": BASELINE_TREE, "tree": actual,
        "head": git(ROOT, "rev-parse", "HEAD").decode().strip(),
        "f2c_tested_tree": F2C_TESTED_TREE,
        "historical_f2c_modified": ORIGINALS, "historical_f2c_added": sorted(ADDITIONS),
        "f2d1_current_entry_count": len(f2d1),
        "historical_f2c_entry_count": len(tested),
        "reconstructed_baseline_tree": BASELINE_TREE,
    }, sort_keys=True))
    index_bytes=(ROOT/"docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.36-Consolidated-Closure-51075962604.json").read_bytes()
    assert hashlib.sha256(index_bytes).hexdigest()=="613c4706b4f9d868f4f737c241d3343e2f5931bb66206c3901bc09836109f420"
    assert reverse_receipts==json.loads(index_bytes)["reverse"] and len(reverse_receipts)==38



@pytest.mark.parametrize("change", ["blob", "mode", "path", "extra", "removed"])
def test_protected_manifest_negative_controls(change):
    original = [["runtime/a.py", "100644", "a" * 40], ["runtime/b.py", "100644", "b" * 40],
                ["allowed.py", "100644", "c" * 40]]
    tree = git_tree(original)
    modifications = {"allowed.py": "c" * 40}
    additions = {"new.py"}
    current = [r[:] for r in original]
    current[2][2] = "d" * 40
    current.append(["new.py", "100644", "e" * 40])
    assert reconstruct(current, modifications, additions, tree) == tree
    changed = [r[:] for r in current]
    if change == "blob":
        changed[0][2] = "d" * 40
    elif change == "mode":
        changed[0][1] = "100755"
    elif change == "path":
        changed[0][0] = "runtime/c.py"
    elif change == "extra":
        changed.append(["docs/unreviewed.md", "100644", "e" * 40])
    else:
        changed.pop(0)
    with pytest.raises(AssertionError):
        reconstruct(changed, modifications, additions, tree)


def test_cumulative_profile_is_exact_ordered_superset():
    def profile(name):
        return yaml.safe_load(git(ROOT, "show", "HEAD:validation/profiles/" + name + ".yaml"))
    previous = profile("G3.0.12")
    current = profile("G3.0.13")
    assert previous["id"] == "G3.0.12" and current["id"] == "G3.0.13"
    assert len(previous["target_tests"]) == 50
    assert current["target_tests"] == previous["target_tests"]
    assert len(current["target_tests"]) == len(set(current["target_tests"])) == 50
    assert set(current["target_tests"]) <= {row[0] for row in tree_rows()}
    assert current["regression"] == previous["regression"] == {"enabled": False, "path": "tests/"}
    next_profile = profile("G3.0.14")
    assert next_profile["id"] == "G3.0.14"
    assert next_profile["target_tests"] == current["target_tests"] + ["tests/structural_organization/test_f2d1_query_boundary.py"]
    assert len(set(next_profile["target_tests"])) == len(next_profile["target_tests"]) == 51
    assert next_profile["regression"] == current["regression"]
    campaign = profile("G3.0.15")
    assert campaign["id"] == "G3.0.15" and campaign["regression"] == current["regression"]
    assert campaign["target_tests"] == next_profile["target_tests"] + [
        "tests/structural_organization/test_f2d4_qualification.py"
    ]
    extraction = profile("G3.0.16")
    assert extraction["id"] == "G3.0.16" and extraction["regression"] == campaign["regression"]
    assert extraction["target_tests"] == campaign["target_tests"] + [
        "tests/structural_organization/test_f2d5_membership.py"
    ]
    assert len(set(extraction["target_tests"])) == 53
    identity = profile("G3.0.17")
    assert identity["id"] == "G3.0.17" and identity["regression"] == extraction["regression"]
    assert identity["target_tests"] == extraction["target_tests"] + ["tests/structural_organization/test_f2e1_identity_boundary.py"]
    assert len(set(identity["target_tests"])) == 54
    contracts = profile("G3.0.18")
    assert contracts["id"] == "G3.0.18" and contracts["regression"] == identity["regression"]
    assert contracts["target_tests"] == identity["target_tests"] + ["tests/structural_organization/test_f2e2_identity_contract.py"]
    assert len(set(contracts["target_tests"])) == 55
    experimental = profile("G3.0.19")
    assert experimental["id"] == "G3.0.19" and experimental["regression"] == contracts["regression"]
    assert experimental["target_tests"] == contracts["target_tests"] + ["tests/structural_organization/test_f2e3_identity_qualification.py"]
    assert len(set(experimental["target_tests"])) == 56
    projection = profile("G3.0.20")
    assert projection["id"] == "G3.0.20" and projection["regression"] == experimental["regression"]
    assert projection["target_tests"] == experimental["target_tests"] + ["tests/structural_organization/test_f2e4_edge_projection.py"]
    assert len(set(projection["target_tests"])) == 57
    witness = profile("G3.0.21")
    assert witness["id"] == "G3.0.21" and witness["regression"] == projection["regression"]
    assert witness["target_tests"] == projection["target_tests"] + ["tests/structural_organization/test_f2f1_witness_boundary.py"]
    assert len(set(witness["target_tests"])) == 58
    contract = profile("G3.0.22")
    assert contract["id"] == "G3.0.22" and contract["regression"] == witness["regression"]
    assert contract["target_tests"] == witness["target_tests"] + ["tests/structural_organization/test_f2f2_witness_contract.py"]
    assert len(set(contract["target_tests"])) == 59
    witness_experiment = profile("G3.0.23")
    assert witness_experiment["id"] == "G3.0.23" and witness_experiment["regression"] == contract["regression"]
    assert witness_experiment["target_tests"] == contract["target_tests"] + ["tests/structural_organization/test_f2f3_witness_qualification.py"]
    assert len(set(witness_experiment["target_tests"])) == 60
    adjudication = profile("G3.0.24")
    assert adjudication["id"] == "G3.0.24" and adjudication["regression"] == witness_experiment["regression"]
    assert adjudication["target_tests"] == witness_experiment["target_tests"] + ["tests/structural_organization/test_f2f4_extraction_boundary.py"]
    assert len(set(adjudication["target_tests"])) == 61
    binding = profile("G3.0.25")
    assert binding["id"] == "G3.0.25" and binding["regression"] == adjudication["regression"]
    assert binding["target_tests"] == adjudication["target_tests"] + ["tests/structural_organization/test_f2g1_analyzer_binding.py"]
    assert len(set(binding["target_tests"])) == 62
    binding_contract = profile("G3.0.26")
    assert binding_contract["id"] == "G3.0.26" and binding_contract["regression"] == binding["regression"]
    assert binding_contract["target_tests"] == binding["target_tests"] + ["tests/structural_organization/test_f2g2_binding_contract.py"]
    assert len(set(binding_contract["target_tests"])) == 63
    detached_binding = profile("G3.0.27")
    assert detached_binding["id"] == "G3.0.27" and detached_binding["regression"] == binding_contract["regression"]
    assert detached_binding["target_tests"] == binding_contract["target_tests"] + ["tests/structural_organization/test_f2g3_detached_binding.py"]
    assert len(set(detached_binding["target_tests"])) == 64
    review_binding = profile("G3.0.28")
    assert review_binding["id"] == "G3.0.28" and review_binding["regression"] == detached_binding["regression"]
    assert review_binding["target_tests"] == detached_binding["target_tests"] + ["tests/structural_organization/test_f2g3_r2_verification_boundary.py"]
    assert len(set(review_binding["target_tests"])) == 65
    evidence_binding = profile("G3.0.29")
    assert evidence_binding["id"] == "G3.0.29" and evidence_binding["regression"] == review_binding["regression"]
    assert evidence_binding["target_tests"] == review_binding["target_tests"] + ["tests/structural_organization/test_f2g3_r3_evidence_bundle.py"]
    assert len(set(evidence_binding["target_tests"])) == 66
    independent_binding = profile("G3.0.30")
    assert independent_binding["id"] == "G3.0.30" and independent_binding["regression"] == evidence_binding["regression"]
    assert independent_binding["target_tests"] == evidence_binding["target_tests"] + ["tests/structural_organization/test_f2g3_r4_independent_qualification.py"]
    assert len(set(independent_binding["target_tests"])) == 67
    adjudication = profile("G3.0.31")
    assert adjudication["id"] == "G3.0.31" and adjudication["regression"] == independent_binding["regression"]
    assert adjudication["target_tests"] == independent_binding["target_tests"] + ["tests/structural_organization/test_f2g4_integration_boundary.py"]
    assert len(set(adjudication["target_tests"])) == 68
    public_boundary = profile("G3.0.32")
    assert public_boundary["id"] == "G3.0.32" and public_boundary["regression"] == adjudication["regression"]
    assert public_boundary["target_tests"] == adjudication["target_tests"] + ["tests/structural_organization/test_f2h1_public_operation_boundary.py"]
    assert len(set(public_boundary["target_tests"])) == 69
    operation_contract = profile("G3.0.33")
    assert operation_contract["id"] == "G3.0.33" and operation_contract["regression"] == public_boundary["regression"]
    assert operation_contract["target_tests"] == public_boundary["target_tests"] + ["tests/structural_organization/test_f2h2_operation_contract.py"]
    assert len(set(operation_contract["target_tests"])) == 70
    bridge = profile("G3.0.34")
    assert bridge["id"] == "G3.0.34" and bridge["regression"] == operation_contract["regression"]
    assert bridge["target_tests"] == operation_contract["target_tests"] + ["tests/structural_organization/test_f2h3_operation_bridge.py"]
    assert len(set(bridge["target_tests"])) == 71
    admission = profile("G3.0.35")
    assert admission["id"] == "G3.0.35" and admission["regression"] == bridge["regression"]
    assert admission["target_tests"] == bridge["target_tests"] + ["tests/structural_organization/test_f2i1_shared_walk_admission.py"]
    assert len(set(admission["target_tests"])) == 72
    selector_preparation = profile("G3.0.36")
    assert selector_preparation["id"] == "G3.0.36" and selector_preparation["regression"] == admission["regression"]
    assert selector_preparation["target_tests"] == admission["target_tests"] + ["tests/structural_organization/test_f2i2_selector_preparation_contract.py"]
    assert len(set(selector_preparation["target_tests"])) == 73
    extraction_selector = profile("G3.0.37")
    assert extraction_selector["id"] == "G3.0.37"
    assert extraction_selector["target_tests"] == selector_preparation["target_tests"] + ["tests/structural_organization/test_f2i3a_selector_extraction.py"]
    assert len(set(extraction_selector["target_tests"])) == 74
    assert extraction_selector["regression"] == {"enabled": True, "path": "tests/"}
    characterization = profile("G3.0.38")
    qualification = profile("G3.0.39")
    scc_cut = profile("G3.0.40")
    assert characterization["target_tests"] == extraction_selector["target_tests"] + ["tests/structural_organization/test_f2j1_scc_boundary.py"]
    assert qualification["target_tests"] == characterization["target_tests"] + ["tests/structural_organization/test_f2j3_scc_qualification.py"]
    assert scc_cut["target_tests"] == qualification["target_tests"] + ["tests/structural_organization/test_f2j4_scc_extraction.py"]
    assert len(set(scc_cut["target_tests"])) == 77
    assert characterization["regression"] == qualification["regression"] == {"enabled": False, "path": "tests/"}
    assert scc_cut["regression"] == {"enabled": True, "path": "tests/"}
    traversal_characterization = profile("G3.0.41")
    assert traversal_characterization["id"] == "G3.0.41"
    assert traversal_characterization["target_tests"] == scc_cut["target_tests"] + ["tests/structural_organization/test_f2k1_traversal_boundary.py"]
    assert len(set(traversal_characterization["target_tests"])) == 78
    assert traversal_characterization["regression"] == {"enabled": False, "path": "tests/"}
    traversal_qualification = profile("G3.0.42")
    assert traversal_qualification["id"] == "G3.0.42"
    assert traversal_qualification["target_tests"] == traversal_characterization["target_tests"] + ["tests/structural_organization/test_f2k5a_reference_qualification.py"]
    assert len(set(traversal_qualification["target_tests"])) == 79
    assert traversal_qualification["regression"] == traversal_characterization["regression"]
    occurrence_qualification = profile("G3.0.43")
    assert occurrence_qualification["id"] == "G3.0.43"
    assert occurrence_qualification["target_tests"] == traversal_qualification["target_tests"] + ["tests/structural_organization/test_f2k5b_occurrence_observation.py"]
    assert len(set(occurrence_qualification["target_tests"])) == 80
    assert occurrence_qualification["regression"] == traversal_qualification["regression"]
    mutation_qualification = profile("G3.0.44")
    assert mutation_qualification["id"] == "G3.0.44"
    assert mutation_qualification["target_tests"] == occurrence_qualification["target_tests"] + ["tests/structural_organization/test_f2k5c_mutation_and_exclusion.py"]
    assert len(set(mutation_qualification["target_tests"])) == 81
    assert mutation_qualification["regression"] == occurrence_qualification["regression"]
    feasibility_qualification = profile("G3.0.45")
    assert feasibility_qualification["id"] == "G3.0.45"
    assert feasibility_qualification["target_tests"] == mutation_qualification["target_tests"] + ["tests/structural_organization/test_f2k5d_comparative_feasibility.py"]
    assert len(set(feasibility_qualification["target_tests"])) == 82
    assert feasibility_qualification["regression"] == mutation_qualification["regression"]
    finite_qualification = profile("G3.0.46")
    assert finite_qualification["id"] == "G3.0.46"
    assert finite_qualification["target_tests"] == feasibility_qualification["target_tests"] + ["tests/structural_organization/test_f2k5e_finite_candidate_qualification.py"]
    assert len(set(finite_qualification["target_tests"])) == 83
    assert finite_qualification["regression"] == feasibility_qualification["regression"]
    # A production cut changes the pinned source premises of some earlier tests.
    # Preserve the measured historical profile; explicitly account for the
    # scoped production profile and hold the remaining structural migration.
    production = profile("G3.0.47")
    assert production["id"] == "G3.0.47"
    retained_structural = {"tests/structural_organization/test_f1_packaging_baseline.py", "tests/structural_organization/test_f2b3_packaging_integrity.py", "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py", "tests/structural_organization/test_f2j1_scc_boundary.py", "tests/structural_organization/test_f2j3_scc_qualification.py", "tests/structural_organization/test_f2j4_scc_extraction.py"}
    retained = [p for p in finite_qualification["target_tests"]
                if not p.startswith("tests/structural_organization/") or p in retained_structural]
    assert len(retained) == 49
    assert production["target_tests"] == retained + ["tests/structural_organization/test_f2k6_production_traversal.py"]
    assert len(set(production["target_tests"])) == 50
    assert len(set(finite_qualification["target_tests"]) - set(retained)) == 34
    assert production["regression"] == finite_qualification["regression"]
    occurrence_compatibility = profile("G3.0.48")
    assert occurrence_compatibility["id"] == "G3.0.48"
    assert occurrence_compatibility["target_tests"] == production["target_tests"] + ["tests/structural_organization/test_f2k6b_occurrence_compatibility.py"]
    assert len(set(occurrence_compatibility["target_tests"])) == 51
    assert occurrence_compatibility["regression"] == production["regression"]
    corrections = profile("G3.0.49")
    assert corrections["id"] == "G3.0.49"
    assert corrections["target_tests"] == occurrence_compatibility["target_tests"] + ["tests/structural_organization/test_f2k6b2_correction_candidates.py"]
    assert len(set(corrections["target_tests"])) == 52
    assert corrections["regression"] == occurrence_compatibility["regression"]
    p_finite = profile("G3.0.50")
    assert p_finite["id"] == "G3.0.50"
    assert p_finite["target_tests"] == corrections["target_tests"] + ["tests/structural_organization/test_f2k6b2d_p_finite_qualification.py"]
    assert len(set(p_finite["target_tests"])) == 53
    assert p_finite["regression"] == corrections["regression"]
    unified = profile("G3.0.51")
    assert unified["id"] == "G3.0.51"
    assert unified["target_tests"] == p_finite["target_tests"] + ["tests/structural_organization/test_f2k6b2d2a_unified_producer.py"]
    assert len(set(unified["target_tests"])) == 54
    assert unified["regression"] == p_finite["regression"]
    binding = profile("G3.0.52")
    assert binding["id"] == "G3.0.52"
    assert binding["target_tests"] == unified["target_tests"] + ["tests/structural_organization/test_f2k6b2d2b_effective_binding.py"]
    assert len(set(binding["target_tests"])) == 55
    assert binding["regression"] == unified["regression"]
    materialized = profile("G3.0.53")
    assert materialized["id"] == "G3.0.53"
    assert materialized["target_tests"] == binding["target_tests"] + ["tests/structural_organization/test_f2k6b2d2c_materialized_candidate.py"]
    assert len(set(materialized["target_tests"])) == 56
    assert materialized["regression"] == binding["regression"]
    operational = profile("G3.0.54")
    assert operational["id"] == "G3.0.54"
    assert operational["target_tests"] == materialized["target_tests"] + ["tests/structural_organization/test_f2k6b2d2d_operational_qualification.py"]
    assert len(set(operational["target_tests"])) == 57
    assert operational["regression"] == materialized["regression"]
    cut = profile("G3.0.55")
    assert cut["id"] == "G3.0.55"
    assert cut["target_tests"] == operational["target_tests"][:49] + ["tests/structural_organization/test_f2k6b2e_production_u.py"]
    assert operational["target_tests"][49:] == ["tests/structural_organization/test_f2k6_production_traversal.py","tests/structural_organization/test_f2k6b_occurrence_compatibility.py","tests/structural_organization/test_f2k6b2_correction_candidates.py","tests/structural_organization/test_f2k6b2d_p_finite_qualification.py","tests/structural_organization/test_f2k6b2d2a_unified_producer.py","tests/structural_organization/test_f2k6b2d2b_effective_binding.py","tests/structural_organization/test_f2k6b2d2c_materialized_candidate.py","tests/structural_organization/test_f2k6b2d2d_operational_qualification.py"]
    assert len(set(cut["target_tests"])) == 50
    assert cut["regression"] == operational["regression"]
    conformance = profile("G3.0.56")
    assert conformance["id"] == "G3.0.56"
    assert conformance["target_tests"] == cut["target_tests"] + ["tests/structural_organization/test_f2b1_specification_conformance.py","tests/structural_organization/test_f2a_query_contract_census.py","tests/structural_organization/test_f2b4_query_characterization.py","tests/structural_organization/test_f2b5_computational_characterization.py","tests/structural_organization/test_f2d4_qualification.py","tests/structural_organization/test_f2d5_membership.py","tests/structural_organization/test_f2e3_identity_qualification.py","tests/structural_organization/test_f2k6c1_current_conformance.py"]
    assert len(set(conformance["target_tests"])) == 58
    assert conformance["regression"] == cut["regression"]
    mutation_conformance = profile("G3.0.57")
    assert mutation_conformance["id"] == "G3.0.57"
    assert mutation_conformance["target_tests"] == conformance["target_tests"] + ["tests/structural_organization/test_f2e4_edge_projection.py","tests/structural_organization/test_f2f3_witness_qualification.py","tests/structural_organization/test_f2f4_extraction_boundary.py","tests/structural_organization/test_f2g1_analyzer_binding.py","tests/structural_organization/test_f2g3_detached_binding.py","tests/structural_organization/test_f2g3_r2_verification_boundary.py","tests/structural_organization/test_f2g3_r3_evidence_bundle.py","tests/structural_organization/test_f2g3_r4_independent_qualification.py","tests/structural_organization/test_f2g4_integration_boundary.py","tests/structural_organization/test_f2h1_public_operation_boundary.py","tests/structural_organization/test_f2h2_operation_contract.py","tests/structural_organization/test_f2h3_operation_bridge.py","tests/structural_organization/test_f2k6c2_mutation_conformance.py"]
    assert len(set(mutation_conformance["target_tests"])) == 71
    assert mutation_conformance["regression"] == conformance["regression"]
    consumer_conformance = profile("G3.0.58")
    assert consumer_conformance["id"] == "G3.0.58"
    assert consumer_conformance["target_tests"] == mutation_conformance["target_tests"] + ["tests/structural_organization/test_f2i2_selector_preparation_contract.py","tests/structural_organization/test_f2k6c3_consumer_conformance.py"]
    assert len(set(consumer_conformance["target_tests"])) == 73
    assert consumer_conformance["regression"] == mutation_conformance["regression"]
    final_conformance = profile("G3.0.59")
    assert final_conformance["id"] == "G3.0.59"
    assert final_conformance["target_tests"] == consumer_conformance["target_tests"] + ["tests/structural_organization/test_f2k6c4_historical_disposition.py"]
    assert len(set(final_conformance["target_tests"])) == 74
    assert final_conformance["regression"] == consumer_conformance["regression"]
    intent_experiment = profile("G3.0.60")
    assert intent_experiment["id"] == "G3.0.60"
    assert intent_experiment["target_tests"] == final_conformance["target_tests"] + ["tests/structural_organization/test_oi09_r2a_intent_roundtrip.py"]
    assert len(set(intent_experiment["target_tests"])) == 75
    assert intent_experiment["regression"] == final_conformance["regression"]
    legacy_binding = profile("G3.0.61")
    assert legacy_binding["id"] == "G3.0.61"
    assert legacy_binding["target_tests"] == intent_experiment["target_tests"] + ["tests/structural_organization/test_oi09_r2b1_legacy_binding.py"]
    assert len(set(legacy_binding["target_tests"])) == 76
    assert legacy_binding["regression"] == intent_experiment["regression"]
    executor_boundary = profile("G3.0.62")
    assert executor_boundary["id"] == "G3.0.62"
    assert executor_boundary["target_tests"] == legacy_binding["target_tests"] + ["tests/structural_organization/test_oi09_r2b2_executor_boundary.py"]
    assert len(set(executor_boundary["target_tests"])) == 77
    assert executor_boundary["regression"] == legacy_binding["regression"]
    production_capture = profile("G3.0.63")
    assert production_capture["id"] == "G3.0.63"
    assert production_capture["target_tests"] == executor_boundary["target_tests"] + ["tests/structural_organization/test_oi09_r3_1_intent_capture.py"]
    assert len(set(production_capture["target_tests"])) == 78
    assert production_capture["regression"] == executor_boundary["regression"]
    capture_replay = profile("G3.0.64")
    assert capture_replay["id"] == "G3.0.64"
    assert capture_replay["target_tests"] == production_capture["target_tests"] + ["tests/structural_organization/test_oi09_r3_2a_capture_replay.py"]
    assert len(set(capture_replay["target_tests"])) == 79
    assert capture_replay["regression"] == production_capture["regression"]
    legacy_recovery = profile("G3.0.65")
    assert legacy_recovery["id"] == "G3.0.65"
    assert legacy_recovery["target_tests"] == capture_replay["target_tests"] + ["tests/structural_organization/test_oi09_r3_2b_legacy_recovery.py"]
    assert len(set(legacy_recovery["target_tests"])) == 80
    assert legacy_recovery["regression"] == capture_replay["regression"]
    intent_executor = profile("G3.0.66")
    assert intent_executor["id"] == "G3.0.66"
    assert intent_executor["target_tests"] == legacy_recovery["target_tests"] + ["tests/structural_organization/test_oi09_r3_2c1_executor_integration.py"]
    assert len(set(intent_executor["target_tests"])) == 81
    assert intent_executor["regression"] == legacy_recovery["regression"]
    execution_archive = profile("G3.0.67")
    assert execution_archive["id"] == "G3.0.67"
    assert execution_archive["target_tests"] == intent_executor["target_tests"] + ["tests/structural_organization/test_oi09_r3_2c2_execution_archive.py"]
    assert len(set(execution_archive["target_tests"])) == 82
    assert execution_archive["regression"] == intent_executor["regression"]
    activation_gate = profile("G3.0.68")
    assert activation_gate["id"] == "G3.0.68"
    assert activation_gate["target_tests"] == execution_archive["target_tests"] + ["tests/structural_organization/test_oi09_r3_3_activation_gate.py"]
    assert len(set(activation_gate["target_tests"])) == 83
    assert activation_gate["regression"] == execution_archive["regression"]
    installed_campaign = profile("G3.0.69")
    assert installed_campaign["id"] == "G3.0.69"
    assert installed_campaign["target_tests"] == activation_gate["target_tests"] + ["tests/structural_organization/test_oi09_r4_1_campaign_contract.py"]
    assert len(set(installed_campaign["target_tests"])) == 84
    assert installed_campaign["regression"] == activation_gate["regression"]
    lifecycle = profile("G3.0.70")
    assert lifecycle["id"] == "G3.0.70"
    assert lifecycle["target_tests"] == installed_campaign["target_tests"] + ["tests/structural_organization/test_oi09_r4_2a_lifecycle.py"]
    assert len(set(lifecycle["target_tests"])) == 85
    assert lifecycle["regression"] == installed_campaign["regression"]
    native_capture = profile("G3.0.71")
    assert native_capture["id"] == "G3.0.71"
    assert native_capture["target_tests"] == lifecycle["target_tests"] + ["tests/structural_organization/test_oi09_r4_2b_native_capture.py"]
    assert len(set(native_capture["target_tests"])) == 86
    assert native_capture["regression"] == lifecycle["regression"]
    recomputation = profile("G3.0.72")
    assert recomputation["id"] == "G3.0.72"
    assert recomputation["target_tests"] == native_capture["target_tests"] + ["tests/structural_organization/test_oi09_r4_3a_full_recomputation.py"]
    assert len(set(recomputation["target_tests"])) == 87
    assert recomputation["regression"] == native_capture["regression"]
    expanded_regression = profile("G3.0.73")
    assert expanded_regression["id"] == "G3.0.73"
    assert expanded_regression["target_tests"][:87] == recomputation["target_tests"]
    assert expanded_regression["target_tests"][87:] == ["tests/semantic_audit_orchestration/test_adaptive_contracts_boundaries.py","tests/semantic_audit_orchestration/test_adaptive_replanning.py","tests/semantic_audit_orchestration/test_adaptive_session.py","tests/semantic_audit_orchestration/test_execution.py","tests/semantic_audit_orchestration/test_models_profiles.py","tests/semantic_audit_orchestration/test_planner.py","tests/semantic_audit_orchestration/test_registry_boundaries.py","tests/semantic_audit_orchestration/test_serialization_contracts.py","tests/semantic_domain_verification/test_candidate_promotion.py","tests/semantic_domain_verification/test_domain_rule_loader.py","tests/semantic_domain_verification/test_g311_architecture_boundaries.py","tests/semantic_verification/test_architecture_boundaries.py","tests/semantic_verification/test_candidate_knowledge.py","tests/semantic_verification/test_contract_verifier.py","tests/semantic_verification/test_corroboration_verifier.py","tests/semantic_verification/test_findings.py","tests/semantic_verification/test_obligations.py","tests/semantic_verification/test_rules.py","tests/semantic_verification/test_serialization_contracts.py","tests/semantic_verification/test_verification_service_receipts.py","tests/structural_organization/test_oi09_r4_3b_regression_scope.py"]
    assert len(set(expanded_regression["target_tests"])) == 108
    assert expanded_regression["regression"] == recomputation["regression"]
    frontier = profile("G3.0.74")
    assert frontier["id"] == "G3.0.74"
    assert frontier["target_tests"] == expanded_regression["target_tests"] + ["tests/structural_organization/test_oi10_r1_path_frontier_characterization.py"]
    assert len(set(frontier["target_tests"])) == 109
    assert frontier["regression"] == expanded_regression["regression"]
    conservative = profile("G3.0.75")
    assert conservative["id"] == "G3.0.75"
    assert conservative["target_tests"] == frontier["target_tests"] + ["tests/structural_organization/test_oi10_r2_conservative_path.py"]
    assert len(set(conservative["target_tests"])) == 110
    assert conservative["regression"] == frontier["regression"]
    certificate = profile("G3.0.76")
    assert certificate["id"] == "G3.0.76"
    assert certificate["target_tests"] == conservative["target_tests"] + ["tests/structural_organization/test_oi10_r3a_frontier_certificate.py"]
    assert len(set(certificate["target_tests"])) == 111
    assert certificate["regression"] == conservative["regression"]
    transition = profile("G3.0.77")
    assert transition["id"] == "G3.0.77"
    assert transition["target_tests"] == certificate["target_tests"] + ["tests/structural_organization/test_oi10_r3b_frontier_transition.py"]
    assert len(set(transition["target_tests"])) == 112
    assert transition["regression"] == certificate["regression"]
    order = profile("G3.0.78")
    assert order["id"] == "G3.0.78"
    assert order["target_tests"] == transition["target_tests"] + ["tests/structural_organization/test_oi10_r3c1_identity_order.py"]
    assert len(set(order["target_tests"])) == 113
    assert order["regression"] == transition["regression"]
    contract = profile("G3.0.79")
    assert contract["id"] == "G3.0.79"
    assert contract["target_tests"] == order["target_tests"] + ["tests/structural_organization/test_oi10_r3c2_identity_contract.py"]
    assert len(set(contract["target_tests"])) == 114
    assert contract["regression"] == order["regression"]
    decision = profile("G3.0.80")
    assert decision["id"] == "G3.0.80"
    assert decision["target_tests"] == contract["target_tests"] + ["tests/structural_organization/test_oi10_r3c3_remediation_decision.py"]
    assert len(set(decision["target_tests"])) == 115
    assert decision["regression"] == contract["regression"]
    ordered = profile("G3.0.81")
    assert ordered["id"] == "G3.0.81"
    assert ordered["target_tests"] == decision["target_tests"] + ["tests/structural_organization/test_oi10_r3c4a_ordered_capture.py"]
    assert len(set(ordered["target_tests"])) == 116
    assert ordered["regression"] == decision["regression"]
    correction = profile("G3.0.82")
    assert correction["id"] == "G3.0.82"
    assert correction["target_tests"] == ordered["target_tests"]
    assert correction["regression"] == ordered["regression"]
    canonical = profile("G3.0.83")
    assert canonical["id"] == "G3.0.83"
    assert canonical["target_tests"] == correction["target_tests"] + ["tests/structural_organization/test_oi10_r3c4b_canonical_capture.py"]
    assert len(set(canonical["target_tests"])) == 117
    assert canonical["regression"] == correction["regression"]
    qualification = profile("G3.0.84")
    assert qualification["id"] == "G3.0.84"
    assert qualification["target_tests"] == canonical["target_tests"] + ["tests/structural_organization/test_oi10_r3c5_system_qualification.py"]
    assert len(set(qualification["target_tests"])) == 118
    assert qualification["regression"] == canonical["regression"]
    catalog = profile("G3.0.85")
    assert catalog["id"] == "G3.0.85"
    assert catalog["target_tests"] == qualification["target_tests"] + ["tests/structural_organization/test_oi10_r3d1_envelope_catalog.py"]
    assert len(set(catalog["target_tests"])) == 119
    assert catalog["regression"] == qualification["regression"]
    replay = profile("G3.0.86")
    assert replay["id"] == "G3.0.86"
    assert replay["target_tests"] == catalog["target_tests"] + ["tests/structural_organization/test_oi10_r3d2_envelope_replay.py"]
    assert len(set(replay["target_tests"])) == 120
    assert replay["regression"] == catalog["regression"]
    archive = profile("G3.0.87")
    assert archive["id"] == "G3.0.87"
    assert archive["target_tests"] == replay["target_tests"] + ["tests/structural_organization/test_oi10_r3d3_envelope_archive.py"]
    assert len(set(archive["target_tests"])) == 121
    assert archive["regression"] == replay["regression"]
    planning = profile("G3.0.88")
    assert planning["id"] == "G3.0.88"
    assert planning["target_tests"] == archive["target_tests"] + ["tests/structural_organization/test_oi10_r3d4_envelope_planning.py"]
    assert len(set(planning["target_tests"])) == 122
    assert planning["regression"] == archive["regression"]
    integration = profile("G3.0.89")
    assert integration["id"] == "G3.0.89"
    assert integration["target_tests"] == planning["target_tests"] + ["tests/structural_organization/test_oi10_r3d5_integration_qualification.py"]
    assert len(set(integration["target_tests"])) == 123
    assert integration["regression"] == planning["regression"]
    consumer = profile("G3.0.90")
    assert consumer["id"] == "G3.0.90"
    assert consumer["target_tests"] == integration["target_tests"] + ["tests/structural_organization/test_oi10_r3e1_consumer_boundary.py"]
    assert len(set(consumer["target_tests"])) == 124
    assert consumer["regression"] == integration["regression"]
    admission = profile("G3.0.91")
    assert admission["id"] == "G3.0.91"
    assert admission["target_tests"] == consumer["target_tests"] + ["tests/structural_organization/test_oi10_r3e2_envelope_admission.py"]
    assert len(set(admission["target_tests"])) == 125
    assert admission["regression"] == consumer["regression"]
    preparation = profile("G3.0.92")
    assert preparation["id"] == "G3.0.92"
    assert preparation["target_tests"] == admission["target_tests"] + ["tests/structural_organization/test_oi10_r3e3_envelope_preparation.py"]
    assert len(set(preparation["target_tests"])) == 126
    assert preparation["regression"] == admission["regression"]
    lifecycle = profile("G3.0.93")
    assert lifecycle["id"] == "G3.0.93"
    assert lifecycle["target_tests"] == preparation["target_tests"] + ["tests/structural_organization/test_oi10_r3e4_envelope_lifecycle.py"]
    assert len(set(lifecycle["target_tests"])) == 127
    assert lifecycle["regression"] == preparation["regression"]
    detached_lifecycle = profile("G3.0.94")
    assert detached_lifecycle["id"] == "G3.0.94"
    assert detached_lifecycle["target_tests"] == lifecycle["target_tests"] + ["tests/structural_organization/test_oi10_r3e5_installed_lifecycle.py"]
    assert len(set(detached_lifecycle["target_tests"])) == 128
    assert detached_lifecycle["regression"] == lifecycle["regression"]
    route = profile("G3.0.95")
    assert route["id"] == "G3.0.95"
    assert route["target_tests"] == detached_lifecycle["target_tests"] + ["tests/structural_organization/test_oi10_r4b_envelope_route_assessment.py"]
    assert len(set(route["target_tests"])) == 129
    assert route["regression"] == detached_lifecycle["regression"]
    model = profile("G3.0.96")
    assert model["id"] == "G3.0.96"
    assert model["target_tests"] == route["target_tests"] + ["tests/structural_organization/test_oi10_r4c1_approval_reservation_model.py"]
    assert len(set(model["target_tests"])) == 130
    assert model["regression"] == route["regression"]
    journal = profile("G3.0.97")
    assert journal["id"] == "G3.0.97"
    assert journal["target_tests"] == model["target_tests"] + ["tests/structural_organization/test_oi10_r4c2a_sqlite_journal.py"]
    assert len(set(journal["target_tests"])) == 131
    assert journal["regression"] == model["regression"]
    bound = profile("G3.0.98")
    assert bound["id"] == "G3.0.98"
    assert bound["target_tests"] == journal["target_tests"] + ["tests/structural_organization/test_oi10_r4c2b1_envelope_journal_admission.py"]
    assert len(set(bound["target_tests"])) == 132
    assert bound["regression"] == journal["regression"]
    terminal = profile("G3.0.99")
    assert terminal["id"] == "G3.0.99"
    assert terminal["target_tests"] == bound["target_tests"] + ["tests/structural_organization/test_oi10_r4c2b2_terminal_evidence.py"]
    assert len(set(terminal["target_tests"])) == 133
    assert terminal["regression"] == bound["regression"]
    checkpoint = profile("G3.0.100")
    assert checkpoint["id"] == "G3.0.100"
    assert checkpoint["target_tests"] == terminal["target_tests"] + ["tests/structural_organization/test_oi10_r4c2c1_checkpoint_intent.py"]
    assert len(set(checkpoint["target_tests"])) == 134
    assert checkpoint["regression"] == terminal["regression"]
    full_checkpoint = profile("G3.0.101")
    assert full_checkpoint["id"] == "G3.0.101"
    assert full_checkpoint["target_tests"] == checkpoint["target_tests"] + ["tests/structural_organization/test_oi10_r4c2c2_full_checkpoint.py"]
    assert len(set(full_checkpoint["target_tests"])) == 135
    assert full_checkpoint["regression"] == checkpoint["regression"]
    promotion = profile("G3.0.102")
    assert promotion["id"] == "G3.0.102"
    assert promotion["target_tests"] == full_checkpoint["target_tests"]
    assert len(set(promotion["target_tests"])) == 135
    assert promotion["regression"] == {"enabled": True, "path": "tests/"}
    assert full_checkpoint["regression"] == {"enabled": False, "path": "tests/"}
    p6 = profile("G3.0.103")
    assert p6["id"] == "G3.0.103"
    assert p6["target_tests"] == promotion["target_tests"]
    assert p6["regression"] == full_checkpoint["regression"]
    p6a = profile("G3.0.104")
    assert p6a["id"] == "G3.0.104"
    assert p6a["target_tests"] == p6["target_tests"]
    assert p6a["regression"] == p6["regression"]
    p6b = profile("G3.0.105")
    assert p6b["id"] == "G3.0.105"
    assert p6b["target_tests"] == p6a["target_tests"]
    assert p6b["regression"] == p6a["regression"]
    p6c = profile("G3.0.106")
    assert p6c["id"] == "G3.0.106"
    assert p6c["target_tests"] == p6b["target_tests"] + ["tests/structural_organization/test_oi10_r4c3p6c_construction_index.py"]
    assert len(set(p6c["target_tests"])) == 136
    assert p6c["regression"] == p6b["regression"]
    p6d = profile("G3.0.107")
    assert p6d["id"] == "G3.0.107"
    assert p6d["target_tests"] == p6c["target_tests"] + ["tests/structural_organization/test_oi10_r4c3p6d_fingerprint_ordering.py"]
    assert len(set(p6d["target_tests"])) == 137
    assert p6d["regression"] == p6c["regression"]
    p6e = profile("G3.0.108")
    assert p6e["id"] == "G3.0.108"
    assert p6e["target_tests"] == p6d["target_tests"] + ["tests/structural_organization/test_oi10_r4c3p6e_migration_and_guards.py"]
    assert len(set(p6e["target_tests"])) == 138
    assert p6e["regression"] == p6d["regression"]
    p6e3 = profile("G3.0.109")
    assert p6e3["id"] == "G3.0.109"
    assert p6e3["target_tests"] == p6e["target_tests"] + ["tests/structural_organization/test_oi10_r4c3p6e3_snapshot_witness.py"]
    assert len(set(p6e3["target_tests"])) == 139
    assert p6e3["regression"] == p6e["regression"]
    p6f3 = profile("G3.0.110")
    assert p6f3["id"] == "G3.0.110"
    assert p6f3["target_tests"] == p6e3["target_tests"] + ["tests/structural_organization/test_oi10_r4c3p6f3_neutral_integrity.py"]
    assert len(set(p6f3["target_tests"])) == 140
    assert p6f3["regression"] == p6e3["regression"]
    p6f3a = profile("G3.0.111")
    assert p6f3a["id"] == "G3.0.111"
    assert p6f3a["target_tests"] == p6f3["target_tests"] + ["tests/structural_organization/test_oi10_r4c3p6f3a_packaging_contract.py"]
    assert len(set(p6f3a["target_tests"])) == 141
    assert p6f3a["regression"] == p6f3["regression"]
    p6f4b = profile("G3.0.112")
    assert p6f4b["id"] == "G3.0.112"
    assert p6f4b["target_tests"] == p6f3a["target_tests"] + ["tests/structural_organization/test_oi10_r4c3p6f4b_outer_integrity.py"]
    assert len(set(p6f4b["target_tests"])) == 142
    assert p6f4b["regression"] == p6f3a["regression"]
    p6f4b1 = profile("G3.0.113")
    assert p6f4b1["id"] == "G3.0.113"
    assert p6f4b1["target_tests"] == p6f4b["target_tests"] + ["tests/structural_organization/test_oi10_r4c3p6f4b1_consumer_ledger.py"]
    assert len(set(p6f4b1["target_tests"])) == 143
    assert p6f4b1["regression"] == p6f4b["regression"]
    p6f4c = profile("G3.0.114")
    assert p6f4c["id"] == "G3.0.114"
    assert p6f4c["target_tests"] == p6f4b1["target_tests"] + ["tests/structural_organization/test_oi10_r4c3p6f4c_native_integrity.py"]
    assert len(set(p6f4c["target_tests"])) == 144
    assert p6f4c["regression"] == p6f4b1["regression"]
    p7_1a = profile("G3.0.115")
    assert p7_1a["id"] == "G3.0.115"
    assert p7_1a["target_tests"] == p6f4c["target_tests"] + ["tests/structural_organization/test_oi10_p7_1a_constructor_census.py"]
    assert len(set(p7_1a["target_tests"])) == 145
    assert p7_1a["regression"] == p6f4c["regression"]


def test_exact_runtime_relocation_and_dependency_direction():
    raw = git(ROOT, "show", "HEAD:" + NEUTRAL)
    assert blob_id(raw) == RESULT_BLOB
    syntax = ast.parse(raw)
    assert {(n.module, n.level) for n in ast.walk(syntax) if isinstance(n, ast.ImportFrom)} == {
        ("dataclasses", 0), ("typing", 0)}
    assert not any(isinstance(n, ast.Import) for n in ast.walk(syntax))
    for path, expected_module, expected_level in (
        (LEGACY, NEUTRAL_MODULE, 0), ("graph_engine/queries/__init__.py", "results", 1),
    ):
        parsed = ast.parse(git(ROOT, "show", "HEAD:" + path))
        assert len(parsed.body) == 3 and ast.get_docstring(parsed)
        imported = parsed.body[1]
        assert isinstance(imported, ast.ImportFrom)
        assert imported.module == expected_module and imported.level == expected_level
        assert [(a.name, a.asname) for a in imported.names] == [("GraphQueryResult", None)]
        exported = parsed.body[2]
        assert isinstance(exported, ast.Assign)
        assert len(exported.targets) == 1 and isinstance(exported.targets[0], ast.Name)
        assert exported.targets[0].id == "__all__" and ast.literal_eval(exported.value) == ["GraphQueryResult"]
    config = git(ROOT, "show", "HEAD:pyproject.toml")
    entry = b'    "graph_engine.queries",\n'
    assert config.count(entry) == 1
    algorithm_entry = b'    "graph_engine.algorithms",\n'
    assert config.count(algorithm_entry) == 1
    assert blob_id(config.replace(algorithm_entry, b"")) == F2J4_ORIGINALS["pyproject.toml"]
    assert blob_id(config.replace(algorithm_entry, b"").replace(entry, b"")) == ORIGINALS["pyproject.toml"]


def test_result_specific_static_census(record_testsuite_property):
    token = re.compile(r"\bGraphQueryResult\b", re.ASCII)
    dotted = re.compile(r"audit_engine[./]semantic_audit[./]graph[./]queries[./]results"
                        r"|graph_engine[./]queries[./]results", re.ASCII)
    report = scan(ROOT, symbols=("GraphQueryResult",),
                  anchors={LEGACY_PACKAGE, LEGACY_MODULE, "graph_engine.queries", "graph_engine.queries.results"},
                  token=token, dotted=dotted, all_regular=True,
                  schema="ae46/f2c-result-specific-census/v1")
    rows = report["rows"]
    assert report["commit"] == git(ROOT, "rev-parse", "HEAD").decode().strip()
    assert len(rows) == EXPECTED_ENTRY_COUNT
    assert all(r["status"] in {"scanned", "excluded_opaque_format"} for r in rows)
    assert not any(r.get("ast_status") == "parse_error" or r.get("unresolved_relative") for r in rows)
    opaque = [r for r in rows if r["status"] != "scanned"]
    p92=p9_2_load_manifest()
    historical=set(p92["accepted_f2c_opaque"])
    current_opaque={r["path"] for r in opaque}
    assert len(historical)==13 and len(current_opaque)==6
    assert current_opaque==set(p92["current_f2c_opaque"])==historical-set(P9_2_REMOVED)
    assert set(P9_2_REMOVED)<=historical
    definitions = [(r["path"], d["line"]) for r in rows for d in r.get("symbol_definitions", [])
                   if d["name"] == "GraphQueryResult"]
    assert definitions == [(NEUTRAL, 12)]
    assert next(r for r in rows if r["path"] == NEUTRAL)["blob"] == RESULT_BLOB
    imports = [(r["path"], i["module"], i["symbol"], i["alias"])
               for r in rows for i in r.get("target_imports", [])]
    # AST imports from actual Python code, not imports embedded in child
    # scripts or discovery strings. New test below uses strings deliberately.
    assert sorted(imports) == sorted([
        ("audit_engine/semantic_audit/graph/queries/__init__.py", LEGACY_MODULE, "GraphQueryResult", None),
        (LEGACY, NEUTRAL_MODULE, "GraphQueryResult", None),
        ("graph_engine/queries/__init__.py", NEUTRAL_MODULE, "GraphQueryResult", None),
        ("tests/structural_organization/test_f2b1_specification_conformance.py", LEGACY_PACKAGE, "GraphQueryResult", None),
        ("tests/structural_organization/test_f2b4_query_characterization.py", LEGACY_PACKAGE, "GraphQueryResult", None),
    ])
    hits = []
    for row in rows:
        if not (row.get("symbol_lines") or row.get("dotted_lines")
                or row.get("raw_ascii_signals", {}).get("symbol_lines")
                or row.get("raw_ascii_signals", {}).get("dotted_lines")):
            continue
        hits.append({k: row[k] for k in ("path", "blob", "status", "symbol_lines",
                                       "dotted_lines", "raw_ascii_signals", "target_imports",
                                       "dynamic_calls", "symbol_definitions") if k in row})
    # Explicitly retain all candidate rows for review; a new text/dynamic
    # signal is not proof of a runtime consumer, nor safe to discard.
    assert any(h["path"] == "audit_engine/semantic_audit/ae32a/audit.py" and h["symbol_lines"] for h in hits)
    assert any(h["path"] == "tests/structural_organization/test_f2b3_packaging_integrity.py" for h in hits)
    record_testsuite_property("f2c_result_specific_census", json.dumps({
        "commit": report["commit"], "tree": report["tree"], "entries": report["entry_count"],
        "statuses": report["statuses"], "ast_statuses": report["ast_statuses"],
        "definitions": definitions, "imports": imports, "candidates": hits,
        "opaque_paths": [r["path"] for r in opaque],
        "accepted_p9_1_opaque_paths": sorted(historical),
        "exact_removed_cache_paths": sorted(P9_2_REMOVED),
        "possible_python_dependents": report["possible_python_dependents"],
        "interpretation": "static screening only; not resolved calls, binary or external closure",
    }, sort_keys=True))



# These child scripts deliberately use literal module names rather than
# importing the candidate in the test runner. Each is a fresh process.
PROBE = r"""
import importlib
import inspect
import json
from pathlib import Path
import pickle
import sys
from dataclasses import FrozenInstanceError, fields
root, mode = sys.argv[1:]
sys.path.insert(0, root)
legacy = "audit_engine.semantic_audit.graph.queries.results"
neutral = "graph_engine.queries.results"
if mode == "neutral-first":
    class NoAudit:
        def find_spec(self, fullname, path=None, target=None):
            if fullname.split(".")[0] in {"audit_engine", "networkx", "scipy", "igraph", "graph_tool", "snap", "core", "formal", "providers"}:
                raise AssertionError("forbidden import: " + fullname)
            return None
    sys.meta_path.insert(0, NoAudit())
    module = importlib.import_module(neutral)
    package = importlib.import_module("graph_engine.queries")
else:
    module = importlib.import_module(legacy)
    package = importlib.import_module("audit_engine.semantic_audit.graph.queries")
cls = module.GraphQueryResult
assert package.GraphQueryResult is cls
assert cls.__module__ == neutral
assert [f.name for f in fields(cls)] == ["query_id", "entities", "relationships", "provenance"]
assert list(inspect.signature(cls).parameters) == ["query_id", "entities", "relationships", "provenance"]
empty = cls("q")
other = cls("q")
assert empty.to_dict() == {"query_id": "q", "entities": [], "relationships": [], "provenance": {}}
empty.provenance["x"] = 1
assert other.provenance == {}
payload = {"nested": ["one"]}
entities = [" a ", "a"]
instance = cls("é", entities, "XY", payload)
assert instance.entities is entities and instance.provenance is payload
projected = instance.to_dict()
assert projected == {"query_id": "é", "entities": [" a ", "a"], "relationships": ["X", "Y"], "provenance": {"nested": ["one"]}}
projected["entities"].append("other")
projected["provenance"]["top"] = True
assert entities == [" a ", "a"] and "top" not in payload
projected["provenance"]["nested"].append("two")
assert instance.provenance == {"nested": ["one", "two"]}
try:
    instance.query_id = "other"
except FrozenInstanceError:
    pass
else:
    raise AssertionError("field rebinding accepted")
for protocol in (0, 4, pickle.HIGHEST_PROTOCOL):
    restored = pickle.loads(pickle.dumps(instance, protocol=protocol))
    assert type(restored) is cls and restored == instance
# Trusted constant protocol-0 GLOBAL reference, not an arbitrary pickle.
global_ref = ("c" + cls.__module__ + "\nGraphQueryResult\n.").encode("ascii")
assert pickle.loads(global_ref) is cls
if mode == "neutral-first":
    assert not any(n.split(".")[0] in {"audit_engine", "networkx", "scipy", "igraph", "graph_tool", "snap", "core", "formal", "providers"} for n in sys.modules)
    assert Path(module.__file__).resolve().is_relative_to(Path(root).resolve())
else:
    assert "audit_engine.semantic_audit.graph.service" in sys.modules
if mode == "neutral-first":
    sys.meta_path.pop(0)
assert importlib.import_module(legacy).GraphQueryResult is cls
assert importlib.import_module("audit_engine.semantic_audit.graph.queries").GraphQueryResult is cls
assert importlib.import_module(neutral).GraphQueryResult is cls
assert importlib.import_module("graph_engine.queries").GraphQueryResult is cls
assert pickle.loads(b"caudit_engine.semantic_audit.graph.queries.results\nGraphQueryResult\n.") is cls
print(json.dumps({"module": cls.__module__, "signature_fields": list(inspect.signature(cls).parameters),
                  "empty": other.to_dict(), "instance": instance.to_dict(),
                  "shallow_alias_preserved": True, "pickle_roundtrip": True}, sort_keys=True, ensure_ascii=True))
"""


def run_probe(root, mode, outside):
    call = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", PROBE, str(root), mode],
                          cwd=outside, capture_output=True, timeout=60, check=False)
    assert call.returncode == 0, call.stderr.decode("utf-8", "replace")
    return json.loads(call.stdout.decode("utf-8"))


def test_actual_neutral_and_legacy_source_import_orders(tmp_path, record_testsuite_property):
    outside = tmp_path / "outside"
    outside.mkdir()
    legacy = run_probe(ROOT, "legacy-source", outside)
    neutral = run_probe(ROOT, "neutral-first", outside)
    assert legacy == neutral
    assert neutral["module"] == NEUTRAL_MODULE
    record_testsuite_property("f2c_source_import_identity", json.dumps({
        "selected_behavior": neutral, "neutral_first_guard": True,
        "legacy_first_identity": True, "source_blob": RESULT_BLOB,
    }, sort_keys=True))


def test_p8_1a_shared_inverse_prefix_and_historical_omission(record_testsuite_property):
    """Reproduce the failed run's omitted inverse without weakening any pin."""
    head = tree_rows()
    assert len(head) == EXPECTED_ENTRY_COUNT
    current = p8_2a_predecessor_rows(head)
    assert len(current) == 3029
    candidate = restore_rows(current, P8_1A_ORIGINALS, P8_1A_ADDITIONS)
    assert git_tree(candidate) == P8_1A_PREDECESSOR_TREE
    baseline = restore_rows(candidate, P8_1_ORIGINALS, P8_1_ADDITIONS)
    assert git_tree(baseline) == P8_1_PREDECESSOR_TREE
    correct = restore_rows(baseline, P8_0_ORIGINALS, P8_0_ADDITIONS)
    assert git_tree(correct) == P8_0_PREDECESSOR_TREE
    assert p8_prefix_to_p7_consolidation(head) == correct

    # Negative control: exactly the first missing inverse in run 51911071479.
    wrong = restore_rows(candidate, P8_0_ORIGINALS, P8_0_ADDITIONS)
    assert git_tree(wrong) == P8_1_OMISSION_TREE
    assert git_tree(wrong) != P8_0_PREDECESSOR_TREE
    wrong_by_path = {row[0]: row for row in wrong}
    correct_by_path = {row[0]: row for row in correct}
    assert set(wrong_by_path) - set(correct_by_path) == P8_1_ADDITIONS
    assert {path: row for path, row in wrong_by_path.items()
            if path not in P8_1_ADDITIONS} == correct_by_path

    # Both affected historical consumers must delegate the common prefix.
    # The cumulative gate and constructor census continue their distinct
    # historical tails; their existing manifest and tree assertions remain.
    gate_source = ast.parse((ROOT / "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py").read_bytes())
    census_source = ast.parse((ROOT / "tests/structural_organization/test_oi10_p7_1a_constructor_census.py").read_bytes())
    gate_fn, = [node for node in gate_source.body if isinstance(node, ast.FunctionDef)
                and node.name == "r3d5_measured_rows"]
    census_fn, = [node for node in census_source.body if isinstance(node, ast.FunctionDef)
                  and node.name == "p732_predecessor_rows"]
    for fn in (gate_fn, census_fn):
        calls = [node for node in ast.walk(fn) if isinstance(node, ast.Call)]
        assert sum((isinstance(node.func, ast.Name) and node.func.id == "p8_prefix_to_p7_consolidation")
                   or (isinstance(node.func, ast.Attribute) and node.func.attr == "p8_prefix_to_p7_consolidation")
                   for node in calls) == 1
        assert not any(isinstance(node, ast.Name) and node.id in
                       {"P8_2B_ORIGINALS", "P8_2A_ORIGINALS", "P8_1A_ORIGINALS", "P8_1_ORIGINALS", "P8_0_ORIGINALS"}
                       or isinstance(node, ast.Attribute) and node.attr in
                       {"P8_2B_ORIGINALS", "P8_2A_ORIGINALS", "P8_1A_ORIGINALS", "P8_1_ORIGINALS", "P8_0_ORIGINALS"}
                       for node in ast.walk(fn))
    record_testsuite_property("p8_1a_historical_consumer_reconstruction", json.dumps({
        "failed_source_tree": git_tree(candidate),
        "p8_0_tree": git_tree(baseline),
        "p7_consolidation_tree": git_tree(correct),
        "omission_tree": git_tree(wrong),
        "unexpected_paths": sorted(P8_1_ADDITIONS),
        "shared_prefix_consumers": ["r3d5_measured_rows", "p732_predecessor_rows"],
        "leaf_counts": [len(current), len(candidate), len(baseline), len(correct)],
        "historical_contract_weakened": False,
    }, sort_keys=True))


def test_p8_2a_current_optional_source_bridge(record_testsuite_property):
    """Exact current-source bridge; no optional import or native execution."""
    raw = (ROOT / P8_2A_MANIFEST).read_bytes()
    assert blob_id(raw) == P8_2A_MANIFEST_BLOB
    manifest = json.loads(raw)
    assert manifest["schema"] == "ae46/p8.2a/current-source-bridge/v1"
    accepted = manifest["accepted_p8_1"]
    assert accepted["tree"] == P8_2A_PREDECESSOR_TREE
    assert accepted["commit"] == "b004b5f7184376dd6d13681a5a68342c8f616ce9"
    assert accepted["targeted"] == {"passed": 3773, "total": 3773, "errors": 0, "skipped": 0}
    assert accepted["archive_opened"] is True
    historical = manifest["historical_test"]
    historical_raw = (ROOT / historical["path"]).read_bytes()
    assert blob_id(historical_raw) == historical["blob"]
    tree = ast.parse(historical_raw)
    pin_nodes = [n for n in tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "PINS" for t in n.targets)]
    assert len(pin_nodes) == 1
    old_pins = ast.literal_eval(pin_nodes[0].value)
    assert old_pins == historical["pins"] and len(old_pins) == 11
    current_pins = manifest["current_source_pins"]
    assert len(current_pins) == 46 and set(old_pins) <= set(current_pins)
    for path, oid in current_pins.items():
        assert blob_id(p10_2h1_prior(path)) == oid, path
    full = manifest["prior_full_engine_pin_manifest"]
    full_raw = (ROOT / full["path"]).read_bytes()
    assert blob_id(full_raw) == full["blob"]
    full_pins = json.loads(full_raw)["source_pins"]
    assert len(full_pins) == full["count"] == 393
    for path, oid in full_pins.items():
        assert blob_id(p10_2h1_prior(path)) == oid, path
    inverse = manifest["exact_inverse"]
    target = inverse["path"]
    drift = sorted(path for path, oid in old_pins.items() if current_pins[path] != oid)
    assert drift == manifest["historical_pin_drift"] == [target]
    assert target == "audit_engine/semantic_audit/graph/backend/adapter_traversal.py"
    assert old_pins[target] == inverse["old"] == "1e52884f4f36625a09189f766dd0a1c969cdb842"
    assert current_pins[target] == inverse["new"] == "b004a3671501be2e4a8a39841a22eea3588e5fc9"
    current = p10_2k_prior(target)
    lines = current.splitlines(keepends=True)
    hunks = inverse["hunks"]
    assert len(hunks) == 5
    last = 0
    for h in hunks:
        start, end = h["start"], h["end"]
        assert last <= start <= end <= len(lines)
        assert b"".join(lines[start:end]) == h["current"].encode("utf-8")
        assert h["current"] != h["historical"]
        last = end
    for h in reversed(hunks):
        lines[h["start"]:h["end"]] = h["historical"].encode("utf-8").splitlines(keepends=True)
    restored = b"".join(lines)
    assert blob_id(current) == inverse["new"]
    assert blob_id(restored) == inverse["old"]
    assert restored != current
    # Compare executable ASTs of the selection predicate; the drift is not a
    # change of adjacency dispatch. No optional library needs to be imported.
    def native_predicate(source):
        matches = [node.value for node in ast.walk(ast.parse(source))
                   if isinstance(node, ast.Assign)
                   and any(isinstance(t, ast.Attribute)
                           and t.attr == "_uses_native_local_adjacency" for t in node.targets)]
        assert len(matches) == 1
        return ast.dump(matches[0], include_attributes=False)
    assert native_predicate(restored) == native_predicate(current)
    routes = manifest["routes"]
    assert {name: route["kind"] for name, route in routes.items()} == {
        "igraph": "native_candidate", "graph-tool": "native_candidate",
        "snap-in-process": "canonical_fallback", "snap-worker": "isolated_native_candidate",
    }
    assert all(route["native_scc_claim"] is False for route in routes.values())
    assert "zero_native_adjacency" in routes["snap-in-process"]["required"]
    assert "positive_native_counters" not in routes["snap-in-process"]["required"]
    for name in ("igraph", "graph-tool", "snap-worker"):
        assert "positive_native_counters" in routes[name]["required"]
    workload = manifest["workload"]
    # Bind the accepted workload source, using the accepted predecessor tree
    # rather than changing the old P8.1 fixture or running new native routes.
    predecessor = {row[0]: row[2] for row in p8_2a_predecessor_rows(tree_rows())}
    assert predecessor[workload["baseline_test"]] == workload["baseline_blob"]
    assert [case["query"] for case in workload["public_queries"]] == [
        "STRUCTURAL", "DEPENDENCY", "PATH", "IMPACT",
    ]
    assert len(workload["nodes"]) == 4 and len(workload["edges"]) == 5
    assert manifest["decision"]["authority"] == "HOLD"
    assert manifest["decision"]["production_change_authorized"] is False
    assert manifest["decision"]["P8_2b"] == "GATED_ON_P8_2A"
    record_testsuite_property("p8_2a_current_source_bridge", json.dumps({
        "accepted_tree": accepted["tree"], "manifest_blob": P8_2A_MANIFEST_BLOB,
        "historical_pins": len(old_pins), "matching_historical_pins": len(old_pins) - len(drift),
        "drift": drift, "current_pins": len(current_pins), "full_engine_pins": len(full_pins),
        "historical_adapter": blob_id(restored), "current_adapter": blob_id(current),
        "reversible_hunks": len(hunks), "native_selection_ast_unchanged": True,
        "route_kinds": {name: route["kind"] for name, route in routes.items()},
        "native_execution": False, "runtime_campaign_pending": True,
        "historical_contract_weakened": False,
    }, sort_keys=True))


def test_p8_2b_dedicated_optional_campaign_boundary(record_testsuite_property):
    """Central profile verifies the live-campaign specification, not native execution."""
    raw = (ROOT / P8_2B_MANIFEST).read_bytes()
    assert blob_id(raw) == P8_2B_MANIFEST_BLOB
    m = json.loads(raw)
    assert m["schema"] == "ae46/p8.2b/live-optional-public-consumer/v1"
    assert m["accepted_p8_2a"]["tree"] == P8_2B_PREDECESSOR_TREE
    assert m["accepted_p8_2a"]["tests"] == 3774
    assert m["accepted_p8_2a"]["archive_verified"] is True
    assert blob_id((ROOT / m["bridge"]["path"]).read_bytes()) == m["bridge"]["blob"] == P8_2A_MANIFEST_BLOB
    pins = m["candidate_inputs"]
    assert set(pins) == {
        "tests/structural_organization/test_p8_2b_live_optional_public_service.py",
        "tools/run_p8_2b_public_native_campaign.py",
        ".github/workflows/p8_2b_optional_public_native.yml",
    }
    for path, oid in pins.items():
        content = p10_2h1_prior(path)
        assert blob_id(content) == oid, path
        if path.endswith(".py"):
            compile(content, path, "exec")
    wf = m["workflow"]
    raw_wf = (ROOT / wf["path"]).read_text(encoding="utf-8")
    config = yaml.load(raw_wf, Loader=yaml.BaseLoader)
    assert set(config["on"]) == {"workflow_dispatch"}
    assert config["on"]["workflow_dispatch"]["inputs"]["expected_sha"]["required"] == "true"
    job = config["jobs"]["live-public-native"]
    assert job["strategy"]["matrix"]["backend"] == wf["matrix"] == ["igraph", "graph-tool"]
    assert job["strategy"]["fail-fast"] == "false" and job["timeout-minutes"] == "40"
    assert wf["test_count_per_route"] == wf["property_count_per_route"] == 20
    assert any(step.get("uses") == "mamba-org/setup-micromamba@v2"
               and step["with"]["environment-file"] == ".github/environments/e85-graph-tool.yml"
               for step in job["steps"])
    assert "cmp .github/workflows/p8_2b_optional_public_native.yml" in raw_wf
    assert '[[ "$SOURCE_SHA" == "$EXPECTED_SHA" ]]' in raw_wf
    assert any(step.get("uses") == "actions/upload-artifact@v4" and step.get("if") == "always()"
               for step in job["steps"])
    assert len(m["case_labels"]) == len(set(m["case_labels"])) == 11
    assert m["acceptance"]["require_both_native_receipts"] is True
    assert m["acceptance"]["require_central_regression"] is True
    assert m["acceptance"]["unavailable_incompatible_crash_fail_closed"] is True
    assert m["acceptance"]["claim_production_approval"] is False
    assert m["decision"]["authority"] == "HOLD"
    record_testsuite_property("p8_2b_dedicated_campaign_boundary", json.dumps({
        "accepted_tree": P8_2B_PREDECESSOR_TREE, "manifest_blob": P8_2B_MANIFEST_BLOB,
        "campaign_pins": pins, "routes": wf["matrix"], "expected_tests_per_route": 20,
        "expected_properties_per_route": 20, "native_execution": False,
        "live_receipts_required": True, "historical_contract_weakened": False,
    }, sort_keys=True))


def p8_2b1_population_projection(rows):
    """Verify exact current membership and explicitly separate the dedicated route."""
    prior = p8_2b_predecessor_rows(rows)
    accepted = p8_2c_predecessor_rows(rows)
    current = {p: oid for p, mode, oid in accepted if p.endswith((".py", ".pyi"))}
    previous = {p: oid for p, mode, oid in prior if p.endswith((".py", ".pyi"))}
    assert len(current) == 1468 and len(previous) == 1466
    assert set(current) - set(previous) == set(P8_2B1_PYTHON_ADDITIONS)
    assert not set(previous) - set(current)
    assert all(current[p] == oid for p, oid in P8_2B1_PYTHON_ADDITIONS.items())
    assert {p for p in previous if current[p] != previous[p]} == {
        p for p in P8_2B1_ORIGINALS if p.endswith((".py", ".pyi"))}
    def modules(population):
        return {p for p in population if p.startswith("tests/") and p.endswith(".py")
                and (Path(p).name.startswith("test_") or Path(p).name.endswith("_test.py"))}
    current_tests, historical_tests = modules(current), modules(previous)
    assert len(current_tests) == 509 and len(historical_tests) == 508
    assert current_tests - historical_tests == {
        p for p in P8_2B1_PYTHON_ADDITIONS if p.startswith("tests/")}
    assert not historical_tests - current_tests
    return current, previous, current_tests, historical_tests


def test_p8_2b1_historical_population_and_native_source_bridge(record_testsuite_property):
    """Exact source lineage; native execution is credited only to the measured predecessor."""
    mraw = (ROOT / P8_2B1_MANIFEST).read_bytes()
    assert blob_id(mraw) == P8_2B1_MANIFEST_BLOB
    m = json.loads(mraw)
    assert m["schema"] == "ae46/p8.2b.1/historical-inventory-reconciliation/v1"
    assert m["correction_delta"]["originals"] == P8_2B1_ORIGINALS
    assert set(m["correction_delta"]["additions"]) == P8_2B1_ADDITIONS
    rows = tree_rows()
    assert len(rows) == EXPECTED_ENTRY_COUNT
    current, previous, current_tests, historical_tests = p8_2b1_population_projection(rows)
    assert m["population"]["new_python_pins"] == P8_2B1_PYTHON_ADDITIONS
    failure = m["failed_central"]
    assert failure["tree"] == P8_2B1_PREDECESSOR_TREE
    assert (failure["passed"], failure["targeted"], failure["failed"], failure["independent"]) == (3773, 3775, 2, 60)
    p8a = json.loads((ROOT / P8_2A_MANIFEST).read_bytes())
    p8b = json.loads((ROOT / P8_2B_MANIFEST).read_bytes())
    full = json.loads((ROOT / p8a["prior_full_engine_pin_manifest"]["path"]).read_bytes())["source_pins"]
    failed_rows = dict((path, oid) for path, mode, oid in p8_2b1_predecessor_rows(rows))
    corrected_rows = dict((path, oid) for path, mode, oid in p10_2h1_predecessor_rows(rows))
    # The complete native source envelope and all its declared pins are identical.
    pins = {**full, **p8a["current_source_pins"], **p8b["candidate_inputs"]}
    assert len(full) == 393 and len(p8a["current_source_pins"]) == 46 and len(p8b["candidate_inputs"]) == 3
    assert all(failed_rows[p] == corrected_rows[p] == oid for p, oid in pins.items())
    assert len(m["native_input_sha256"]) == 6
    for p, digest in m["native_input_sha256"].items():
        raw = p10_2h1_prior(p)
        assert failed_rows[p] == corrected_rows[p] == blob_id(raw)
        assert hashlib.sha256(raw).hexdigest() == digest
    assert set(m["native_receipts"]) == {"igraph", "graph-tool"}
    for receipt in m["native_receipts"].values():
        assert receipt["source"] == failure["source"] and receipt["run"] == 51934793663
        assert receipt["native_credit"] is True and receipt["state"] == "native_executed"
        assert receipt["tests"] == receipt["properties"] == 20
    assert m["source_bridge"]["native_credit_on_corrected_source"] is False
    assert m["decision"]["authority"] == "HOLD"
    assert m["qualification_status"] == p8b["qualification_status"]
    assert m["residual_status"] == p8b["residual_status"]
    # Fail closed on omissions, unrelated additions and native input drift.
    path = m["population"]["dedicated_test"]
    controls = {
        "omitted_dedicated_test": [r for r in rows if r[0] != path],
        "undeclared_python": rows + [["tests/test_undeclared_p8.py", "100644", "a" * 40]],
        "changed_native_input": [[p, mode, "a" * 40 if p == path else oid] for p, mode, oid in rows],
        "duplicate_path": rows + [next(r for r in rows if r[0] == path)],
    }
    for altered in controls.values():
        with pytest.raises(AssertionError):
            p8_2b1_population_projection(altered)
    record_testsuite_property("p8_2b1_inventory_and_native_lineage", json.dumps({
        "failed_tree": failure["tree"], "accepted_p8_2a_tree": P8_2B_PREDECESSOR_TREE,
        "current_python": len(current), "pre_p8_2b_python": len(previous),
        "current_test_modules": len(current_tests), "historical_test_modules": len(historical_tests),
        "native_pins_unchanged": len(pins), "native_receipts_source": failure["source"],
        "native_rerun_claimed": False, "negative_controls": sorted(controls),
        "historical_contract_weakened": False}, sort_keys=True))


def p8_2c_population_projection(rows):
    """Preserve the accepted P8.2b.1 cohort, never infer it by count alone."""
    prior = p8_2c_predecessor_rows(rows)
    current = {p:oid for p,mode,oid in p8_3_predecessor_rows(rows) if p.endswith((".py",".pyi"))}
    previous = {p:oid for p,mode,oid in prior if p.endswith((".py",".pyi"))}
    assert len(current)==1470 and len(previous)==1468
    assert set(current)-set(previous)==set(P8_2C_PYTHON_ADDITIONS)
    assert not set(previous)-set(current)
    assert all(current[p]==oid for p,oid in P8_2C_PYTHON_ADDITIONS.items())
    assert {p for p in previous if current[p]!=previous[p]}=={
        p for p in P8_2C_ORIGINALS if p.endswith((".py",".pyi"))}
    def modules(pop):
        return {p for p in pop if p.startswith("tests/") and p.endswith(".py")
                and (Path(p).name.startswith("test_") or Path(p).name.endswith("_test.py"))}
    actual, accepted = modules(current), modules(previous)
    assert len(actual)==510 and len(accepted)==509
    assert actual-accepted=={p for p in P8_2C_PYTHON_ADDITIONS if p.startswith("tests/")}
    assert not accepted-actual
    return current,previous,actual,accepted


def p8_2c_load_manifest():
    raw=(ROOT/P8_2C_MANIFEST).read_bytes()
    assert blob_id(raw)==P8_2C_MANIFEST_BLOB
    m=json.loads(raw)
    assert m["schema"]=="ae46/p8.2c/live-isolated-snap-public-consumer/v1"
    return m


def test_p8_2c_isolated_worker_campaign_boundary(record_testsuite_property):
    m=p8_2c_load_manifest()
    rows=tree_rows()
    assert len(rows)==EXPECTED_ENTRY_COUNT
    current,previous,actual,accepted=p8_2c_population_projection(rows)
    predecessor=dict((p,oid) for p,mode,oid in p8_2c_predecessor_rows(rows))
    corrected=dict((p,oid) for p,mode,oid in p10_2h1_predecessor_rows(rows))
    assert m["accepted_p8_2b1"]["tree"]==P8_2C_PREDECESSOR_TREE
    assert m["accepted_p8_2b1"]["targeted"]==3776
    assert m["accepted_p8_2b1"]["properties"]==2985
    assert m["accepted_p8_2b1"]["archive_independently_verified"]
    assert m["delta"]["originals"]==P8_2C_ORIGINALS and set(m["delta"]["additions"])==P8_2C_ADDITIONS
    assert m["population"]["new_python_pins"]==P8_2C_PYTHON_ADDITIONS
    for p,oid in m["source_pins"].items():
        assert predecessor[p]==corrected[p]==oid==blob_id(p10_2h1_prior(p))
    for p,oid in m["candidate_inputs"].items():
        assert corrected[p]==oid==blob_id(p10_2h1_prior(p))
        if p.endswith(".py"):
            compile(p10_2h1_prior(p),p,"exec")
    wf=".github/workflows/p8_2c_snap_public_worker.yml"
    text=(ROOT/wf).read_text()
    cfg=yaml.load(text,Loader=yaml.BaseLoader)
    assert set(cfg["on"])=={"workflow_dispatch"}
    assert cfg["on"]["workflow_dispatch"]["inputs"]["expected_sha"]["required"]=="true"
    job=cfg["jobs"]["snap-public-worker"]
    assert job["timeout-minutes"]=="40"
    assert "cmp .github/workflows/p8_2c_snap_public_worker.yml" in text
    assert '[[ "$SOURCE_SHA" == "$EXPECTED_SHA" ]]' in text
    assert "docker build --pull" in text and "tools/run_p8_2c_snap_public_campaign.py" in text
    assert any(step.get("uses")=="actions/upload-artifact@v4" and step.get("if")=="always()" for step in job["steps"])
    assert m["campaign"]["expected_tests"]==m["campaign"]["expected_properties"]==21
    assert m["campaign"]["claim_in_process_snap_native"] is False
    assert m["campaign"]["claim_actual_worker_state_corruption"] is False
    assert m["campaign"]["claim_native_scc"] is False
    old=json.loads((ROOT/P8_2B1_MANIFEST).read_bytes())
    assert m["prior_native_receipts"]==old["native_receipts"]
    assert m["qualification_status"]==old["qualification_status"] and m["residual_status"]==old["residual_status"]
    assert m["decision"]["authority"]=="HOLD"
    dedicated=next(p for p in P8_2C_PYTHON_ADDITIONS if p.startswith("tests/"))
    for bad in ([r for r in rows if r[0]!=dedicated],
                rows+[["tests/test_undeclared_p82c.py","100644","a"*40]],
                [[p,mode,"a"*40 if p==dedicated else oid] for p,mode,oid in rows],
                rows+[next(r for r in rows if r[0]==dedicated)]):
        with pytest.raises(AssertionError):
            p8_2c_population_projection(bad)
    record_testsuite_property("p8_2c_campaign_boundary",json.dumps({
        "accepted_tree":P8_2C_PREDECESSOR_TREE,"current_python":len(current),"previous_python":len(previous),
        "current_tests":len(actual),"previous_tests":len(accepted),"native_execution":False,
        "expected_native_tests":21,"source_pins":m["source_pins"],"campaign_pins":m["candidate_inputs"],
        "negative_controls":4,"prior_receipts_retained":True,"authority":"HOLD"},sort_keys=True))


P8_3_ISOLATED_BOOTSTRAP = r"""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import runpy
import sys

root = Path(sys.argv[1]).resolve()
assert sys.flags.isolated and sys.flags.no_site
assert sorted(p.name for p in root.iterdir()) == ["graph_engine", "independent_consumer.py"]
# Pin the interpreter's actual standard-library copy source before the consumer
# directory enters sys.path. Do not preimport copy to evade the import guard.
# Resolve from already loaded interpreter standard-library module origins.
# sysconfig.get_path() can load a platform-specific _sysconfigdata module
# whose generated name is outside sys.stdlib_module_names.
stdlib = Path(contextlib.__file__).resolve().parent
assert Path(json.__file__).resolve().parents[1] == stdlib
assert stdlib.is_relative_to(Path(sys.base_prefix).resolve())
copy_file = (stdlib / "copy.py").resolve()
assert copy_file.is_file() and copy_file.parent == stdlib
copy_source = copy_file.read_bytes()
trusted_copy_code = compile(copy_source, str(copy_file), "exec",
                            dont_inherit=True, optimize=sys.flags.optimize)
copy_digest = hashlib.sha256(copy_source).hexdigest()
copy_statement = "from org.python.core import PyStringMap"
copy_lines = [i for i,line in enumerate(copy_source.decode("utf-8").splitlines(),1)
              if line.strip() == copy_statement]
assert len(copy_lines) <= 1
assert "copy" not in sys.modules
sys.path.insert(0, str(root))
assert importlib.util.find_spec("audit_engine") is None
attempts = []
blocked_stdlib_probes = []
negative_controls = []
frozen_import_frames = {"<frozen importlib._bootstrap>",
                        "<frozen importlib._bootstrap_external>"}


def is_known_copy_probe(fullname, caller):
    # This is attribution of a refused probe, NOT an allow-list exception.
    if fullname != "org" or caller is None or not copy_lines:
        return False
    module = sys.modules.get("copy")
    return (module is not None
            and caller.f_globals is module.__dict__
            and caller.f_globals.get("__name__") == "copy"
            and caller.f_code.co_name == "<module>"
            and caller.f_code == trusted_copy_code
            and caller.f_lineno in copy_lines
            and Path(caller.f_code.co_filename).resolve() == copy_file
            and getattr(module, "__file__", None) is not None
            and Path(module.__file__).resolve() == copy_file
            and getattr(module, "__spec__", None) is not None
            and module.__spec__.name == "copy"
            and module.__spec__.origin is not None
            and Path(module.__spec__.origin).resolve() == copy_file)


class GraphOnlyImports:
    def find_spec(self, fullname, path=None, target=None):
        top = fullname.split(".")[0]
        if top != "graph_engine" and top not in sys.stdlib_module_names:
            caller = sys._getframe(1)
            while caller is not None and caller.f_code.co_filename in frozen_import_frames:
                caller = caller.f_back
            if is_known_copy_probe(fullname, caller):
                blocked_stdlib_probes.append({
                    "attempted_root": fullname, "origin_module": "copy",
                    "origin_path": str(copy_file), "source_sha256": copy_digest,
                    "source_line": caller.f_lineno, "statement": copy_statement,
                    "action": "blocked", "origin_verified": True})
            else:
                attempts.append(fullname)
            # Even the recognized CPython/Jython compatibility check is denied.
            raise ImportError("external dependency prohibited: " + fullname)
        return None


guard = GraphOnlyImports()
sys.meta_path.insert(0, guard)


def expect_blocked(label, invoke, expected):
    before = len(attempts)
    probe_count = len(blocked_stdlib_probes)
    try:
        invoke()
    except ImportError as exc:
        assert str(exc) == "external dependency prohibited: " + expected
    else:
        raise AssertionError("import guard admitted " + label)
    assert attempts[before:] == [expected], (label, attempts[before:])
    assert len(blocked_stdlib_probes) == probe_count, label
    negative_controls.append(label)
    del attempts[before:]


for name in ("audit_engine","networkx","scipy","igraph","graph_tool","snap","org"):
    expect_blocked(name, lambda name=name: importlib.import_module(name), name)
assert not attempts and not blocked_stdlib_probes
calls = {}
checked_files = set()
def observe(frame, event, arg):
    if event == "call":
        module = frame.f_globals.get("__name__", "")
        if module == "graph_engine" or module.startswith("graph_engine."):
            # Dataclass-generated functions have a synthetic code filename.
            # Only actual source-backed functions earn direct-call evidence.
            if frame.f_code.co_filename == "<string>":
                return
            filename = frame.f_code.co_filename
            if filename not in checked_files:
                assert Path(filename).resolve().is_relative_to(root / "graph_engine")
                checked_files.add(filename)
            key = module + ":" + frame.f_code.co_name
            calls[key] = calls.get(key, 0) + 1
sys.setprofile(observe)
buffer = io.StringIO()
try:
    with contextlib.redirect_stdout(buffer):
        runpy.run_path(str(root / "independent_consumer.py"), run_name="__main__")
finally:
    sys.setprofile(None)
assert not attempts, attempts
# Because copy is first loaded under the guard, an interpreter whose trusted
# source contains the compatibility statement must actually exhibit one denial.
assert "copy" in sys.modules
assert Path(sys.modules["copy"].__file__).resolve() == copy_file
assert len(blocked_stdlib_probes) == len(copy_lines), (blocked_stdlib_probes, copy_lines)
assert [r["source_line"] for r in blocked_stdlib_probes] == copy_lines
# Negative controls use the exact same import statement. An identical
# statement alone, a copy-named module, or a forged trusted filename is
# insufficient; the caller must be the genuine loaded stdlib module.
for label, filename, globals_name, spec in (
    ("consumer_same_statement", root / "independent_consumer.py", "independent_consumer", None),
    ("lookalike_copy_module", root / "copy.py", "copy", None),
    ("forged_trusted_filename", copy_file, "copy", sys.modules["copy"].__spec__),
):
    line = copy_lines[0] if copy_lines else 60
    code = compile("\n" * (line-1) + copy_statement, str(filename), "exec")
    namespace = {"__name__": globals_name, "__file__": str(filename), "__spec__": spec}
    expect_blocked(label, lambda: exec(code, namespace), "org")
# Even genuine module globals plus a forged filename cannot attest a
# separately compiled fragment as the complete trusted module code object.
expect_blocked("forged_code_in_real_copy_globals",
               lambda: exec(code, sys.modules["copy"].__dict__), "org")
assert not attempts and sys.meta_path[0] is guard
assert not any(n == "org" or n.startswith("org.") for n in sys.modules)
receipt = json.loads(buffer.getvalue())
actual_modules = sorted(n for n in sys.modules if n == "graph_engine" or n.startswith("graph_engine."))
assert sorted(receipt["imported_graph_modules"]) == actual_modules
assert all(Path(sys.modules[n].__file__).resolve().is_relative_to(root / "graph_engine") for n in actual_modules)
foreign = [n for n in sys.modules if n.split(".")[0] not in sys.stdlib_module_names
           and n.split(".")[0] not in {"__main__", "graph_engine"}]
assert not foreign, foreign
receipt.update({"graph_only_import_guard": True, "actual_modules": actual_modules,
                "observed_calls": calls, "external_import_attempts": attempts,
                "import_provenance": {
                    "python_version": sys.version.split()[0], "stdlib_copy_path": str(copy_file),
                    "stdlib_copy_sha256": copy_digest, "expected_probe_lines": copy_lines,
                    "blocked_stdlib_probes": blocked_stdlib_probes,
                    "negative_controls": negative_controls, "foreign_loaded": foreign,
                    "org_loaded": False, "blocklist_relaxed": False}})
print(json.dumps(receipt, sort_keys=True))
"""


def test_p8_3_independent_graph_consumer(tmp_path, record_testsuite_property):
    """Graph-only runtime evidence; independent computation and consumer policy."""
    raw=(ROOT/P8_3_MANIFEST).read_bytes()
    assert blob_id(raw)==P8_3_MANIFEST_BLOB
    m=json.loads(raw)
    assert m["schema"]=="ae46/p8.3/independent-consumer-neutrality/v1"
    rows=tree_rows()
    assert len(rows)==EXPECTED_ENTRY_COUNT
    correction_raw=(ROOT/P8_3A_MANIFEST).read_bytes()
    assert blob_id(correction_raw)==P8_3A_MANIFEST_BLOB
    correction=json.loads(correction_raw)
    assert correction["schema"]=="ae46/p8.3a/runtime-import-provenance/v1"
    corrected=p8_4_predecessor_rows(rows)
    failed=p8_3a_predecessor_rows(rows)
    prior=p8_3_predecessor_rows(rows)
    previous={p:oid for p,mode,oid in prior}
    failed_map={p:oid for p,mode,oid in failed}
    corrected_map={p:oid for p,mode,oid in corrected}
    current={p:oid for p,mode,oid in p10_2h1_predecessor_rows(rows)}
    assert len(failed)==3046 and git_tree(failed)==P8_3A_PREDECESSOR_TREE
    assert correction["failed_p8_3"]["tree"]==P8_3A_PREDECESSOR_TREE
    assert correction["failed_p8_3"]["failed"]==1 and correction["failed_p8_3"]["properties"]==2991
    assert correction["failed_p8_3"]["targeted_passed"]==3777
    assert correction["failed_p8_3"]["archive_independently_verified"]
    assert correction["failed_p8_3"]["missing_property"]=="p8_3_independent_consumer_neutrality"
    assert correction["delta"]["originals"]==P8_3A_ORIGINALS
    assert set(correction["delta"]["additions"])==P8_3A_ADDITIONS
    assert correction["p8_3_manifest"]=={"path":P8_3_MANIFEST,"blob":P8_3_MANIFEST_BLOB}
    assert {p for p in corrected_map if p not in failed_map}==P8_3A_ADDITIONS
    assert {p for p in failed_map if failed_map[p]!=corrected_map[p]}==set(P8_3A_ORIGINALS)
    assert correction["graph_package_pins"]==m["graph_package_pins"]
    assert correction["fixture_pins"]==m["fixture_pins"]
    assert correction["qualification_status"]==m["qualification_status"]
    assert correction["residual_status"]==m["residual_status"]
    assert correction["residual_asset_boundary"]==m["residual_asset_boundary"]
    assert correction["decision"]["authority"]=="HOLD"
    assert not correction["decision"]["consumer_activation_authorized"]
    failed_receipts=correction["failed_inventory_receipts"]
    assert failed_receipts["p8_3_reconstructed_accepted_p8_2c_tree"]==P8_3_PREDECESSOR_TREE
    fm=json.loads(failed_receipts["p8_3_current_mutation_population"])
    assert fm["tree"]==P8_3A_PREDECESSOR_TREE and fm["python_files"]==1471
    assert fm["source"]==correction["failed_p8_3"]["source"]
    assert len(prior)==3043 and m["accepted_p8_2c"]["tree"]==git_tree(prior)==P8_3_PREDECESSOR_TREE
    assert {p for p in failed_map if p not in previous}==P8_3_ADDITIONS
    assert {p for p in previous if previous[p]!=failed_map[p]}==set(P8_3_ORIGINALS)
    assert m["delta"]["originals"]==P8_3_ORIGINALS and set(m["delta"]["additions"])==P8_3_ADDITIONS
    assert m["accepted_p8_2c"]["targeted"]==3777 and m["accepted_p8_2c"]["properties"]==2989
    assert m["accepted_p8_2c"]["archive_independently_verified"]
    snap=m["native_snap_receipt"]
    assert snap["source"]==m["accepted_p8_2c"]["commit"]
    assert snap["source_tree"]==P8_3_PREDECESSOR_TREE
    assert snap["native_credit"] and snap["independent_runner_verified"]
    assert snap["tests"]==snap["properties"]==21 and len(snap["source_blob_pins"])==9
    for p,oid in snap["source_blob_pins"].items():
        assert current[p]==previous[p]==oid==blob_id(p10_2h1_prior(p))
        assert hashlib.sha256(p10_2h1_prior(p)).hexdigest()==snap["source_sha256_verified"][p]
    assert not any(snap[k] for k in ("native_scc_claim","in_process_snap_claim","actual_worker_state_corruption_claim"))
    old=p8_2c_load_manifest()
    assert m["prior_native_receipts"]==old["prior_native_receipts"]
    assert m["qualification_status"]==old["qualification_status"] and m["residual_status"]==old["residual_status"]
    assert m["decision"]["authority"]=="HOLD"
    assert not m["decision"]["consumer_activation_authorized"]
    receipts=m["accepted_inventory_receipts"]
    assert json.loads(receipts["p8_2c_current_mutation_population"])["python_files"]==1470
    assert json.loads(receipts["p8_2c_current_regression_population"])["current_test_modules"]==510
    assert len([p for p in current if p.endswith((".py",".pyi"))])==1471
    assert len([p for p in previous if p.endswith((".py",".pyi"))])==1470
    assert m["fixture_pins"]=={P8_3_FIXTURE:P8_3_FIXTURE_BLOB}
    assert not Path(P8_3_FIXTURE).name.startswith("test_") and not Path(P8_3_FIXTURE).name.endswith("_test.py")
    pins=m["graph_package_pins"]
    assert pins=={p:oid for p,oid in current.items() if p.startswith("graph_engine/")}
    assert len(pins)==17 and len([p for p in pins if p.endswith(".py")])==15
    assert set(m["residual_asset_boundary"])=={p for p in pins if not p.endswith(".py")}
    profile=yaml.safe_load((ROOT/"graph_engine/impact_profiles/GE-03.yaml").read_text())
    assert profile["target_tests"]==["tests/semantic_graph/test_ge03_impact_analysis.py"]
    assert json.loads((ROOT/"graph_engine/impact_schema.json").read_bytes())["required"]==[
        "source_snapshot","node_count","edge_count","impact_candidates"]

    isolated=tmp_path/"isolated-consumer"
    isolated.mkdir()
    for path,oid in {**pins,**m["fixture_pins"]}.items():
        data=(ROOT/path).read_bytes()
        assert current[path]==oid==blob_id(data)
        if path in pins:
            assert previous[path]==oid
        if path.endswith(".py"):
            tree=ast.parse(data,filename=path)
            for node in ast.walk(tree):
                if isinstance(node,ast.Import):
                    names=[n.name.split(".")[0] for n in node.names]
                elif isinstance(node,ast.ImportFrom) and not node.level:
                    names=[node.module.split(".")[0]]
                elif isinstance(node,ast.ImportFrom):
                    assert path.startswith("graph_engine/")
                    continue
                else:
                    continue
                assert all(n=="graph_engine" or n in sys.stdlib_module_names for n in names),(path,names)
        dest=isolated/(path if path in pins else "independent_consumer.py")
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    outside=tmp_path/"outside"
    outside.mkdir()
    call=subprocess.run([sys.executable,"-I","-S","-B","-c",P8_3_ISOLATED_BOOTSTRAP,str(isolated)],
                        cwd=outside,capture_output=True,text=True,timeout=60,check=False)
    assert call.returncode==0,call.stdout+"\n"+call.stderr
    result=json.loads(call.stdout)
    assert result["directed_topologies"]==512 and result["independent_root_walks"]==1536
    assert result["policy_invariant"] and result["domain_relabeling_invariant"] and result["snapshot_detached"]
    assert result["graph_only_import_guard"] and not result["external_import_attempts"]
    provenance=result["import_provenance"]
    assert provenance["python_version"]==sys.version.split()[0]
    assert not provenance["foreign_loaded"] and not provenance["org_loaded"]
    assert provenance["blocklist_relaxed"] is False
    controls=correction["controls"]["direct_blocked"]+correction["controls"]["origin_controls"]
    assert provenance["negative_controls"]==controls and len(controls)==11
    probes=provenance["blocked_stdlib_probes"]
    assert len(probes)==len(provenance["expected_probe_lines"])<=1
    # The exact CI runtime that failed must exhibit the measured optional probe.
    if provenance["python_version"]==correction["failed_p8_3"]["python"]:
        assert len(probes)==1 and provenance["expected_probe_lines"]==[60]
    for probe in probes:
        assert probe=={
            "attempted_root":"org","origin_module":"copy",
            "origin_path":provenance["stdlib_copy_path"],
            "source_sha256":provenance["stdlib_copy_sha256"],
            "source_line":provenance["expected_probe_lines"][0],
            "statement":correction["cause"]["statement"],
            "action":"blocked","origin_verified":True}
    expected_modules=sorted(p[:-3].replace("/__init__","").replace("/",".") for p in pins if p.endswith(".py"))
    assert result["actual_modules"]==expected_modules and len(expected_modules)==15
    assert len(result["literal_bound_cases"])==9 and len(result["refusals"])==4
    observed=result["observed_calls"]
    assert observed["graph_engine.algorithms.bounded_traversal:drive"]==1549
    assert observed["graph_engine.algorithms.strong_components:strongly_connected_components"]==514
    assert observed["graph_engine.model.versioned_snapshot:encode_working_graph"]>=6
    assert observed["graph_engine.model.versioned_snapshot:decode_graph"]==2
    assert observed["graph_engine.queries.membership:missing_node_ids"]>=1550

    # Negative controls for omission, addition, altered fixture and duplicates.
    for bad in ([r for r in rows if r[0]!=P8_3_FIXTURE],
                rows+[["tests/fixtures/graph_engine/undeclared.py","100644","a"*40]],
                [[p,mode,"a"*40 if p==P8_3_FIXTURE else oid] for p,mode,oid in rows],
                rows+[next(r for r in rows if r[0]==P8_3_FIXTURE)]):
        with pytest.raises(AssertionError):
            p8_3_predecessor_rows(bad)
    # The correction's own inverse must reject omission, altered manifest,
    # undeclared addition and duplicates before constructing historical trees.
    for bad in ([r for r in rows if r[0]!=P8_3A_MANIFEST],
                rows+[["docs/audit-engine/undeclared_p83a.md","100644","a"*40]],
                [[p,mode,"a"*40 if p==P8_3A_MANIFEST else oid] for p,mode,oid in rows],
                rows+[next(r for r in rows if r[0]==P8_3A_MANIFEST)]):
        with pytest.raises(AssertionError):
            p8_3a_predecessor_rows(bad)
    record_testsuite_property("p8_3a_runtime_import_provenance",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),
        "failed_p8_3":correction["failed_p8_3"],
        "failed_inventory_receipts":failed_receipts,
        "provenance":provenance,"unexpected_attempts":result["external_import_attempts"],
        "unchanged_graph_package_pins":m["graph_package_pins"],
        "unchanged_fixture_pins":m["fixture_pins"],
        "failed_tree_reconstructed":P8_3A_PREDECESSOR_TREE,
        "negative_tree_controls":4,"authority":"HOLD"},sort_keys=True))
    record_testsuite_property("p8_3_independent_consumer_neutrality",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"predecessor_tree":P8_3_PREDECESSOR_TREE,
        "package_pins":pins,"fixture_pins":m["fixture_pins"],"result":result,
        "current_python":1471,"previous_python":1470,"historical_python":1465,
        "current_test_modules":510,"negative_tree_controls":4,
        "accepted_inventory_receipts":receipts,"residual_asset_boundary":m["residual_asset_boundary"],
        "production_supervisor":False,"production_activation":False,"authority":"HOLD"},sort_keys=True))


def test_p8_4_bounded_consolidation_and_metadata_isolation(tmp_path, record_testsuite_property):
    """Bounded P8 closure assessment, not P9 or production activation."""
    import tomllib
    raw=(ROOT/P8_4_MANIFEST).read_bytes()
    assert blob_id(raw)==P8_4_MANIFEST_BLOB
    m=json.loads(raw)
    assert m["schema"]=="ae46/p8.4/bounded-consolidation-closure-assessment/v1"
    rows=p9_1_predecessor_rows(tree_rows())
    predecessor=p8_4_restore_predecessor_rows(rows)
    current={p:oid for p,mode,oid in rows}
    previous={p:oid for p,mode,oid in predecessor}
    assert len(rows)==3050 and len(predecessor)==3048
    assert git_tree(predecessor)==m["accepted_p8_3a"]["tree"]==P8_4_PREDECESSOR_TREE
    assert m["delta"]["originals"]==P8_4_ORIGINALS and set(m["delta"]["additions"])==P8_4_ADDITIONS
    assert set(previous)<=set(current)
    assert set(current)-set(previous)==P8_4_ADDITIONS
    assert {p for p in previous if previous[p]!=current[p]}==set(P8_4_ORIGINALS)
    assert {p:oid for p,oid in current.items() if p.endswith((".py",".pyi")) and p not in P8_4_ORIGINALS}=={
        p:oid for p,oid in previous.items() if p.endswith((".py",".pyi")) and p not in P8_4_ORIGINALS}
    assert sum(p.endswith((".py",".pyi")) for p in current)==1471
    assert sum(p.startswith("tests/") and p.endswith(".py") and
               (Path(p).name.startswith("test_") or Path(p).name.endswith("_test.py")) for p in current)==510
    stage=m["accepted_p8_3a"]
    assert stage["commit"]=="b65f279868fbc512cad55a97518c2df11a10292d"
    assert stage["archive_independently_verified"] and stage["targeted"]==3778 and stage["properties"]==2994
    assert stage["independent"]==60 and stage["steps"]==16 and stage["python"]=="3.11.18"
    assert not stage["regression_requested"]
    manifests={}
    for name,pin in m["previous_manifest_pins"].items():
        path,oid=pin["path"],pin["blob"]
        data=(ROOT/path).read_bytes()
        assert previous[path]==current[path]==oid==blob_id(data)
        manifests[name]=json.loads(data)
    assert set(manifests)=={"P8.0","P8.1","P8.1a","P8.2a","P8.2b","P8.2b.1","P8.2c","P8.3","P8.3a"}
    p80,p81,p81a,p82a,p82b,p82b1,p82c,p83,p83a=(manifests[k] for k in (
        "P8.0","P8.1","P8.1a","P8.2a","P8.2b","P8.2b.1","P8.2c","P8.3","P8.3a"))
    baseline=m["verified_p8_0_archive"]
    assert baseline["commit"]==p81["baseline"]["commit"]
    assert baseline["tree"]==p81["baseline"]["tree"]==P8_1_PREDECESSOR_TREE
    assert baseline["artifact_sha256"]==p81["baseline"]["artifact_digest"].removeprefix("sha256:")
    assert baseline["archive_independently_verified"] and baseline["targeted"]==3768
    p80_receipts=m["p8_0_archive_properties"]
    assert p80_receipts["p8_0_reconstructed_p7_consolidation_tree"]==P8_0_PREDECESSOR_TREE
    assert json.loads(p80_receipts["p8_0_isolated_graph_engine"])["audit_absent"] is True
    assert json.loads(p80_receipts["p8_0_backend_selection_boundary"])["native_execution"] is False
    assert m["accepted_stage_receipts"]=={
        "P8.0":baseline,"P8.1a":p82a["accepted_p8_1"],"P8.2a":p82b["accepted_p8_2a"],
        "P8.2b.1":p82c["accepted_p8_2b1"],"P8.2c":p83["accepted_p8_2c"],"P8.3a":stage}
    assert m["failed_stage_receipts"]=={
        "P8.1":p81a["prior_run"],"P8.2b-central":p82b1["failed_central"],"P8.3":p83a["failed_p8_3"]}
    assert m["native_receipts"]=={**p83["prior_native_receipts"],"snap-worker":p83["native_snap_receipt"]}
    assert p82b1["native_receipts"]==p83["prior_native_receipts"]
    assert p82b1["source_bridge"]["native_credit_on_corrected_source"] is False
    assert all(v["source"]==p82b1["source_bridge"]["native_execution_source"]
               and v["tests"]==v["properties"]==20 and v["native_credit"]
               for v in p83["prior_native_receipts"].values())
    assert p83["native_snap_receipt"]["source"]==p83["accepted_p8_2c"]["commit"]
    assert p83["native_snap_receipt"]["tests"]==p83["native_snap_receipt"]["properties"]==21
    assert not p83["native_snap_receipt"]["native_scc_claim"]
    scope=m["scope"]
    assert set(scope["public_consumer_routes"])==set(p81["routes"])=={"reference","networkx","scipy"}
    assert scope["route_selection_not_performance_ranking"] is True
    assert set(scope["direct_candidate_modules"])==set(p81["direct_call_candidates"])
    assert scope["import_only_candidates"]==p81["import_only_candidates"]
    assert len(scope["direct_candidate_modules"])==8 and len(scope["import_only_candidates"])==3
    for route,data in scope["public_consumer_routes"].items():
        assert data["query_results"]==["p81-dependency","p81-impact","p81-path","p81-structural"]
        assert data["observed_call_records"]>0
    assert not any(scope[k] for k in ("native_execution_rerun_claimed","native_scc_claim",
        "snap_inprocess_native_claim","supervisor_implemented","global_repository_neutrality_claim"))
    assert m["qualification_status"]==p83a["qualification_status"]
    assert m["residual_status"]==p83a["residual_status"]
    assert m["other_residuals"]==p80["other_residuals"]
    decision=m["decision"]
    assert decision["authority"]=="HOLD" and decision["OI10"]=="OPEN"
    assert decision["P7_overall_exit"]=="NOT_ESTABLISHED"
    assert all(not decision[k] for k in ("consumer_activation_authorized",
        "incremental_reuse_authorized","operational_publication_authorized",
        "production_change_authorized","relocation_authorized"))

    # Reconcile all measured production/bridge and native campaign source
    # identities against both trees; the original live gates check source bytes.
    assert p80["source_pins"]==p81["source_pins"] and len(p81["source_pins"])==393
    assert len(p82a["current_source_pins"])==46
    assert set(p81["source_pins"])=={p for p in current if p.startswith(("audit_engine/","graph_engine/")) and p.endswith(".py")}
    combined={}
    for pins in (p81["source_pins"],p82a["current_source_pins"],p82b["candidate_inputs"],
                 p82c["source_pins"],p82c["candidate_inputs"],m["graph_package_pins"],m["fixture_pins"]):
        for p,oid in pins.items():
            assert current[p]==previous[p]==oid, p
            assert p not in combined or combined[p]==oid, p
            combined[p]=oid
    assert m["graph_package_pins"]==p83["graph_package_pins"]==p83a["graph_package_pins"]
    assert m["fixture_pins"]==p83["fixture_pins"]==p83a["fixture_pins"]

    receipts=m["accepted_inventory_and_consumer_receipts"]
    old_result=json.loads(receipts["p8_3_independent_consumer_neutrality"])
    old_provenance=json.loads(receipts["p8_3a_runtime_import_provenance"])
    assert old_result["source"]==old_provenance["source"]==stage["commit"]
    assert receipts["p8_3a_reconstructed_failed_p8_3_tree"]==P8_3A_PREDECESSOR_TREE
    assert receipts["p8_3_reconstructed_accepted_p8_2c_tree"]==P8_3_PREDECESSOR_TREE
    assert old_provenance["failed_inventory_receipts"]==p83a["failed_inventory_receipts"]
    assert json.loads(receipts["p8_3_current_mutation_population"])["tree"]==P8_4_PREDECESSOR_TREE
    assert json.loads(receipts["p8_2c_current_regression_population"])["current_test_modules"]==510
    assert old_provenance["provenance"]["python_version"]=="3.11.18"
    assert old_provenance["provenance"]["stdlib_copy_sha256"]==p83a["cause"]["source_sha256"]
    assert len(old_provenance["provenance"]["blocked_stdlib_probes"])==1
    assert old_provenance["provenance"]["blocked_stdlib_probes"][0]["action"]=="blocked"
    assert not old_provenance["unexpected_attempts"] and not old_provenance["provenance"]["foreign_loaded"]
    assert old_result["result"]["import_provenance"]==old_provenance["provenance"]
    for k in ("p8_3_independent_consumer_neutrality","p8_3a_runtime_import_provenance","p8_3_current_mutation_population"):
        assert hashlib.sha256(receipts[k].encode()).hexdigest()==m["receipt_property_sha256"][k]

    # Repository-only compatibility metadata: explicitly excluded from all
    # measured distributions, not the current native GE-03 report contract.
    asset_pins={p:oid for p,oid in m["graph_package_pins"].items() if not p.endswith(".py")}
    python_pins={p:oid for p,oid in m["graph_package_pins"].items() if p.endswith(".py")}
    assert len(asset_pins)==2 and len(python_pins)==15
    assert set(asset_pins)==set(m["asset_disposition"])
    for p,oid in {**m["asset_review_source_pins"],**m["graph_package_pins"],**m["fixture_pins"]}.items():
        assert previous[p]==current[p]==oid==blob_id((ROOT/p).read_bytes()),p
    for p,oid in asset_pins.items():
        assert m["asset_disposition"][p]["blob"]==oid
        assert m["asset_disposition"][p]["relocation_authorized"] is False
    cfg=tomllib.loads((ROOT/"pyproject.toml").read_text())
    assert cfg["tool"]["setuptools"]["exclude-package-data"]["graph_engine"]==[
        "impact_schema.json","impact_profiles/*","impact_profiles/**/*"]
    manifest=(ROOT/"MANIFEST.in").read_text().splitlines()
    assert "exclude graph_engine/impact_schema.json" in manifest
    assert "prune graph_engine/impact_profiles" in manifest
    dist=m["packaging_evidence"]
    assert dist["source"]==stage["commit"]
    assert dist["property_sha256"]==m["receipt_property_sha256"]["f1_distribution_baseline"]
    assert set(dist["distributions"])=={"sdist","direct_wheel","sdist_rebuilt_wheel"}
    for record in dist["distributions"].values():
        assert set(record["graph_members"])==set(python_pins)
        assert record["legacy_assets_absent"]
    profile=yaml.safe_load((ROOT/"graph_engine/impact_profiles/GE-03.yaml").read_text())
    legacy_test="tests/semantic_graph/test_ge03_impact_analysis.py"
    native_test="tests/semantic_graph/test_ge03_native_impact_analysis.py"
    assert profile["id"]=="GE-03" and profile["target_tests"]==[legacy_test]
    schema=json.loads((ROOT/"graph_engine/impact_schema.json").read_bytes())
    legacy_fields=schema["required"]
    assert legacy_fields==m["asset_disposition"]["graph_engine/impact_schema.json"]["legacy_required"]
    tiny=ast.parse((ROOT/legacy_test).read_bytes())
    assert len(tiny.body)==1 and isinstance(tiny.body[0],ast.FunctionDef)
    assert tiny.body[0].name=="test_impact_contract"
    dictionaries=[n for n in ast.walk(tiny) if isinstance(n,ast.Dict)]
    assert len(dictionaries)==1 and [ast.literal_eval(k) for k in dictionaries[0].keys]==legacy_fields
    assert len([n for n in ast.walk(tiny) if isinstance(n,ast.Assert)])==2
    g43=yaml.safe_load((ROOT/"validation/profiles/G4.3.yaml").read_text())
    assert g43["target_tests"]==[native_test]
    central=yaml.safe_load((ROOT/"validation/profiles/G3.0.115.yaml").read_text())
    assert len(central["target_tests"])==145
    assert legacy_test not in central["target_tests"] and native_test not in central["target_tests"]
    native=ast.parse((ROOT/"audit_engine/semantic_audit/graph/native_impact_analysis.py").read_bytes())
    analyze=next(n for n in native.body if isinstance(n,ast.FunctionDef) and n.name=="analyze")
    report=next(n.value for n in ast.walk(analyze) if isinstance(n,ast.Assign) and isinstance(n.value,ast.Dict)
                and any(isinstance(t,ast.Name) and t.id=="report" for t in n.targets))
    fields={ast.literal_eval(k):v for k,v in zip(report.keys,report.values)}
    assert set(legacy_fields).isdisjoint(fields)
    assert {"baseline_snapshot_sha256","compared_snapshot_sha256","review_candidates",
            "review_candidate_count","provenance_verified"}<=set(fields)
    assert all(ast.literal_eval(fields[k]) is False for k in (
        "scientific_truth_established","automatic_approval_permitted","authoritative_graph_mutation_permitted"))
    # Bounded lexical inspection of all 15 neutral sources and the selected
    # native report implementation; no global dynamic-reference absence claim.
    inspected=[*python_pins,"audit_engine/semantic_audit/graph/native_impact_analysis.py"]
    for p in inspected:
        tree=ast.parse((ROOT/p).read_bytes(),filename=p)
        for node in ast.walk(tree):
            if isinstance(node,ast.Constant) and isinstance(node.value,str):
                assert not any(token in node.value for token in (
                    "impact_schema.json","GE-03.yaml","impact_profiles")), (p,node.lineno)

    # Metamorphic comparison: same exact source-backed consumer, same
    # interpreter, with and without the two repository-only metadata files.
    isolated=tmp_path/"p8-4-isolated"
    isolated.mkdir()
    for path,oid in {**m["graph_package_pins"],**m["fixture_pins"]}.items():
        data=(ROOT/path).read_bytes()
        assert blob_id(data)==oid
        dest=isolated/(path if path in m["graph_package_pins"] else "independent_consumer.py")
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    outside=tmp_path/"outside"
    outside.mkdir()
    observations={}
    for variant in ("with_legacy_metadata","without_legacy_metadata"):
        if variant=="without_legacy_metadata":
            for p in asset_pins:
                (isolated/p).unlink()
            (isolated/"graph_engine/impact_profiles").rmdir()
        actual={p.relative_to(isolated).as_posix() for p in isolated.rglob("*") if p.is_file()}
        assert actual==set(python_pins)|({"independent_consumer.py"})|(
            set(asset_pins) if variant=="with_legacy_metadata" else set())
        call=subprocess.run([sys.executable,"-I","-S","-B","-c",P8_3_ISOLATED_BOOTSTRAP,str(isolated)],
                            cwd=outside,capture_output=True,text=True,timeout=60,check=False)
        assert call.returncode==0,call.stdout+"\n"+call.stderr
        observations[variant]=json.loads(call.stdout)
    assert observations["with_legacy_metadata"]==observations["without_legacy_metadata"]
    result=observations["without_legacy_metadata"]
    for k in ("directed_topologies","independent_root_walks","policy_invariant","domain_relabeling_invariant",
              "snapshot_detached","literal_bound_cases","refusals","literal_occurrence_tokens","actual_modules"):
        assert result[k]==old_result["result"][k],k
    assert not result["external_import_attempts"] and not result["import_provenance"]["foreign_loaded"]
    assert len(result["import_provenance"]["negative_controls"])==11
    for method in ("graph_engine.algorithms.bounded_traversal:drive",
                   "graph_engine.algorithms.strong_components:strongly_connected_components"):
        assert result["observed_calls"][method]==old_result["result"]["observed_calls"][method]
    for p in asset_pins:
        assert blob_id((ROOT/p).read_bytes())==asset_pins[p]  # real repository untouched
    for bad in ([r for r in rows if r[0]!=P8_4_MANIFEST],
                rows+[["docs/audit-engine/undeclared_p84.md","100644","a"*40]],
                [[p,mode,"a"*40 if p==P8_4_MANIFEST else oid] for p,mode,oid in rows],
                rows+[next(r for r in rows if r[0]==P8_4_MANIFEST)]):
        with pytest.raises(AssertionError):
            p8_4_restore_predecessor_rows(bad)
    record_testsuite_property("p8_4_bounded_consolidation_and_metadata_isolation",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),
        "accepted_predecessor_tree":P8_4_PREDECESSOR_TREE,"manifest_pins":m["previous_manifest_pins"],
        "distinct_unchanged_source_pins":len(combined),"accepted_run":stage["run"],
        "verified_p8_0_run":baseline["run"],"routes":scope["public_consumer_routes"],
        "native_receipts":m["native_receipts"],"native_execution_rerun_claimed":False,
        "package_pins":m["graph_package_pins"],"fixture_pins":m["fixture_pins"],
        "asset_disposition":m["asset_disposition"],"packaging_evidence":dist,
        "asset_free_result":result,"with_without_exact_equality":True,
        "static_inspection_sources":inspected,"global_reference_absence_claim":False,
        "negative_tree_controls":4,"current_python":1471,"current_test_modules":510,
        "historical_python":1465,"qualification_status":m["qualification_status"],
        "residual_status":m["residual_status"],"authority":"HOLD",
        "closure_candidate_only":True,"production_activation":False},sort_keys=True))


def p9_1_read_objects(rows, limits, supplied=None):
    """Read each unique Git object exactly once; size-check before allocating."""
    from io import BytesIO
    all_ids={oid for _,_,oid in rows}
    supplied={} if supplied is None else dict(supplied)
    assert set(supplied)<=all_ids
    assert all(blob_id(b)==oid and len(b)<=limits["blob_bytes"] for oid,b in supplied.items())
    ids=sorted(all_ids-set(supplied))
    assert len(rows)<=limits["entries"]
    request=("\n".join(ids)+"\n").encode("ascii")
    sizes=git(ROOT,"cat-file","--batch-check",data=request).decode("ascii").splitlines()
    assert len(sizes)==len(ids)
    expected={}
    for oid,line in zip(ids,sizes):
        actual,kind,size=line.split()
        assert actual==oid and kind=="blob"
        n=int(size)
        assert 0<=n<=limits["blob_bytes"]
        expected[oid]=n
    assert sum(expected.values())+sum(len(b) for b in supplied.values())<=limits["total_bytes"]
    stream=BytesIO(git(ROOT,"cat-file","--batch",data=request))
    objects=dict(supplied)
    for oid in ids:
        header=stream.readline().decode("ascii").rstrip("\n")
        assert header==f"{oid} blob {expected[oid]}"
        data=stream.read(expected[oid])
        assert len(data)==expected[oid] and stream.read(1)==b"\n"
        assert blob_id(data)==oid
        objects[oid]=data
    assert stream.read()==b""
    return objects


def p9_1_reference_signals(data, tokens):
    """Byte-level substring signals, including opaque formats, not resolved callers."""
    try:
        text=data.decode("utf-8")
        textual="\0" not in text
    except UnicodeDecodeError:
        textual=False
    hits={}
    for token in tokens:
        needle=token.encode("ascii")
        count=data.count(needle)
        if count:
            # Report exact counts; cap only the preview lines, never the counts.
            # No line interpretation for opaque data.
            lines=[]
            if textual:
                offset=0
                for _ in range(min(count,12)):
                    pos=data.index(needle,offset)
                    lines.append(data.count(b"\n",0,pos)+1)
                    offset=pos+len(needle)
            hits[token]={"count":count,"first_occurrence_lines":lines,
                         "line_preview_truncated":textual and count>12}
    return ("utf8_text" if textual else "opaque_bytes"),hits


def p9_1_imports(data,path):
    from importlib.util import resolve_name
    tree=ast.parse(data,filename=path)
    package=path.removesuffix(".py").replace("/",".").rsplit(".",1)[0]
    imports=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):
            imports.extend(a.name for a in node.names)
        elif isinstance(node,ast.ImportFrom):
            imports.append(resolve_name("."*node.level+(node.module or ""),package)
                           if node.level else node.module)
    return sorted(set(imports))


def test_p9_1_stabilized_baseline_ownership_and_compatibility_census(record_testsuite_property):
    """Source-bound P9 entry; a scan is not permission to remove or relocate."""
    from collections import Counter
    raw=(ROOT/P9_1_MANIFEST).read_bytes()
    assert blob_id(raw)==P9_1_MANIFEST_BLOB
    m=json.loads(raw)
    assert m["schema"]=="ae46/p9.1/stabilized-baseline-entry/v1"
    head=tree_rows()
    rows=p9_2_predecessor_rows(head)
    previous=p9_1_restore_predecessor_rows(rows)
    p92=p9_2_load_manifest()
    current={p:(mode,oid) for p,mode,oid in rows}
    prior={p:(mode,oid) for p,mode,oid in previous}
    assert len(rows)==m["expected"]["leaves"]==3052
    assert len(previous)==m["accepted_p8_4"]["leaves"]==3050
    assert m["delta"]["originals"]==P9_1_ORIGINALS
    assert set(m["delta"]["additions"])==P9_1_ADDITIONS
    assert set(prior)<=set(current) and set(current)-set(prior)==P9_1_ADDITIONS
    assert {p for p in prior if prior[p]!=current[p]}==set(P9_1_ORIGINALS)
    assert {p for p in current if p.endswith((".py",".pyi"))}=={p for p in prior if p.endswith((".py",".pyi"))}
    assert sum(p.endswith((".py",".pyi")) for p in current)==1471
    assert sum(p.startswith("tests/") and p.endswith(".py") and
               (Path(p).name.startswith("test_") or Path(p).name.endswith("_test.py")) for p in current)==510
    accepted=m["accepted_p8_4"]
    assert accepted["commit"]=="e0f2995c3d7650775332a19cbf1e47a7cc056050"
    assert accepted["run"]==51954096303 and accepted["artifact"]==17914384242
    assert accepted["archive_independently_verified"] and accepted["tree"]==git_tree(previous)
    assert accepted["targeted"]==3779 and accepted["independent"]==60 and accepted["steps"]==16
    assert accepted["properties"]==2996 and accepted["python"]=="3.11.18" and not accepted["regression_requested"]
    for k,value in m["accepted_receipts"].items():
        assert hashlib.sha256(value.encode()).hexdigest()==m["accepted_property_hashes"][k]
    closure=json.loads(m["accepted_receipts"]["p8_4_bounded_consolidation_and_metadata_isolation"])
    assert closure["source"]==accepted["commit"] and closure["with_without_exact_equality"]
    assert closure["distinct_unchanged_source_pins"]==425 and closure["negative_tree_controls"]==4
    assert closure["asset_free_result"]["directed_topologies"]==512
    assert closure["asset_free_result"]["independent_root_walks"]==1536
    prov=closure["asset_free_result"]["import_provenance"]
    assert prov["python_version"]=="3.11.18" and len(prov["negative_controls"])==11
    assert not prov["foreign_loaded"] and not prov["blocklist_relaxed"]
    assert len(prov["blocked_stdlib_probes"])==1 and prov["blocked_stdlib_probes"][0]["source_line"]==60
    assert prov["blocked_stdlib_probes"][0]["action"]=="blocked"
    assert m["accepted_receipts"]["p8_4_reconstructed_accepted_p8_3a_tree"]==P8_4_PREDECESSOR_TREE
    assert json.loads(m["accepted_receipts"]["p8_3_current_mutation_population"])["tree"]==P9_1_PREDECESSOR_TREE
    pin=m["previous_manifest"]
    assert pin=={"path":P8_4_MANIFEST,"blob":P8_4_MANIFEST_BLOB}
    assert prior[pin["path"]]==current[pin["path"]]==("100644",pin["blob"])
    assert m["qualification_status"]==closure["qualification_status"]
    assert m["residual_status"]==closure["residual_status"]
    assert m["decision"]["P8"]=="CLOSED_BOUNDED_QUALIFIED"
    assert m["decision"]["P9"]=="ENTRY_CENSUS_CI_PENDING"
    assert m["decision"]["P7_overall_exit"]=="NOT_ESTABLISHED"
    assert m["decision"]["OI10"]=="OPEN" and m["decision"]["authority"]=="HOLD"
    assert not any(v for k,v in m["decision"].items() if k.endswith("_authorized"))
    assert not m["decision"]["global_caller_closure"] and not m["decision"]["supervisor_implemented"]

    # All tracked paths, including formats excluded from earlier F1 lexical
    # census, receive an exact content read. Bound sizes before reading.
    limits=m["scan_limits"]
    assert limits=={"entries":20000,"blob_bytes":4194304,"total_bytes":134217728}
    supplied=p9_2_historical_bytes(head,p92)
    wanted={oid for _,_,oid in rows}
    supplied.update({blob_id(b):b for b in (p10_7d_sources() | p10_4a_sources() | p10_3a_sources() | p10_2k1_sources() | p10_2k_sources() | p10_2h1_sources()).values() if blob_id(b) in wanted})
    data=p9_1_read_objects(rows,limits,supplied)
    for p,oid in m["review_source_pins"].items():
        assert prior[p]==current[p] and current[p][1]==oid==blob_id(data[oid])
    assert b"__pycache__/" in data[current[".gitignore"][1]].splitlines()
    assert b"*.py[cod]" in data[current[".gitignore"][1]].splitlines()
    inventory=m["ownership_inventory"]
    declared={r["path"]:r for r in inventory}
    actual={p for p in current if p.startswith(("audit_engine/","graph_engine/"))}
    assert len(declared)==len(inventory)==len(actual)==442 and set(declared)==actual
    assert sum(p.startswith("audit_engine/") for p in actual)==425
    assert sum(p.startswith("graph_engine/") for p in actual)==17
    assert m["role_labels_provisional"]
    roles=Counter()
    imports={}
    for path,r in declared.items():
        assert prior[path]==current[path] and current[path][1]==r["blob"]
        assert r["disposition"] in {"retain_current_owner","retain_pending_review"}
        assert r["owner"] in {"audit_engine","graph_engine","repository_hygiene"}
        assert r["role_candidate"]
        roles[r["role_candidate"]]+=1
        if r["kind"]=="python":
            assert path.endswith(".py") and r["owner"]==path.split("/")[0]
            imports[path]=p9_1_imports(data[r["blob"]],path)
            assert imports[path]==r["imports"],path
        else:
            assert not path.endswith(".py")
    assert len(imports)==393
    direct=sorted(p for p,ii in imports.items() if p.startswith("audit_engine/") and
                  any(i.split(".")[0]=="graph_engine" for i in ii))
    roots=sorted({i.split(".")[0] for p,ii in imports.items() if p.startswith("graph_engine/") for i in ii})
    assert direct==m["direct_audit_importers"] and len(direct)==11
    assert roots==m["graph_import_roots"] and "audit_engine" not in roots

    caches=m["cache_candidates"]
    assert len(caches)==7 and {r["path"] for r in caches}=={p for p in current if p.endswith(".pyc")}
    assert sum(r["path"].startswith("audit_engine/") for r in caches)==5
    cache_headers={}
    import importlib.util
    for cache in caches:
        p=cache["path"]; source=cache["source_path"]
        assert cache["disposition"]=="candidate_only_no_deletion"
        assert current[p]==prior[p] and current[p][1]==cache["blob"]
        assert current[source]==prior[source] and current[source][1]==cache["source_blob"]
        assert "/__pycache__/" in p and source.endswith(".py")
        b=data[cache["blob"]]
        assert len(b)>=16 and b[2:4]==b"\r\n"
        cache_headers[p]={"magic_hex":b[:4].hex(),"matches_current_interpreter":b[:4]==importlib.util.MAGIC_NUMBER,
                          "flags":int.from_bytes(b[4:8],"little"),"source":source}
    for dist in m["actual_distribution_receipt"].values():
        assert not dist["compiled_or_cache_members"] and dist["candidates_absent"]
    assert m["legacy_metadata"]==closure["asset_disposition"]
    candidates=[*m["legacy_metadata"],*(r["path"] for r in caches),*m["compatibility_module_candidates"]]
    for path in candidates:
        assert current[path]==prior[path]
    tokens={"__pycache__",".pyc","impact_profiles","impact_schema.json","GE-03.yaml"}
    for path in candidates:
        tokens.add(path)
        tokens.add(Path(path).name)
        if path.endswith(".py"):
            tokens.add(path.removesuffix(".py").replace("/","."))
    # Whole-repository byte scan; generated evidence/qualification references
    # are not silently discarded and never interpreted as executable uses.
    formats=Counter(); hits=[]; occurrences=Counter(); total=0
    for path,mode,oid in rows:
        b=data[oid]; total+=len(b)
        fmt,signals=p9_1_reference_signals(b,sorted(tokens))
        formats[fmt]+=1
        if signals:
            hits.append({"path":path,"blob":oid,"format":fmt,"signals":signals})
            occurrences.update({k:v["count"] for k,v in signals.items()})
    assert sum(formats.values())==len(rows) and len(data)==len({oid for _,_,oid in rows})
    assert all(v>0 for v in occurrences.values())
    assert any(h["path"]==".gitignore" and "__pycache__" in h["signals"] for h in hits)
    for path in (P9_1_MANIFEST,P8_4_MANIFEST,"pyproject.toml","MANIFEST.in"):
        assert any(h["path"]==path for h in hits)
    fmt,signals=p9_1_reference_signals(b"\x00\xffimpact_schema.json",["impact_schema.json"])
    assert fmt=="opaque_bytes" and signals["impact_schema.json"]=={"count":1,"first_occurrence_lines":[],"line_preview_truncated":False}
    fmt,signals=p9_1_reference_signals(b"x\n"+b"GE-03.yaml\n"*13,["GE-03.yaml","absent"])
    assert fmt=="utf8_text" and signals=={"GE-03.yaml":{"count":13,"first_occurrence_lines":list(range(2,14)),"line_preview_truncated":True}}
    for bad in ([r for r in rows if r[0]!=P9_1_MANIFEST],
                rows+[["docs/audit-engine/undeclared_p91.md","100644","a"*40]],
                [[p,mode,"a"*40 if p==P9_1_MANIFEST else oid] for p,mode,oid in rows],
                rows+[next(r for r in rows if r[0]==P9_1_MANIFEST)]):
        with pytest.raises(AssertionError):
            p9_1_restore_predecessor_rows(bad)
    replay=json.dumps({
        "source":p92["accepted_p9_1"]["commit"],"current_tree":git_tree(rows),
        "accepted_p8_4_tree":P9_1_PREDECESSOR_TREE,"accepted_run":accepted["run"],"entry_count":len(rows),
        "unique_blobs":len(data),"unique_bytes":sum(len(b) for b in data.values()),"path_bytes":total,
        "formats":dict(formats),"ownership_paths":len(inventory),"role_candidates":dict(roles),"source_imports_replayed":len(imports),
        "direct_audit_importers":direct,"graph_import_roots":roots,"cache_candidates":cache_headers,
        "reference_tokens":sorted(tokens),"reference_counts":dict(occurrences),"reference_hits":hits,
        "scan_kind":"literal byte signals across all tracked blobs; not resolved references",
        "negative_tree_controls":4,"reference_signal_controls":2,"decision":m["decision"],
        "qualification_status":m["qualification_status"],"residual_status":m["residual_status"]},sort_keys=True)
    expected=p9_2_decode(p92["accepted_census_receipt"],p92["limits"]["blob_bytes"])
    assert replay.encode()==expected
    assert hashlib.sha256(expected).hexdigest()==p92["accepted_property_hashes"]["p9_1_stabilized_baseline_ownership_and_compatibility_census"]
    record_testsuite_property("p9_1_stabilized_baseline_ownership_and_compatibility_census",replay)


def p9_2_load_manifest():
    raw=(ROOT/P9_2_MANIFEST).read_bytes()
    assert blob_id(raw)==P9_2_MANIFEST_BLOB
    m=json.loads(raw)
    assert m["schema"]=="ae46/p9.2/tracked-bytecode-hygiene/v1"
    assert m["delta"]=={"originals":P9_2_ORIGINALS,"additions":m["delta"]["additions"],"removed":P9_2_REMOVED}
    assert set(m["delta"]["additions"])==P9_2_ADDITIONS
    return m


def p9_2_decode(record, max_size):
    """Bounded exact historical transport; bytes are data, never deserialized code."""
    import base64
    import zlib
    assert record["codec"]=="zlib+base64"
    size=record["size_bytes"]
    assert type(size) is int and 0<=size<=max_size
    encoded=record["encoded"]
    assert isinstance(encoded,str) and len(encoded)<=2*max_size
    compressed=base64.b64decode(encoded,validate=True)
    assert len(compressed)<=max_size
    decompressor=zlib.decompressobj()
    raw=decompressor.decompress(compressed,size+1)
    assert len(raw)==size and decompressor.eof and not decompressor.unused_data and not decompressor.unconsumed_tail
    assert hashlib.sha256(raw).hexdigest()==record["sha256"]
    if "blob" in record:
        assert blob_id(raw)==record["blob"]
    return raw


def p9_2_historical_bytes(rows,m):
    """Rebuild removed and modified historical blobs without a parent checkout."""
    failed=p9_2a_predecessor_rows(rows)
    current={p:(mode,oid) for p,mode,oid in failed}
    prefix=m["append_only_prefixes"]
    transport=m["historical_transport"]
    assert set(prefix)|set(transport)==set(P9_2_ORIGINALS)|set(P9_2_REMOVED)
    assert set(prefix).isdisjoint(transport)
    assert set(prefix)<=set(P9_2_ORIGINALS)
    assert sum(r["size_bytes"] for r in [*prefix.values(),*transport.values()])<=m["limits"]["historical_transport_total_bytes"]
    expected={**P9_2_ORIGINALS,**P9_2_REMOVED}
    data={}
    for path,record in transport.items():
        raw=p9_2_decode(record,m["limits"]["blob_bytes"])
        assert blob_id(raw)==record["blob"]==expected[path]
        data[record["blob"]]=raw
    for path,record in prefix.items():
        raw=p9_2a_parent_doc(path,rows)
        assert blob_id(raw)==current[path][1]
        old=raw[:record["size_bytes"]]
        assert len(old)==record["size_bytes"] and len(raw)>len(old)
        assert hashlib.sha256(old).hexdigest()==record["sha256"]
        assert hashlib.sha256(raw[len(old):]).hexdigest()==record["append_sha256"]
        assert blob_id(old)==record["blob"]==expected[path]
        data[record["blob"]]=old
    assert set(data)==set(expected.values())
    for path in (P9_2A_CONSUMER,P9_2A_OI10):
        raw=p9_2a_old_source(path)
        assert blob_id(raw)==current[path][1]
        assert blob_id(raw) not in data
        data[blob_id(raw)]=raw
    return data


P9_2_SOURCE_PROBE = r"""
import hashlib
import importlib
import importlib.util
import json
from pathlib import Path
import sys
root=Path(sys.argv[1]).resolve()
assert sys.flags.isolated and sys.dont_write_bytecode
# Never run historical CPython 3.13 caches, including if this test is
# accidentally requested on an interpreter that could use them.
assert sys.implementation.cache_tag!="cpython-313"
assert importlib.util.MAGIC_NUMBER.hex()!="f30d0d0a"
sys.path.insert(0,str(root))
specs=[
 ("audit_engine.semantic_audit.ae02","audit_engine/semantic_audit/ae02/__init__.py"),
 ("audit_engine.semantic_audit.ae02.coverage","audit_engine/semantic_audit/ae02/coverage.py"),
 ("audit_engine.semantic_audit.ae02.delta","audit_engine/semantic_audit/ae02/delta.py"),
 ("audit_engine.semantic_audit.ae02.lifecycle","audit_engine/semantic_audit/ae02/lifecycle.py"),
 ("audit_engine.semantic_audit.ae02.snapshots","audit_engine/semantic_audit/ae02/snapshots.py"),
 ("core.citation_syntax","core/citation_syntax.py"),
 ("p92_citation_regressions","tests/test_citation_syntax_continuation.py"),
]
modules={}; origins={}
for name,path in specs:
    if name=="p92_citation_regressions":
        spec=importlib.util.spec_from_file_location(name,root/path)
        mod=importlib.util.module_from_spec(spec)
        sys.modules[name]=mod
        spec.loader.exec_module(mod)
    else:
        mod=importlib.import_module(name)
    assert Path(mod.__spec__.origin).resolve()==(root/path).resolve()
    assert Path(mod.__file__).resolve()==(root/path).resolve()
    cache=Path(mod.__cached__)
    assert cache==Path(importlib.util.cache_from_source(str(root/path)))
    assert not cache.exists() and cache.suffix==".pyc"
    b=(root/path).read_bytes()
    origins[path]={"module":name,"source_blob":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),
                   "cache_path":cache.relative_to(root).as_posix(),"current_cache_absent":True}
    modules[name]=mod
coverage=modules["audit_engine.semantic_audit.ae02.coverage"]
delta=modules["audit_engine.semantic_audit.ae02.delta"]
life=modules["audit_engine.semantic_audit.ae02.lifecycle"]
snap=modules["audit_engine.semantic_audit.ae02.snapshots"]
public=modules["audit_engine.semantic_audit.ae02"]
assert public.CoverageMatrix is coverage.CoverageMatrix and public.AuditDelta is delta.AuditDelta
assert public.AuditSnapshot is snap.AuditSnapshot and public.FindingLifecycleManager is life.FindingLifecycleManager
entry=coverage.CoverageEntry("fixture-rule",1,1,1,1,0,coverage.CoverageStatus.VERIFIED,())
matrix=coverage.CoverageMatrix().add(entry)
assert matrix.clean_claim_allowed()
try:matrix.add(entry)
except ValueError:pass
else:raise AssertionError("duplicate coverage rule accepted")
manager=life.FindingLifecycleManager()
assert manager.transition("fixture","observed","fixture-evidence",actor="fixture")== "observed"
assert manager.transition("fixture","verified","fixture-evidence",actor="fixture")=="verified"
try:manager.transition("fixture","resolved","fixture-evidence",actor="fixture")
except ValueError:pass
else:raise AssertionError("invalid lifecycle transition accepted")
try:delta.compare_snapshots({}, {})
except TypeError:pass
else:raise AssertionError("unverified delta input accepted")
try:snap.load_generation(root,"../malformed")
except ValueError:pass
else:raise AssertionError("malformed generation identifier accepted")
citation=modules["p92_citation_regressions"]
cases=sorted(n for n in vars(citation) if n.startswith("test_") and callable(getattr(citation,n)))
assert len(cases)==6
for name in cases:getattr(citation,name)()
print(json.dumps({"origins":origins,"python":sys.version.split()[0],"cache_tag":sys.implementation.cache_tag,
                  "coverage":matrix.to_dict(),"lifecycle":manager.history,"citation_cases":cases,
                  "refusals":["duplicate_coverage","invalid_lifecycle","unverified_delta","malformed_generation"],
                  "historical_bytecode_executed":False,"public_aliases_preserved":True},sort_keys=True))
"""


def test_p9_2_tracked_bytecode_hygiene_and_compatibility_retention(tmp_path,record_testsuite_property):
    """Remove only proven tracked cache artifacts; preserve historical evidence."""
    from collections import Counter
    m=p9_2_load_manifest()
    rows=tree_rows(); previous=p9_2_predecessor_rows(rows)
    current={p:(mode,oid) for p,mode,oid in rows}; prior={p:(mode,oid) for p,mode,oid in previous}
    assert len(rows)==EXPECTED_ENTRY_COUNT==3156 and len(previous)==3052
    assert set(prior)-set(current)==set(P9_2_REMOVED)
    assert set(current)-set(prior)==P9_2_ADDITIONS|P9_2A_ADDITIONS|P9_3_ADDITIONS|P10_0_ADDITIONS|P10_1_ADDITIONS|P10_1A_ADDITIONS|P10_1B_ADDITIONS|P10_1C_ADDITIONS|P10_1D_ADDITIONS|P10_1E_ADDITIONS|P10_1F_ADDITIONS|P10_1G_ADDITIONS|P10_2_ADDITIONS|P10_2A_ADDITIONS|P10_2B_ADDITIONS|P10_2C_ADDITIONS|P10_2D_ADDITIONS|P10_2E_ADDITIONS|P10_2F_ADDITIONS|P10_2G_ADDITIONS|P10_2H_ADDITIONS|P10_2H1_ADDITIONS|P10_2I4_ADDITIONS|P10_2J_ADDITIONS|P10_2K_ADDITIONS|P10_2K1_ADDITIONS|P10_2K2_ADDITIONS|P10_2L_ADDITIONS|P10_2L1_ADDITIONS|P10_2M_ADDITIONS|P10_3_ADDITIONS|P10_3A_ADDITIONS|P10_3B_ADDITIONS|P10_4A_ADDITIONS|P10_4B_ADDITIONS|P10_6_ADDITIONS|P10_7_ADDITIONS|P10_7A_ADDITIONS|P10_7A1_ADDITIONS|P10_7B_ADDITIONS|P10_7C_ADDITIONS|P10_7D_ADDITIONS|P10_7D1_ADDITIONS|P10_7E_ADDITIONS|P10_7F_ADDITIONS|P10_7G_ADDITIONS|P10_7H_ADDITIONS|P10_8_ADDITIONS|P10_ACCEPT_ADDITIONS|C09_1_ADDITIONS|C09_1A_ADDITIONS|C09_4_ADDITIONS|C09_5_ADDITIONS
    assert {p for p in set(current)&set(prior) if current[p]!=prior[p]}==set(P9_2_ORIGINALS)|set(P9_2A_ORIGINALS)|set(P9_3_ORIGINALS)|set(P10_0_ORIGINALS)|set(P10_2H1_SOURCES)|set(P10_2K_SOURCES)|set(P10_2K1_SOURCES)|set(P10_3A_SOURCES)|set(P10_4A_SOURCES)|set(P10_7D_SOURCES)
    assert not any(p.endswith(".pyc") or "/__pycache__/" in p for p in current)
    assert {p for p in current if p.endswith((".py",".pyi"))}=={p for p in prior if p.endswith((".py",".pyi"))}
    assert sum(p.endswith((".py",".pyi")) for p in current)==1471
    assert sum(p.startswith("tests/") and p.endswith(".py") and
               (Path(p).name.startswith("test_") or Path(p).name.endswith("_test.py")) for p in current)==510
    assert len([p for p in current if p.startswith(("audit_engine/","graph_engine/"))])==437
    assert len([p for p in current if p.startswith(("audit_engine/","graph_engine/")) and p.endswith(".py")])==393
    accepted=m["accepted_p9_1"]
    assert accepted["commit"]=="68fc8472de0f877f6446a1fc918c5bd9df34c7de" and accepted["tree"]==git_tree(previous)
    assert accepted["run"]==51956212684 and accepted["artifact"]==17915178573
    assert accepted["archive_independently_verified"] and accepted["targeted"]==3780 and accepted["independent"]==60
    assert accepted["steps"]==16 and accepted["properties"]==2998 and accepted["python"]=="3.11.18"
    assert not accepted["regression_requested"]
    pin=m["prior_manifest"]
    assert pin=={"path":P9_1_MANIFEST,"blob":P9_1_MANIFEST_BLOB}
    assert prior[pin["path"]]==current[pin["path"]]==("100644",pin["blob"])
    historical=p9_2_decode(m["accepted_census_receipt"],m["limits"]["blob_bytes"])
    assert hashlib.sha256(historical).hexdigest()==m["accepted_property_hashes"]["p9_1_stabilized_baseline_ownership_and_compatibility_census"]
    census=json.loads(historical)
    assert census["source"]==accepted["commit"] and census["current_tree"]==accepted["tree"]
    assert census["entry_count"]==3052 and census["source_imports_replayed"]==393 and census["ownership_paths"]==442
    assert census["formats"]=={"opaque_bytes":7,"utf8_text":3045} and len(census["reference_hits"])==575
    assert census["unique_blobs"]==2974 and census["unique_bytes"]==30936182
    assert m["qualification_status"]==census["qualification_status"] and m["residual_status"]==census["residual_status"]
    assert m["decision"]["OI10"]=="OPEN" and m["decision"]["authority"]=="HOLD"
    assert m["decision"]["P7_overall_exit"]=="NOT_ESTABLISHED"
    assert m["decision"]["seven_tracked_cache_removals_only"] and not any(v for k,v in m["decision"].items() if k.endswith("_authorized"))
    assert not m["decision"]["global_caller_closure"] and not m["decision"]["supervisor_implemented"]
    limits=m["limits"]
    assert limits=={"entries":20000,"blob_bytes":4194304,"total_bytes":134217728,"historical_transport_total_bytes":4194304}
    historic_data=p9_2_historical_bytes(rows,m)
    data=p9_1_read_objects(rows,{k:v for k,v in limits.items() if k!="historical_transport_total_bytes"})
    assert m["accepted_f1_statuses"]=={"excluded_unclassified_extension":49,"scanned":3003}
    assert len(m["accepted_f2c_opaque"])==13 and set(m["current_f2c_opaque"])==set(m["accepted_f2c_opaque"])-set(P9_2_REMOVED)
    assert len(m["current_f2c_opaque"])==6 and all(p.endswith(".bin") and current[p]==prior[p] for p in m["current_f2c_opaque"])
    for p,oid in m["review_source_pins"].items():
        assert current[p]==prior[p] and current[p][1]==oid==blob_id(data[oid])
    assert b"__pycache__/" in data[current[".gitignore"][1]].splitlines()
    assert b"*.py[cod]" in data[current[".gitignore"][1]].splitlines()

    caches=m["cache_candidates"]
    assert len(caches)==7 and {r["path"]:r["blob"] for r in caches}==P9_2_REMOVED
    expected_exacts=[h for h in census["reference_hits"] if any(".cpython-313.pyc" in k for k in h["signals"])]
    assert expected_exacts==m["exact_cache_reference_rows"] and len(expected_exacts)==2
    assert all(r["path"].startswith("docs/") and current[r["path"]]==prior[r["path"]] for r in expected_exacts)
    assert sum(r["path"].startswith("audit_engine/") for r in caches)==5
    for r in caches:
        assert r["path"] not in current and prior[r["path"]][1]==r["blob"]
        assert current[r["source_path"]]==prior[r["source_path"]] and current[r["source_path"]][1]==r["source_blob"]
        b=historic_data[r["blob"]]
        assert len(b)>=16 and b[:4].hex()=="f30d0d0a" and int.from_bytes(b[4:8],"little")==0
        assert blob_id(b)==r["blob"]
    for dist in m["accepted_distribution"].values():
        assert dist["candidates_absent"] and not dist["compiled_or_cache_members"]
    prior_manifest=json.loads((ROOT/P9_1_MANIFEST).read_bytes())
    assert m["retained_metadata"]==prior_manifest["legacy_metadata"]
    assert set(m["retained_compatibility"])==set(prior_manifest["compatibility_module_candidates"])
    for p,r in {**m["retained_metadata"],**m["retained_compatibility"]}.items():
        assert current[p]==prior[p] and current[p][1]==r["blob"]
    for p,r in m["retained_compatibility"].items():
        hits=[h for h in census["reference_hits"] if r["dotted_token"] in h["signals"]]
        assert len(hits)==r["literal_path_count"] and sum(h["signals"][r["dotted_token"]]["count"] for h in hits)==r["occurrences"]
        assert r["disposition"]=="retain_compatibility" and len(hits)>0

    # Current byte scan is independent from the exact predecessor receipt.
    # All unchanged paths must have identical literal-signal rows (including
    # zero-hit paths). Only explicit candidate changes can differ.
    old_hits={h["path"]:h for h in census["reference_hits"]}
    current_hits={}; formats=Counter()
    for path,mode,oid in rows:
        fmt,signals=p9_1_reference_signals(data[oid],census["reference_tokens"])
        formats[fmt]+=1
        if signals:current_hits[path]={"path":path,"blob":oid,"format":fmt,"signals":signals}
        if path in prior and prior[path]==current[path]:
            assert current_hits.get(path)==old_hits.get(path),path
    assert sum(formats.values())==len(rows) and formats=={"utf8_text":EXPECTED_ENTRY_COUNT}
    actual_exacts=[h for h in current_hits.values() if any(".cpython-313.pyc" in k for k in h["signals"])]
    # New exact-path signals must be qualification/history evidence, not
    # new runtime consumers. This gate itself pins the exact deletion paths.
    assert all(h["path"].startswith("docs/") or h["path"]==
               "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py" for h in actual_exacts)
    assert all(current_hits[h["path"]]==h for h in expected_exacts)

    # Build one isolated exact current checkout from Git objects, measuring
    # normal source imports in two fresh processes. No tracked files modified.
    isolated=tmp_path/"p92-isolated"; isolated.mkdir()
    for path,mode,oid in rows:
        dest=isolated/path; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data[oid])
    assert not list(isolated.rglob("*.pyc"))
    obs={}
    for variant in ("without_caches","with_historical_caches"):
        if variant=="with_historical_caches":
            for p,oid in P9_2_REMOVED.items():
                dest=isolated/p; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(historic_data[oid])
        actual={p.relative_to(isolated).as_posix() for p in isolated.rglob("*.pyc")}
        assert actual==(set(P9_2_REMOVED) if variant=="with_historical_caches" else set())
        proc=subprocess.run([sys.executable,"-I","-B","-c",P9_2_SOURCE_PROBE,str(isolated)],
                            cwd=tmp_path,capture_output=True,text=True,timeout=60,check=False)
        assert proc.returncode==0,proc.stdout+"\n"+proc.stderr
        obs[variant]=json.loads(proc.stdout)
        actual_after={p.relative_to(isolated).as_posix() for p in isolated.rglob("*.pyc")}
        assert actual_after==actual
        for p in actual_after:assert blob_id((isolated/p).read_bytes())==P9_2_REMOVED[p]
    assert obs["without_caches"]==obs["with_historical_caches"]
    result=obs["without_caches"]
    assert {p:r["source_blob"] for p,r in result["origins"].items()}=={r["source_path"]:r["source_blob"] for r in caches}
    assert result["public_aliases_preserved"] and not result["historical_bytecode_executed"]
    assert len(result["citation_cases"])==6 and len(result["refusals"])==4
    for bad in ([r for r in rows if r[0]!=P9_2_MANIFEST],
                rows+[["docs/audit-engine/undeclared_p92.md","100644","a"*40]],
                rows+[[next(iter(P9_2_REMOVED)),"100644",next(iter(P9_2_REMOVED.values()))]],
                [[p,mode,"a"*40 if p==P9_2_MANIFEST else oid] for p,mode,oid in rows],
                rows+[next(r for r in rows if r[0]==P9_2_MANIFEST)]):
        with pytest.raises(AssertionError):p9_2_predecessor_rows(bad)
    record=m["historical_transport"][next(iter(P9_2_REMOVED))]
    for bad in (dict(record,sha256="0"*64),dict(record,size_bytes=record["size_bytes"]-1)):
        with pytest.raises(AssertionError):p9_2_decode(bad,limits["blob_bytes"])
    record_testsuite_property("p9_2_tracked_bytecode_hygiene_and_compatibility_retention",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "accepted_p9_1_tree":P9_2_PREDECESSOR_TREE,"accepted_run":accepted["run"],
        "historical_census_sha256":hashlib.sha256(historical).hexdigest(),"entry_count":len(rows),
        "removed":P9_2_REMOVED,"removed_bytes":sum(len(historic_data[oid]) for oid in P9_2_REMOVED.values()),
        "retained_opaque_fixtures":m["current_f2c_opaque"],"historical_opaque_count":13,
        "retained_metadata":m["retained_metadata"],"retained_compatibility":m["retained_compatibility"],
        "formats":dict(formats),"reference_hit_paths":len(current_hits),"current_exact_cache_reference_rows":actual_exacts,
        "unchanged_reference_paths_checked":len(set(current)&set(prior))-len(set(P9_2_ORIGINALS)|set(P9_2A_ORIGINALS)|set(P9_3_ORIGINALS)|set(P10_0_ORIGINALS)|set(P10_2H1_SOURCES)|set(P10_2K_SOURCES)|set(P10_2K1_SOURCES)|set(P10_3A_SOURCES)|set(P10_4A_SOURCES)|set(P10_7D_SOURCES)),
        "source_probe":result,"with_without_exact_equality":True,"negative_tree_controls":5,
        "negative_transport_controls":2,"decision":m["decision"],"qualification_status":m["qualification_status"],
        "residual_status":m["residual_status"]},sort_keys=True))

def p9_2a_load_manifest():
    raw=(ROOT/P9_2A_MANIFEST).read_bytes()
    assert blob_id(raw)==P9_2A_MANIFEST_BLOB
    m=json.loads(raw)
    assert m["schema"]=="ae46/p9.2a/historical-consumer-and-evidence-reconciliation/v1"
    assert m["delta"]["originals"]==P9_2A_ORIGINALS and set(m["delta"]["additions"])==P9_2A_ADDITIONS
    assert m["delta"]["removed"]=={}
    assert m["prior_p9_2_manifest"]=={"path":P9_2_MANIFEST,"blob":P9_2_MANIFEST_BLOB}
    assert m["removed_cache_blobs"]==P9_2_REMOVED
    assert set(m["prior_test_source_transport"])=={P9_2A_CONSUMER,P9_2A_OI10}
    assert set(m["append_only_prefixes"])==set(P9_2A_ORIGINALS)-{P9_2A_CONSUMER,P9_2A_OI10,"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py"}
    assert sum(r["size_bytes"] for r in m["prior_test_source_transport"].values())<=2*1024*1024
    return m


def p9_2a_old_source(path):
    m=p9_2a_load_manifest()
    assert path in (P9_2A_CONSUMER,P9_2A_OI10)
    r=m["prior_test_source_transport"][path]
    raw=p9_2_decode(r,2*1024*1024)
    assert blob_id(raw)==P9_2A_ORIGINALS[path]
    return raw


def p9_2a_parent_doc(path,rows):
    m=p9_2a_load_manifest()
    r=m["append_only_prefixes"][path]
    current={p:oid for p,mode,oid in p9_3_predecessor_rows(rows)}
    raw=p9_3_parent_doc(path,rows)
    assert blob_id(raw)==current[path]
    n=r["size_bytes"]
    assert 0<n<len(raw) and n<=4*1024*1024
    prior=raw[:n]
    assert blob_id(prior)==r["blob"]==P9_2A_ORIGINALS[path]
    assert hashlib.sha256(prior).hexdigest()==r["sha256"]
    assert hashlib.sha256(raw[n:]).hexdigest()==r["append_sha256"]
    return prior


def p9_2a_check_consumer_opaque_rows(rows,statuses):
    m=p9_2a_load_manifest(); p92=p9_2_load_manifest()
    expected=m["opaque_fixture_blobs"]
    historical=set(p92["accepted_f2c_opaque"])
    assert historical==set(expected)|set(P9_2_REMOVED) and len(historical)==13
    assert set(expected).isdisjoint(P9_2_REMOVED) and len(expected)==6
    assert set(expected)==set(p92["current_f2c_opaque"])
    assert len(rows)==EXPECTED_ENTRY_COUNT
    assert statuses=={"excluded_opaque_format":6,"scanned":EXPECTED_ENTRY_COUNT-6}
    assert all(r["status"] in statuses for r in rows.values())
    assert sum(r["status"]=="scanned" for r in rows.values())==statuses["scanned"]
    assert {p:r["blob"] for p,r in rows.items() if r["status"]=="excluded_opaque_format"}==expected
    prior={p:oid for p,mode,oid in p9_2_predecessor_rows(tree_rows())}
    assert all(prior[p]==oid for p,oid in expected.items())
    assert set(P9_2_REMOVED).isdisjoint(rows)
    return expected


def p9_2a_cache_transport(historical,current,capsule):
    """Exclusive supplemental cache objects for one exact historical tree."""
    m=p9_2a_load_manifest()
    assert git_tree(historical)==m["historic_p7_tree"] and len(historical)==2581
    assert len(current)==len({p for p,mode,oid in current})==EXPECTED_ENTRY_COUNT
    history={p:(mode,oid) for p,mode,oid in historical}
    now={p:(mode,oid) for p,mode,oid in current}
    assert len(history)==len(historical)
    assert all(history.get(p)==("100644",oid) and p not in now for p,oid in P9_2_REMOVED.items())
    p92=p9_2_load_manifest(); cache={}
    for path,oid in P9_2_REMOVED.items():
        record=p92["historical_transport"][path]
        raw=p9_2_decode(record,p92["limits"]["blob_bytes"])
        assert blob_id(raw)==oid
        cache[oid]=raw
    assert len(cache)==7 and sum(map(len,cache.values()))==16825
    assert set(capsule).isdisjoint(cache)
    assert all(blob_id(raw)==oid for oid,raw in capsule.items())
    missing={oid for p,mode,oid in historical if now.get(p)!=(mode,oid)}
    assert missing==set(capsule)|set(cache)|set(p10_2h1_historical_objects(historical))
    return cache


def test_p9_2a_historical_consumer_and_evidence_reconciliation(record_testsuite_property):
    import test_oi10_p7_1a_constructor_census as census
    m=p9_2a_load_manifest(); rows=tree_rows()
    failed=p9_2a_predecessor_rows(rows)
    prior=p9_2_predecessor_rows(rows)
    assert len(p9_3_predecessor_rows(rows))==m["expected"]["leaves"]==3049 and len(rows)==EXPECTED_ENTRY_COUNT
    f=m["failed_p9_2"]
    assert (f["run"],f["outcome"],f["passed"],f["failed"],f["independent"],f["properties"])==(51960642211,"failed",3776,5,60,2597)
    assert f["tree"]==git_tree(failed)==P9_2A_FAILED_TREE and not f["catalog_published"]
    evidence=p9_2_decode(m["failed_run_successful_p9_2_property"],4*1024*1024)
    r=json.loads(evidence)
    assert r["source"]==f["commit"] and r["current_tree"]==f["tree"]
    assert r["removed"]==P9_2_REMOVED and r["removed_bytes"]==16825 and r["with_without_exact_equality"]
    assert not r["source_probe"]["historical_bytecode_executed"]
    assert len(r["source_probe"]["origins"])==7 and len(r["source_probe"]["citation_cases"])==6 and len(r["source_probe"]["refusals"])==4
    assert r["decision"]==m["decision"] and r["qualification_status"]==m["qualification_status"] and r["residual_status"]==m["residual_status"]
    data=p9_2_historical_bytes(rows,p9_2_load_manifest())
    old={p:oid for p,mode,oid in prior}
    for path in (P9_2A_CONSUMER,P9_2A_OI10):
        assert old[path]==P9_2A_ORIGINALS[path] and data[old[path]]==p9_2a_old_source(path)
    current={p:{"blob":oid,"status":"excluded_opaque_format" if p in m["opaque_fixture_blobs"] else "scanned"} for p,mode,oid in rows}
    counts={"excluded_opaque_format":6,"scanned":EXPECTED_ENTRY_COUNT-6}
    assert p9_2a_check_consumer_opaque_rows(current,counts)==m["opaque_fixture_blobs"]
    fixture=next(iter(m["opaque_fixture_blobs"])); plain=next(p for p in current if p not in m["opaque_fixture_blobs"])
    controls=0
    for bad,status in (({p:v for p,v in current.items() if p!=fixture},counts),
                       ({**current,fixture:{**current[fixture],"blob":"a"*40}},counts),
                       ({**current,fixture:{**current[fixture],"status":"scanned"},
                         plain:{**current[plain],"status":"excluded_opaque_format"}},counts),
                       (current,{"excluded_opaque_format":13,"scanned":3036})):
        with pytest.raises(AssertionError):p9_2a_check_consumer_opaque_rows(bad,status)
        controls+=1
    _,r2a=oi09_r2a_producer_rows(rows)
    historical=f2k6b2d2b_historical_rows(r2a)
    capsule_raw=(ROOT/census.P7_1D_31A_CAPSULE).read_bytes()
    assert hashlib.sha256(capsule_raw).hexdigest()==m["historic_p7_capsule_sha256"]==census.P7_1D_31A_CAPSULE_SHA256
    capsule=census.p7_1d_31a_decode(capsule_raw)
    cache=p9_2a_cache_transport(historical,rows,capsule)
    assert set(cache)==set(P9_2_REMOVED.values())
    oid=next(iter(capsule)); cache_oid=next(iter(cache))
    for bad in ({k:v for k,v in capsule.items() if k!=oid},
                {**capsule,oid:capsule[oid]+b"x"},
                {**capsule,cache_oid:cache[cache_oid]},
                {**capsule,blob_id(b"unexpected"):b"unexpected"}):
        with pytest.raises(AssertionError):p9_2a_cache_transport(historical,rows,bad)
        controls+=1
    with pytest.raises(AssertionError):p9_2a_cache_transport(historical,rows[:-1],capsule)
    controls+=1
    record_testsuite_property("p9_2a_historical_consumer_and_evidence_reconciliation",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "failed_p9_2":f,"failed_p9_2_successful_property_sha256":hashlib.sha256(evidence).hexdigest(),
        "reconstructed_p9_1_tree":git_tree(prior),"opaque_fixture_blobs":m["opaque_fixture_blobs"],
        "historical_opaque_count":13,"current_opaque_count":6,"historical_p7_tree":git_tree(historical),
        "original_capsule_sha256":m["historic_p7_capsule_sha256"],"original_capsule_blobs":sorted(capsule),
        "supplemental_cache_blobs":sorted(cache),"supplemental_cache_bytes":sum(map(len,cache.values())),
        "prior_test_source_blobs":{p:old[p] for p in (P9_2A_CONSUMER,P9_2A_OI10)},
        "negative_controls":controls,"decision":m["decision"],"qualification_status":m["qualification_status"],
        "residual_status":m["residual_status"]},sort_keys=True))

def p9_3_load_manifest():
    raw=(ROOT/P9_3_MANIFEST).read_bytes()
    assert blob_id(raw)==P9_3_MANIFEST_BLOB
    m=json.loads(raw)
    assert m["schema"]=="ae46/p9.3/final-structural-organization-assessment/v1"
    assert m["delta"]["originals"]==P9_3_ORIGINALS and set(m["delta"]["additions"])==P9_3_ADDITIONS
    assert m["delta"]["removed"]=={}
    assert m["prior_p9_2a_manifest"]=={"path":P9_2A_MANIFEST,"blob":P9_2A_MANIFEST_BLOB}
    assert m["prior_p9_1_manifest"]=={"path":P9_1_MANIFEST,"blob":P9_1_MANIFEST_BLOB}
    assert set(m["append_only_prefixes"])==set(P9_3_ORIGINALS)-{"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py"}
    assert m["gates"]==P9_3_GATES
    return m


def p9_3_parent_doc(path,rows):
    record=p9_3_load_manifest()["append_only_prefixes"][path]
    raw=p10_0_parent_doc(path,rows)
    assert blob_id(raw)=={p:oid for p,mode,oid in p10_0_predecessor_rows(rows)}[path]
    n=record["size_bytes"]
    assert 0<n<len(raw) and n<=4*1024*1024
    old=raw[:n]
    assert blob_id(old)==record["blob"]==P9_3_ORIGINALS[path]
    assert hashlib.sha256(old).hexdigest()==record["sha256"]
    assert hashlib.sha256(raw[n:]).hexdigest()==record["append_sha256"]
    return old


def p9_3_disposition(gates,qualification,residual,other,p7_exit,authority):
    if (type(gates) is not dict or set(gates)!=set(P9_3_GATES) or
        any(type(v) is not bool for v in gates.values()) or not all(gates.values())):
        return "HOLD"
    if (type(qualification) is not dict or type(residual) is not dict or
        type(other) is not list or any(type(v) is not str for v in other) or
        qualification!={**{f"Q{i:02d}":"OPEN" for i in range(1,10)},"Q10":"OPEN_DEFERRED"} or
        residual!={f"R{i}":"OPEN" for i in range(1,14)} or
        set(other)!={"ITERABLE-CONTRACT","live_graph_tool","live_SNAP",
            "unresolved_import_binding_and_dynamic_dispatch","native_worker_and_descendant_cleanup",
            "computational_480_600","Node_infrastructure"} or len(other)!=7 or
        p7_exit!="NOT_ESTABLISHED" or authority!="HOLD"):
        return "HOLD"
    return "ELIGIBLE_BOUNDED_STRUCTURAL_ACCEPTANCE_AFTER_CI"


def p9_3_engine_inventory(rows,previous,original):
    current={p:(mode,oid) for p,mode,oid in rows};prior={p:(mode,oid) for p,mode,oid in previous}
    assert len(current)==len(rows) and len(prior)==len(previous)
    retained=[r for r in original if r["kind"]!="tracked_cache"]
    selected={p for p in current if p.startswith(("audit_engine/","graph_engine/"))}
    assert len(selected)==len(retained)==437 and set(r["path"] for r in retained)==selected
    for r in retained:
        p=r["path"]
        assert current[p]==prior[p]==("100644",r["blob"])
        assert r["owner"]==p.split("/")[0]
    assert sum(r["kind"]=="python" for r in retained)==393
    return retained


def test_p9_3_final_structural_organization_assessment(record_testsuite_property):
    from collections import Counter
    from itertools import product
    m=p9_3_load_manifest();rows=tree_rows();previous=p9_3_predecessor_rows(rows)
    current={p:(mode,oid) for p,mode,oid in rows};prior={p:(mode,oid) for p,mode,oid in previous}
    assert len(rows)==EXPECTED_ENTRY_COUNT==3156 and len(p10_0_predecessor_rows(rows))==m["expected"]["leaves"]==3051
    assert set(current)-set(prior)==P9_3_ADDITIONS|P10_0_ADDITIONS|P10_1_ADDITIONS|P10_1A_ADDITIONS|P10_1B_ADDITIONS|P10_1C_ADDITIONS|P10_1D_ADDITIONS|P10_1E_ADDITIONS|P10_1F_ADDITIONS|P10_1G_ADDITIONS|P10_2_ADDITIONS|P10_2A_ADDITIONS|P10_2B_ADDITIONS|P10_2C_ADDITIONS|P10_2D_ADDITIONS|P10_2E_ADDITIONS|P10_2F_ADDITIONS|P10_2G_ADDITIONS|P10_2H_ADDITIONS|P10_2H1_ADDITIONS|P10_2I4_ADDITIONS|P10_2J_ADDITIONS|P10_2K_ADDITIONS|P10_2K1_ADDITIONS|P10_2K2_ADDITIONS|P10_2L_ADDITIONS|P10_2L1_ADDITIONS|P10_2M_ADDITIONS|P10_3_ADDITIONS|P10_3A_ADDITIONS|P10_3B_ADDITIONS|P10_4A_ADDITIONS|P10_4B_ADDITIONS|P10_6_ADDITIONS|P10_7_ADDITIONS|P10_7A_ADDITIONS|P10_7A1_ADDITIONS|P10_7B_ADDITIONS|P10_7C_ADDITIONS|P10_7D_ADDITIONS|P10_7D1_ADDITIONS|P10_7E_ADDITIONS|P10_7F_ADDITIONS|P10_7G_ADDITIONS|P10_7H_ADDITIONS|P10_8_ADDITIONS|P10_ACCEPT_ADDITIONS|C09_1_ADDITIONS|C09_1A_ADDITIONS|C09_4_ADDITIONS|C09_5_ADDITIONS and set(prior)<=set(current)
    assert {p for p in prior if prior[p]!=current[p]}==set(P9_3_ORIGINALS)|set(P10_0_ORIGINALS)|set(P10_2H1_SOURCES)|set(P10_2K_SOURCES)|set(P10_2K1_SOURCES)|set(P10_3A_SOURCES)|set(P10_4A_SOURCES)|set(P10_7D_SOURCES)
    assert all(p.startswith("docs/") or p=="tests/structural_organization/test_f2b6_cumulative_extraction_gate.py" for p in P9_3_ORIGINALS)
    for p in m["append_only_prefixes"]:assert blob_id(p9_3_parent_doc(p,rows))==prior[p][1]
    a=m["accepted_p9_2a"]
    assert a["commit"]=="301c0668b43fb4b00051ab04ce367b25bb4ad89a" and a["tree"]==git_tree(previous)
    assert (a["run"],a["artifact"],a["status"],a["targeted"],a["independent"],a["steps"],a["properties"],a["leaves"])==(51963806548,17918143173,"passed",3782,60,16,3001,3049)
    assert a["regression"]=="not_run" and a["python"]=="3.11.18"
    for p in (P9_2A_MANIFEST,P9_1_MANIFEST):
        assert current[p]==prior[p] and blob_id((ROOT/p).read_bytes())==prior[p][1]
    assert sum(p.endswith((".py",".pyi")) for p in current)==1471
    assert sum(p.startswith("tests/") and p.endswith(".py") and (Path(p).name.startswith("test_") or Path(p).name.endswith("_test.py")) for p in current)==510
    assert not any(p.endswith(".pyc") or "/__pycache__/" in p for p in current)

    # Evidence is tied to the accepted source and is not reported as a native
    # rerun or current successor receipt. Existing suite tests execute separately.
    values={k:p9_2_decode(v,4*1024*1024) for k,v in m["accepted_receipts"].items()}
    assert sum(map(len,values.values()))<=4*1024*1024
    proof={k:json.loads(v) for k,v in values.items()}
    p92=proof["p9_2_tracked_bytecode_hygiene_and_compatibility_retention"]
    p92a=proof["p9_2a_historical_consumer_and_evidence_reconciliation"]
    for r in (p92,p92a):
        assert r["source"]==a["commit"] and r["current_tree"]==a["tree"]
        assert r["qualification_status"]==m["qualification_status"] and r["residual_status"]==m["residual_status"]
    assert p92["entry_count"]==3049 and p92["removed"]==P9_2_REMOVED==m["removed"] and p92["removed_bytes"]==16825
    assert p92["with_without_exact_equality"] and not p92["source_probe"]["historical_bytecode_executed"]
    assert len(p92["source_probe"]["origins"])==7 and len(p92["source_probe"]["citation_cases"])==6 and len(p92["source_probe"]["refusals"])==4
    assert p92a["negative_controls"]==9 and p92a["current_opaque_count"]==6 and p92a["historical_opaque_count"]==13
    historical=proof["oi10_p7_1d_31_original_summary"]["runtime_observation"]["contexts"]["historical"]
    assert historical["tree"]==p92a["historical_p7_tree"] and historical["tracked_leaves"]==2581
    assert historical["capsule_sha256"]==p92a["original_capsule_sha256"] and historical["restored_blobs"]==p92a["original_capsule_blobs"] and len(historical["restored_blobs"])==17
    assert set(p92a["supplemental_cache_blobs"])==set(P9_2_REMOVED.values()) and p92a["supplemental_cache_bytes"]==16825
    assert m["historical_p9_1_receipt_sha256"]==p9_2_load_manifest()["accepted_property_hashes"]["p9_1_stabilized_baseline_ownership_and_compatibility_census"]
    for domain,receipt in m["consumer_censuses"].items():
        assert receipt["source"]==a["commit"] and receipt["tree"]==a["tree"]
        assert receipt["statuses"]=={"excluded_opaque_format":6,"scanned":3043}
        assert receipt["ast_statuses"]=={"parsed":1471} and set(receipt["opaque"])==set(m["retained_opaque_fixtures"])
    assert set(m["consumer_censuses"])=={"query","identity","witness","binding"}

    original=json.loads((ROOT/P9_1_MANIFEST).read_bytes())
    accepted_rows=p10_2h1_predecessor_rows(rows)
    retained=p9_3_engine_inventory(accepted_rows,previous,original["ownership_inventory"])
    assert hashlib.sha256(json.dumps(retained,sort_keys=True).encode()).hexdigest()==m["engine_inventory_sha256"]
    assert dict(Counter(r["owner"] for r in retained))==m["engine_owner_counts"]=={"audit_engine":420,"graph_engine":17}
    assert {o:dict(Counter(r["kind"] for r in retained if r["owner"]==o)) for o in m["engine_owner_counts"]}==m["engine_kind_counts"]
    assert dict(Counter(r["role_candidate"] for r in retained))==m["engine_role_counts"] and original["role_labels_provisional"]
    selected={v["path"] for v in retained}
    engine_rows=[r for r in accepted_rows if r[0] in selected]
    data=p9_1_read_objects(engine_rows,original["scan_limits"],p10_2h1_production())
    imports={}
    for r in retained:
        assert blob_id(data[r["blob"]])==r["blob"]
        if r["kind"]=="python":
            imports[r["path"]]=p9_1_imports(data[r["blob"]],r["path"])
            assert imports[r["path"]]==r["imports"]
    direct=sorted(p for p,ii in imports.items() if p.startswith("audit_engine/") and any(i.split(".")[0]=="graph_engine" for i in ii))
    roots=sorted({i.split(".")[0] for p,ii in imports.items() if p.startswith("graph_engine/") for i in ii})
    assert len(imports)==393 and direct==m["direct_audit_importers"] and len(direct)==11
    assert roots==m["graph_import_roots"] and "audit_engine" not in roots
    public=proof["p8_1_actual_public_consumer_calls"]
    observed=public["eight_candidate_modules_reached"]
    assert observed==m["observed_audit_consumer_modules"] and len(observed)==8 and set(observed)<=set(direct)
    assert sorted(set(direct)-set(observed))==m["lexical_not_observed_as_direct_caller"] and len(set(direct)-set(observed))==3
    assert set(public["routes"])=={"reference","networkx","scipy"}
    closure=proof["p8_4_bounded_consolidation_and_metadata_isolation"]
    assert closure["source"]==a["commit"] and closure["with_without_exact_equality"] and closure["routes"]==m["public_routes"]
    assert closure["asset_free_result"]["directed_topologies"]==512 and closure["asset_free_result"]["independent_root_walks"]==1536
    assert not closure["global_reference_absence_claim"] and not closure["native_execution_rerun_claimed"] and not closure["production_activation"]
    assert closure["native_receipts"]==m["native_receipts"]
    assert set(m["native_receipts"])=={"igraph","graph-tool","snap-worker"}
    for route,n in m["native_receipts"].items():
        assert n["native_credit"] and n["source"]!=a["commit"] and n["run"]!=a["run"]
        assert n["tests"]==(21 if route=="snap-worker" else 20)
        if route=="snap-worker":assert not n["in_process_snap_claim"] and not n["native_scc_claim"]

    assert p92["retained_compatibility"]==m["retained_compatibility"] and p92["retained_metadata"]==m["retained_metadata"]
    assert len(m["retained_compatibility"])==4 and len(m["retained_metadata"])==2 and len(m["retained_opaque_fixtures"])==6
    for p,r in {**m["retained_compatibility"],**m["retained_metadata"]}.items():
        assert current[p]==prior[p]==("100644",r["blob"])
    for p,oid in m["retained_opaque_fixtures"].items():assert current[p]==prior[p]==("100644",oid)
    packaging=proof["f1_distribution_baseline"]
    assert packaging["commit"]==a["commit"] and packaging["wheel_member_difference"]=={"direct_only":[],"rebuilt_only":[]}
    for k,n in (("sdist",692),("direct_wheel",618),("sdist_rebuilt_wheel",618)):
        members=packaging[k]["members"]
        assert len(members)==len(set(members))==n and not packaging[k]["compiled_or_cache_members"]
        assert all(not any(x==p or x.endswith("/"+p) for x in members) for p in (*m["retained_metadata"],*P9_2_REMOVED))
    for k in ("direct_install","sdist_rebuilt_install"):
        for order in ("old-first","new-first"):assert packaging[k][order]["legacy_imports"]=="passed"

    p7=proof["oi10_p7_consolidation_closures"]
    p7entry=proof["oi10_p7_consolidation_p8_entry"]
    assert p7["qualification_status"]==m["qualification_status"] and p7["residual_status"]==m["residual_status"]
    assert p7["closures"]==m["p7_closures"] and p7["other_residuals"]==m["other_residuals"]
    assert p7entry["requirements"]==m["p7_requirements"] and m["p7_requirements"]["P7_ALL_REWORKED_FUNCTIONS"]=="NOT_ESTABLISHED"
    assert p7entry["decision"]["P7_overall_exit"]=="NOT_ESTABLISHED"
    d=m["decision"]
    assert d["P8"]=="CLOSED_BOUNDED_QUALIFIED" and d["P9"]=="BOUNDED_STRUCTURAL_ACCEPTANCE_CANDIDATE_CI_PENDING"
    assert d["P9_unrestricted"]==d["P7_overall_exit"]=="NOT_ESTABLISHED" and d["OI10"]=="OPEN" and d["authority"]=="HOLD"
    assert not any(v for k,v in d.items() if k.endswith("_authorized")) and not d["global_caller_closure"] and not d["supervisor_implemented"] and not d["full_regression_qualified"]
    args=(m["qualification_status"],m["residual_status"],m["other_residuals"],d["P7_overall_exit"],d["authority"])
    results=Counter(p9_3_disposition(dict(zip(P9_3_GATES,bits)),*args) for bits in product((False,True),repeat=len(P9_3_GATES)))
    assert results=={"HOLD":63,"ELIGIBLE_BOUNDED_STRUCTURAL_ACCEPTANCE_AFTER_CI":1}
    good={k:True for k in P9_3_GATES}
    for bad in ({k:v for k,v in good.items() if k!=P9_3_GATES[0]},
                {**good,"unknown":True},{**good,P9_3_GATES[0]:1}):
        assert p9_3_disposition(bad,*args)=="HOLD"
    assert p9_3_disposition(good,{**args[0],"Q01":"CLOSED"},*args[1:])=="HOLD"
    assert p9_3_disposition(good,args[0],{**args[1],"R1":"CLOSED"},*args[2:])=="HOLD"
    assert p9_3_disposition(good,*args[:2],args[2][:-1],*args[3:])=="HOLD"
    assert p9_3_disposition(good,*args[:2],None,*args[3:])=="HOLD"
    assert p9_3_disposition(good,*args[:3],"MET",args[4])=="HOLD"
    assert p9_3_disposition(good,*args[:4],"APPROVED")=="HOLD"
    for bad in ([r for r in rows if r[0]!=P9_3_MANIFEST],rows+[["docs/undeclared.md","100644","a"*40]],
                [[p,mode,"a"*40 if p==P9_3_MANIFEST else oid] for p,mode,oid in rows],rows+[next(r for r in rows if r[0]==P9_3_MANIFEST)]):
        with pytest.raises(AssertionError):p9_3_predecessor_rows(bad)
    engine_path=retained[0]["path"]
    for bad in ([r for r in accepted_rows if r[0]!=engine_path],accepted_rows+[["graph_engine/undeclared.py","100644","a"*40]],
                [[p,mode,"a"*40 if p==engine_path else oid] for p,mode,oid in accepted_rows]):
        with pytest.raises(AssertionError):p9_3_engine_inventory(bad,previous,original["ownership_inventory"])
    record_testsuite_property("p9_3_final_structural_organization_assessment",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),"accepted_p9_2a":a,
        "accepted_receipt_sha256":{k:hashlib.sha256(v).hexdigest() for k,v in values.items()},
        "engine_inventory_sha256":m["engine_inventory_sha256"],"engine_paths":len(retained),"engine_python":len(imports),
        "engine_owner_counts":m["engine_owner_counts"],"role_labels_provisional":True,"direct_audit_importers":direct,
        "observed_audit_consumer_modules":observed,"lexical_not_observed_as_direct_caller":m["lexical_not_observed_as_direct_caller"],
        "graph_import_roots":roots,"public_routes":m["public_routes"],"native_receipts":m["native_receipts"],
        "compatibility_retained":sorted(m["retained_compatibility"]),"metadata_retained":sorted(m["retained_metadata"]),"opaque_retained":sorted(m["retained_opaque_fixtures"]),
        "outcomes":dict(results),"negative_gate_controls":9,"negative_tree_controls":4,"negative_inventory_controls":3,
        "disposition":p9_3_disposition(good,*args),"decision":d,"qualification_status":m["qualification_status"],"residual_status":m["residual_status"],
        "other_residuals":m["other_residuals"],"p7_requirements":m["p7_requirements"]},sort_keys=True))

def p10_0_load_manifest():
    raw=(ROOT/P10_0_MANIFEST).read_bytes()
    assert blob_id(raw)==P10_0_MANIFEST_BLOB
    m=json.loads(raw)
    assert m["schema"]=="ae46/p10.0/p9-acceptance-and-residual-migration-qualification-entry/v1"
    assert m["delta"]["originals"]==P10_0_ORIGINALS and set(m["delta"]["additions"])==P10_0_ADDITIONS and m["delta"]["removed"]=={}
    assert m["prior_p9_3_manifest"]=={"path":P9_3_MANIFEST,"blob":P9_3_MANIFEST_BLOB}
    assert set(m["append_only_prefixes"])==set(P10_0_ORIGINALS)-{"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py"}
    return m


def p10_0_parent_doc(path,rows):
    record=p10_0_load_manifest()["append_only_prefixes"][path]
    raw=p10_1_parent_doc(path,rows)
    assert blob_id(raw)=={p:oid for p,mode,oid in p10_1_predecessor_rows(rows)}[path]
    n=record["size_bytes"]
    assert 0<n<len(raw) and n<=4*1024*1024
    old=raw[:n]
    assert blob_id(old)==record["blob"]==P10_0_ORIGINALS[path]
    assert hashlib.sha256(old).hexdigest()==record["sha256"]
    assert hashlib.sha256(raw[n:]).hexdigest()==record["append_sha256"]
    return old


def p10_0_verify_obligations(m,f,e,c):
    assert m["qualifications"]==e["qualification"] and len(m["qualifications"])==10
    assert {q:v["status"] for q,v in m["qualifications"].items()}==f["qualification_status"]==c["qualification_status"]
    assert f["qualification_status"]=={**{f"Q{i:02d}":"OPEN" for i in range(1,10)},"Q10":"OPEN_DEFERRED"}
    assert m["residuals"]==f["residuals"] and len(m["residuals"])==13
    assert {r:v["status"] for r,v in m["residuals"].items()}==c["residual_status"]=={f"R{i}":"OPEN" for i in range(1,14)}
    assert m["other_residuals"]==f["other_residuals"]==c["other_residuals"] and len(m["other_residuals"])==7
    forward={(q,r) for q,rs in f["historical_q_to_r"].items() for r in rs}
    reverse={(q,r) for r,qs in f["historical_r_to_q"].items() for q in qs}
    assert len(forward)==56 and len(reverse)==57 and forward<=reverse and reverse-forward=={("Q03","R3")}
    assert m["asymmetries"]==f["asymmetries"]==[{"qualification":"Q03","residual":"R3","source_direction":"reverse_only","disposition":"retain_union_link_without_modifying_history"}]
    assert m["reconciled_q_to_r"]==f["reconciled_q_to_r"]
    union=forward|reverse
    assert union=={(q,r) for q,rs in m["reconciled_q_to_r"].items() for r in rs}
    assert m["contract_families"]==f["contract_families"] and len(m["contract_families"])==9
    assert len(f["behavioral_rows"])==37 and {r["property"] for r in f["behavioral_rows"]}==set(e["entries"])
    assert all(r["commitment"]==e["entries"][r["property"]] for r in f["behavioral_rows"])
    assert set(m["contract_dispositions"])==set(f["contract_families"])
    for k,row in m["contract_dispositions"].items():
        family=f["contract_families"][k]
        assert family["status"]=="PROPOSED_NOT_IMPLEMENTED" and row["activation"]=="HOLD"
        assert row["qualifications"]==family["qualifications"]
        assert row["related_residuals"]==sorted({r for q in row["qualifications"] for r in m["reconciled_q_to_r"][q]},key=lambda x:int(x[1:]))
        assert row["remaining_qualification"] and row["bounded_evidence"] and row["lane"]
    assert {k for k,row in m["contract_dispositions"].items() if row["lane"]=="P10.1"}=={"C01","C02"}
    assert m["next"]["contracts"]==["C01","C02"] and m["next"]["id"]=="P10.1"
    assert m["next"]["primary_qualifications"]==["Q01","Q02","Q03","Q09"] and m["next"]["direct_residual_focus"]==["R2","R3","R6"]
    assert m["next"]["no_activation"] is True and len(m["next"]["checks"])==6
    d=m["decision"]
    assert d["P9"]=="CLOSED_BOUNDED_STRUCTURAL_ACCEPTANCE" and d["P9_unrestricted"]==d["P7_overall_exit"]=="NOT_ESTABLISHED"
    assert d["P8"]=="CLOSED_BOUNDED_QUALIFIED" and d["OI10"]=="OPEN" and d["authority"]=="HOLD"
    assert d["P10"]=="RESIDUAL_MIGRATION_QUALIFICATION_ENTRY_CI_PENDING"
    assert all(v is False for k,v in d.items() if k.endswith("_authorized"))
    assert d["global_caller_closure"] is d["supervisor_implemented"] is d["full_regression_qualified"] is False
    return len(union)


def p10_0_seam_calls(raw):
    t=ast.parse(raw)
    imports=[n for n in ast.walk(t) if isinstance(n,ast.ImportFrom) and n.module=="graph_engine.model" and n.level==0]
    assert any(a.name=="snapshot_integrity" and a.asname=="_snapshot_integrity" for n in imports for a in n.names)
    assert not any(a.name=="versioned_snapshot" for n in imports for a in n.names)
    calls=sorted([[n.func.attr,n.lineno,n.col_offset] for n in ast.walk(t) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=="_snapshot_integrity"])
    assert {v[0] for v in calls}=={"plain_payload","capture_witness","matches_witness"}
    return calls


def test_p10_0_residual_migration_qualification_entry(record_testsuite_property):
    from copy import deepcopy
    m=p10_0_load_manifest();rows=tree_rows();previous=p10_0_predecessor_rows(rows)
    current={p:(mode,oid) for p,mode,oid in rows};prior={p:(mode,oid) for p,mode,oid in previous}
    assert len(rows)==EXPECTED_ENTRY_COUNT==3156 and len(p10_1_predecessor_rows(rows))==m["expected"]["leaves"]==3053
    assert set(current)-set(prior)==P10_0_ADDITIONS|P10_1_ADDITIONS|P10_1A_ADDITIONS|P10_1B_ADDITIONS|P10_1C_ADDITIONS|P10_1D_ADDITIONS|P10_1E_ADDITIONS|P10_1F_ADDITIONS|P10_1G_ADDITIONS|P10_2_ADDITIONS|P10_2A_ADDITIONS|P10_2B_ADDITIONS|P10_2C_ADDITIONS|P10_2D_ADDITIONS|P10_2E_ADDITIONS|P10_2F_ADDITIONS|P10_2G_ADDITIONS|P10_2H_ADDITIONS|P10_2H1_ADDITIONS|P10_2I4_ADDITIONS|P10_2J_ADDITIONS|P10_2K_ADDITIONS|P10_2K1_ADDITIONS|P10_2K2_ADDITIONS|P10_2L_ADDITIONS|P10_2L1_ADDITIONS|P10_2M_ADDITIONS|P10_3_ADDITIONS|P10_3A_ADDITIONS|P10_3B_ADDITIONS|P10_4A_ADDITIONS|P10_4B_ADDITIONS|P10_6_ADDITIONS|P10_7_ADDITIONS|P10_7A_ADDITIONS|P10_7A1_ADDITIONS|P10_7B_ADDITIONS|P10_7C_ADDITIONS|P10_7D_ADDITIONS|P10_7D1_ADDITIONS|P10_7E_ADDITIONS|P10_7F_ADDITIONS|P10_7G_ADDITIONS|P10_7H_ADDITIONS|P10_8_ADDITIONS|P10_ACCEPT_ADDITIONS|C09_1_ADDITIONS|C09_1A_ADDITIONS|C09_4_ADDITIONS|C09_5_ADDITIONS and set(prior)<=set(current)
    assert {p for p in prior if prior[p]!=current[p]}==set(P10_0_ORIGINALS)|set(P10_2H1_SOURCES)|set(P10_2K_SOURCES)|set(P10_2K1_SOURCES)|set(P10_3A_SOURCES)|set(P10_4A_SOURCES)|set(P10_7D_SOURCES)
    for p in m["append_only_prefixes"]:assert blob_id(p10_0_parent_doc(p,rows))==prior[p][1]
    a=m["accepted_p9_3"]
    assert a["commit"]=="cec676a9b7e41352cb4021a4e89407a39da92db4" and a["tree"]==git_tree(previous)
    assert (a["run"],a["artifact"],a["status"],a["targeted"],a["independent"],a["steps"],a["properties"],a["leaves"])==(51979738952,17924294362,"passed",3783,60,16,3002,3051)
    assert a["regression"]=="not_run"
    values={k:p9_2_decode(v,4*1024*1024) for k,v in m["accepted_receipts"].items()}
    assert sum(map(len,values.values()))<=4*1024*1024
    proof={k:json.loads(v) for k,v in values.items()}
    closure=proof["p9_3_final_structural_organization_assessment"]
    assert closure["source"]==a["commit"] and closure["current_tree"]==a["tree"]
    assert closure["disposition"]=="ELIGIBLE_BOUNDED_STRUCTURAL_ACCEPTANCE_AFTER_CI"
    assert closure["outcomes"]=={"ELIGIBLE_BOUNDED_STRUCTURAL_ACCEPTANCE_AFTER_CI":1,"HOLD":63}
    assert closure["engine_paths"]==437 and closure["engine_python"]==393
    assert len(closure["direct_audit_importers"])==11 and len(closure["observed_audit_consumer_modules"])==8
    prior_m=p9_3_load_manifest()
    assert closure["accepted_receipt_sha256"]=={k:v["sha256"] for k,v in prior_m["accepted_receipts"].items()}
    assert closure["qualification_status"]=={q:v["status"] for q,v in m["qualifications"].items()}
    assert closure["residual_status"]=={r:v["status"] for r,v in m["residuals"].items()}
    assert closure["other_residuals"]==m["other_residuals"]
    historical={}
    for path,pin in m["historical_manifests"].items():
        raw=(ROOT/path).read_bytes()
        assert current[path]==prior[path]==("100644",pin["blob"]) and blob_id(raw)==pin["blob"]
        assert hashlib.sha256(raw).hexdigest()==pin["sha256"]
        j=json.loads(raw);historical[j["schema"]]=j
    assert len(historical)==3
    f=historical["ae46/p7.1f.2/contract-residual-crosswalk/v1"]
    e=historical["ae46/p7.1e.13/bounded-closure-index/v1"]
    c=historical["ae46/p7/consolidation-and-p8-entry/v1"]
    assert p10_0_verify_obligations(m,f,e,c)==57
    reconciliation=proof["oi10_p7_1f_2_contract_reconciliation"]
    assert reconciliation["actual_behavioral_replay"] and reconciliation["behavioral_properties"]==37 and reconciliation["contract_families"]==9
    pilot_receipt=proof["oi10_p7_3_4_semantics_replay"]["stable_semantics"]
    assert pilot_receipt["explicit_import_only"] and not pilot_receipt["source_stability_inferred"]
    future=proof["oi10_p7_3_4_future_route"]
    assert future["consumer"]==m["next"]["consumer"] and not future["publication_or_activation_authorized"] and not future["runtime_route_implemented"]
    detached=proof["oi10_p7_4_4_disposition_boundary"]
    assert detached["disposition"]["retained_route"]=="TEST_ONLY_EXPLICIT_DETACHED_REVIEW"
    assert detached["disposition"]["currentness_claim"]=="OBSERVATIONAL_PRE_POST_NOT_ATOMIC_PUBLICATION"
    assert detached["disposition"]["occurrence_claim"]=="DERIVED_CORRESPONDENCE_NOT_KERNEL_ATTESTATION"
    assert proof["oi10_p7_consolidation_p8_entry"]["decision"]["P7_overall_exit"]=="NOT_ESTABLISHED"

    seam=m["current_seam"]
    original=json.loads((ROOT/P9_1_MANIFEST).read_bytes())
    inventory=[r for r in original["ownership_inventory"] if r["kind"]=="python"]
    assert len(inventory)==seam["engine_python"]==393
    # P9.3 separately replays all source imports; the targeted seam resolves
    # the package-level from-import bindings not distinguished by that inventory.
    assert sorted(r["path"] for r in inventory if any(i in ("graph_engine","graph_engine.model") for i in r["imports"]))==sorted(seam["package_import_candidates"])
    assert not any("graph_engine.model.versioned_snapshot" in i for r in inventory for i in r["imports"])
    assert seam["production_pilot_direct_imports"]==[]
    assert len(seam["source_pins"])==10
    data={}
    for p,oid in seam["source_pins"].items():
        raw=p10_2k_prior(p)
        assert blob_id(raw)==oid and prior[p]==("100644",oid)
        assert current[p]==("100644",p10_2k_manifest()["after"].get(p,oid))
        data[p]=raw
    calls={p:p10_0_seam_calls(data[p]) for p in seam["package_import_candidates"]}
    assert calls==seam["snapshot_integrity_calls"] and len(calls)==3
    assert set(calls)<=set(closure["observed_audit_consumer_modules"])
    assert hashlib.sha256(data[seam["pilot"]]).hexdigest()==pilot_receipt["module_sha256"]
    t=ast.parse(data[seam["pilot"]]);classes={n.name:sorted(v.name for v in n.body if isinstance(v,ast.FunctionDef) and not v.name.startswith("_")) for n in t.body if isinstance(n,ast.ClassDef) and n.name in {"SnapshotRegistry","SnapshotOwner","VersionedSnapshot","SnapshotVersion"}}
    assert classes==seam["pilot_classes"]=={"SnapshotVersion":[],"VersionedSnapshot":["occurrences"],"SnapshotOwner":["capture","checkout","commit"],"SnapshotRegistry":["open"]}
    for p in ("graph_engine/__init__.py","graph_engine/model/__init__.py"):
        assert not any(isinstance(n,(ast.Import,ast.ImportFrom)) and any("versioned_snapshot" in a.name for a in n.names) for n in ast.walk(ast.parse(data[p])))
    service=ast.parse(data[seam["service"]])
    analyze=next(n for n in ast.walk(service) if isinstance(n,ast.FunctionDef) and n.name=="analyze")
    assert len(analyze.body)==1 and ast.unparse(analyze.body[0])=="return self.engine.execute(query)"
    walk=next(n for n in ast.walk(ast.parse(data[seam["traversal"]])) if isinstance(n,ast.FunctionDef) and n.name=="walk")
    assert [a.arg for a in walk.args.args]==["self","start_node"]
    assert [a.arg for a in walk.args.kwonlyargs]==["direction","relation_types","max_depth","max_visited_nodes","max_steps"]

    controls=(lambda x:x["qualifications"].pop("Q01"),lambda x:x["qualifications"]["Q10"].update(status="CLOSED"),
              lambda x:x["residuals"].pop("R3"),lambda x:x["residuals"]["R1"].update(proposed_owner="audit_engine"),
              lambda x:x["reconciled_q_to_r"]["Q03"].remove("R3"),lambda x:x["contract_dispositions"]["C01"].update(activation="APPROVED"),
              lambda x:x["contract_dispositions"]["C03"].update(lane="P10.1"),lambda x:x["decision"].update(consumer_activation_authorized=True),
              lambda x:x["next"].update(no_activation=False))
    for change in controls:
        bad=deepcopy(m);change(bad)
        with pytest.raises(AssertionError):p10_0_verify_obligations(bad,f,e,c)
    for bad in ([r for r in rows if r[0]!=P10_0_MANIFEST],rows+[["docs/undeclared.md","100644","a"*40]],
                [[p,mode,"a"*40 if p==P10_0_MANIFEST else oid] for p,mode,oid in rows],rows+[next(r for r in rows if r[0]==P10_0_MANIFEST)]):
        with pytest.raises(AssertionError):p10_0_predecessor_rows(bad)
    # Mutated lexical binding and missing witness operation must be refused.
    example=data[seam["package_import_candidates"][0]]
    for bad in (example.replace(b"import snapshot_integrity as _snapshot_integrity",b"import versioned_snapshot as _snapshot_integrity",1),
                example.replace(b"_snapshot_integrity.capture_witness(",b"_snapshot_integrity.unknown(",1)):
        assert bad!=example
        with pytest.raises(AssertionError):p10_0_seam_calls(bad)
    record_testsuite_property("p10_0_residual_migration_qualification_entry",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),"accepted_p9_3":a,
        "accepted_receipt_sha256":{k:hashlib.sha256(v).hexdigest() for k,v in values.items()},
        "qualification_status":closure["qualification_status"],"residual_status":closure["residual_status"],"other_residuals":m["other_residuals"],
        "historical_manifests":m["historical_manifests"],"contract_dispositions":m["contract_dispositions"],
        "qualification_count":10,"residual_count":13,"family_count":9,"behavioral_properties":37,"reconciled_links":57,
        "asymmetries":m["asymmetries"],"current_seam":seam,"decision":m["decision"],"next":m["next"],
        "negative_obligation_controls":len(controls),"negative_tree_controls":4,"negative_seam_controls":2},sort_keys=True))


def p10_1_consumer_probe():
    from copy import deepcopy
    from unittest.mock import patch
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.model.versioned_snapshot import SnapshotRegistry, SnapshotRefusal, encode_working_graph
    from graph_engine.algorithms import bounded_traversal as kernel

    graph = SemanticGraph([SemanticNode(k, "item") for k in "ABC"], [
        SemanticEdge("A", target, "LINK", {"value": [value]})
        for target, value in (("C", None), ("B", True), ("B", True), ("B", 1), ("B", 1.0))
    ])
    query = GraphQuery("p101", QueryType.STRUCTURAL, ("A",))
    raw = encode_working_graph(graph)
    owner = SnapshotRegistry().open("p101", raw)
    snap = owner.capture()
    token, detached = owner.checkout()
    assert token is snap.version and encode_working_graph(detached) == raw
    assert snap.occurrences == tuple((token, i) for i in range(5))
    assert detached.edges[1] == detached.edges[2] and detached.edges[1] is not detached.edges[2]
    assert detached.edges[1].attributes["value"] is not graph.edges[1].attributes["value"]
    expected = [(1,"B","true"), (2,"B","true"), (3,"B","1"), (4,"B","1.0"), (0,"C","null")]

    def run(source, corrupt=False, mutate=False):
        service = SemanticGraphAnalysisService(source)
        engine = service.engine
        canonical = engine.graph
        assert engine._caller_graph is source and canonical is engine.traversal_engine.graph
        assert canonical is not source and encode_working_graph(canonical) == raw
        assert canonical.edges[1].attributes["value"] is not source.edges[1].attributes["value"]
        ordinal = {id(edge): i for i,edge in enumerate(canonical.edges)}
        assert len(ordinal) == 5
        drive = kernel.drive
        seen = []

        def observe(root, depth, steps, visited, provider, effect):
            assert (root, depth) == ("A", 1)
            def examine(pending, edge):
                i = ordinal[id(edge)]
                assert type(pending.token) is int and pending.token == i
                assert pending.current == "A" and pending.depth == 1
                seen.append((i, pending.neighbor, json.dumps(edge.attributes["value"][0])))
                return effect(pending, edge)
            state = drive(root, depth, steps, visited, provider, examine)
            assert state.stop_reason is None and state.examined == 5
            observed = [s.incidence.token for s in state.steps]
            if corrupt:
                observed[1] = observed[0]
            if observed != [1,2,3,4,0] or seen != expected:
                raise ValueError("occurrence mismatch")
            if mutate:
                source.edges[0].attributes["value"].append("changed")
            return state

        try:
            with patch.object(kernel, "drive", observe):
                if corrupt or mutate:
                    with pytest.raises(ValueError if corrupt else RuntimeError) as error:
                        service.analyze(query)
                    assert str(error.value) == ("occurrence mismatch" if corrupt else "canonical_graph_changed:after_analysis")
                    assert seen == expected and len(service.memory) == 0
                    return
                result = service.analyze(query)
            assert seen == expected and len(service.memory) == 1
            assert result.discovered_entities == ("B","C") and len(result.evidence) == 4
            assert result.source_entities == ("A",) and result.query_id == "p101"
            assert encode_working_graph(source) == encode_working_graph(canonical) == raw
            return result
        finally:
            engine.close()

    baseline = SemanticGraphAnalysisService(graph)
    try:
        unobserved = baseline.analyze(query)
    finally:
        baseline.engine.close()
    original = run(graph)
    assert original == unobserved
    checked = run(detached)
    assert original == checked and original.to_dict() == checked.to_dict()
    assert json.dumps(original.to_dict(), sort_keys=True) == json.dumps(checked.to_dict(), sort_keys=True)
    run(deepcopy(graph), corrupt=True)
    run(deepcopy(graph), mutate=True)
    detached.edges[1].attributes["value"].append("private")
    assert detached.edges[2].attributes["value"] == [True]
    assert owner.capture() is snap and encode_working_graph(graph) == raw
    invalid = deepcopy(graph)
    invalid.edges[0].attributes["value"] = {1,2}
    with pytest.raises(SnapshotRefusal):
        encode_working_graph(invalid)
    foreign = SnapshotRegistry().open("p101", raw).capture().version
    assert foreign == token and foreign is not token
    with pytest.raises(SnapshotRefusal):
        owner.commit(foreign, 1, raw)
    assert owner.capture() is snap
    reordered = deepcopy(graph)
    reordered.edges.reverse()
    changed = encode_working_graph(reordered)
    assert changed != raw
    current = owner.commit(token, 1, changed)
    with pytest.raises(SnapshotRefusal):
        owner.commit(token, 2, raw)
    assert owner.capture() is current and snap.raw == raw
    # Characterize the existing order-insensitive guard separately from ordered admission.
    def review(source, expected_version):
        if owner.capture().version is not expected_version:
            raise SnapshotRefusal("version mismatch")
        if encode_working_graph(source) != owner.capture().raw:
            raise SnapshotRefusal("ordered input mismatch")
        return SemanticGraphAnalysisService(source)

    for source, version in ((graph, current.version), (reordered, token), (graph, foreign)):
        with pytest.raises(SnapshotRefusal):
            review(source, version)
    service = review(reordered, current.version)
    try:
        reordered.edges.reverse()
        assert encode_working_graph(reordered) != encode_working_graph(service.engine.graph)
        legacy = service.analyze(query)
        assert legacy.graph_fingerprint == original.graph_fingerprint
        assert len(service.memory) == 1
    finally:
        service.engine.close()
    return {"ordinals":[v[0] for v in expected], "evidence_records":len(original.evidence),
            "discovered":list(original.discovered_entities), "stop_reason":None,
            "result_sha256":hashlib.sha256(json.dumps(original.to_dict(),sort_keys=True).encode()).hexdigest(),
            "order_only_source_change":"LEGACY_ACCEPTED", "ordered_change_detected":True,
            "kernel_tokens":"LOCAL_ORDINAL_ONLY", "activation":"HOLD"}


def test_p10_1_consumer_ownership_and_ordered_occurrences(record_testsuite_property):
    rows = tree_rows()
    previous = p10_1_predecessor_rows(rows)
    m = p10_1_manifest()
    assert m["originals"] == P10_1_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_1a_predecessor_rows(rows)) == m["expected"][2] == 3055
    assert blob_id((ROOT/P10_1_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_1_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "dca08429f8b76a1da1614584d3f9c0b974db353f"
    assert m["accepted"]["github_run_id"] == "51982290149"
    assert receipt["next"]["contracts"] == ["C01", "C02"]
    assert receipt["reconciled_links"] == 57 and receipt["decision"]["authority"] == "HOLD"
    assert [receipt["negative_"+k+"_controls"] for k in ("obligation","tree","seam")] == [9,4,2]
    observation = p10_1_consumer_probe()
    record_testsuite_property("p10_1_consumer_ownership_and_ordered_occurrences", json.dumps({
        "source": git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"],
        "observation":observation, "scope":"reference_one_hop", "atomic_publication":False,
        "qualification_status":receipt["qualification_status"], "residual_status":receipt["residual_status"],
        "other_residuals":receipt["other_residuals"], "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_1a_ordered_guard(case, expected, result_digest):
    from unittest.mock import patch
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.analysis.memory import GraphAnalysisMemory
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.model.versioned_snapshot import SnapshotRegistry, encode_working_graph
    from graph_engine.algorithms import bounded_traversal as kernel

    source = SemanticGraph([SemanticNode(k, "item") for k in "ABC"], [
        SemanticEdge("A", target, "LINK", {"value": [value]})
        for target, value in (("C", None), ("B", True), ("B", True), ("B", 1), ("B", 1.0))
    ])
    query = GraphQuery("p101", QueryType.STRUCTURAL, ("A",))
    raw = encode_working_graph(source)
    owner = SnapshotRegistry().open("ordered", raw)
    snap = owner.capture()
    trace = []
    observed = []

    class Refused(Exception):
        pass

    def guard(stage):
        trace.append(stage)
        if owner.capture().version is not snap.version:
            raise Refused(stage + "/version")
        if encode_working_graph(source) != raw:
            raise Refused(stage + "/source")
        if encode_working_graph(service.engine.graph) != raw:
            raise Refused(stage + "/canonical")

    class Staging(GraphAnalysisMemory):
        def record(self, result):
            guard("record")
            super().record(result)

    private = Staging()
    service = SemanticGraphAnalysisService(source, memory=private)
    assert service.memory is service.engine.memory is private
    drive = kernel.drive

    def reverse():
        source.edges.reverse()
        assert encode_working_graph(source) != raw

    def during(*args, **kwargs):
        trace.append("drive")
        if case in ("persistent", "restored", "revision_restore"):
            reverse()
            if case == "revision_restore":
                changed = owner.commit(snap.version, 1, encode_working_graph(source))
                restored = owner.commit(changed.version, 2, raw)
                assert restored.raw == snap.raw and restored.version is not snap.version
        if case == "canonical":
            service.engine.graph.edges.reverse()
        state = drive(*args, **kwargs)
        observed.extend(step.incidence.token for step in state.steps)
        if case in ("restored", "revision_restore"):
            source.edges.reverse()
            assert encode_working_graph(source) == raw
        return state

    def review():
        guard("pre")
        with patch.object(kernel, "drive", during):
            result = service.analyze(query)
        assert p10_2h1_retained(private, result)
        if case == "late":
            reverse()
        guard("post")
        return result

    try:
        if case == "before":
            reverse()
        if expected == "returned":
            result = review()
            assert hashlib.sha256(json.dumps(result.to_dict(), sort_keys=True).encode()).hexdigest() == result_digest
        else:
            with pytest.raises(Refused) as exc:
                review()
            assert str(exc.value) == expected
        assert trace == (["pre"] if case == "before" else
                         ["pre","drive","record","post"] if case in ("stable","late","restored")
                         else ["pre","drive","record"])
        assert len(private) == int(case in ("stable","late","restored"))
        # Adjacency was built before drive, even for the canonical reversal.
        assert observed == ([] if case == "before" else [1,2,3,4,0])
        return {"outcome":expected, "trace":trace, "private_records":len(private), "ordinals":observed}
    finally:
        service.engine.close()


def test_p10_1a_ordered_source_guards(record_testsuite_property):
    rows = tree_rows()
    previous = p10_1a_predecessor_rows(rows)
    m = p10_1a_manifest()
    assert m["originals"] == P10_1A_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_1b_predecessor_rows(rows)) == m["expected"][2] == 3057
    assert blob_id((ROOT/P10_1A_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_1A_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "a712e88e17177ab6d29d5a743465b57b63e12aee"
    assert m["accepted"]["github_run_id"] == "51983927218"
    assert receipt["observation"]["order_only_source_change"] == "LEGACY_ACCEPTED"
    assert receipt["authority"] == "HOLD" and receipt["atomic_publication"] is False
    cases = {"stable":"returned", "before":"pre/source", "persistent":"record/source",
             "canonical":"record/canonical", "late":"post/source", "restored":"returned",
             "revision_restore":"record/version"}
    results = {k:p10_1a_ordered_guard(k,v,receipt["observation"]["result_sha256"]) for k,v in cases.items()}
    record_testsuite_property("p10_1a_ordered_source_guards", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"], "cases":results,
        "scope":"test_only_reference_one_hop", "atomic_publication":False,
        "qualification_status":receipt["qualification_status"], "residual_status":receipt["residual_status"],
        "other_residuals":receipt["other_residuals"], "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_1b_fixture(expected_digest):
    from threading import Lock
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.model.versioned_snapshot import SnapshotRegistry, encode_working_graph

    graph = SemanticGraph([SemanticNode(k, "item") for k in "ABC"], [
        SemanticEdge("A", target, "LINK", {"value": [value]})
        for target, value in (("C", None), ("B", True), ("B", True), ("B", 1), ("B", 1.0))
    ])
    raw = encode_working_graph(graph)
    graph.edges.reverse()
    changed = encode_working_graph(graph)
    assert changed != raw
    query = GraphQuery("p101", QueryType.STRUCTURAL, ("A",))

    class LocalReview:
        """Test-only. Every participating writer and reader uses the same lock."""
        def __init__(self):
            self.owner = SnapshotRegistry().open("review", raw)
            self.lock = Lock()
            self.records = {}
            self.issued = []
            self.trace = []

        def stage(self):
            token, source = self.owner.checkout()
            service = SemanticGraphAnalysisService(source)
            try:
                result = service.analyze(query)
                assert p10_2h1_retained(service.memory, result)
                payload = json.dumps(result.to_dict(), sort_keys=True).encode()
                assert hashlib.sha256(payload).hexdigest() == expected_digest
                staged = (token, payload)
                with self.lock:
                    self.issued.append(staged)
                return staged
            finally:
                service.engine.close()

        def update(self, parent, data):
            with self.lock:
                new = self.owner.commit(parent, parent.revision + 1, data)
                self.trace.append("commit")
                return new.version

        def publish(self, staged, pause=None):
            token, payload = staged
            with self.lock:
                if self.owner.capture().version is not token:
                    return "stale"
                if pause is not None:
                    pause()
                key = (token, query.query_id)
                if key in self.records:
                    return "retry" if self.records[key] == payload else "conflict"
                if not any(item is staged for item in self.issued):
                    return "unissued"
                if hashlib.sha256(payload).hexdigest() != expected_digest:
                    return "invalid"
                self.records[key] = payload
                self.trace.append("publish")
                return "stored"

        def current(self):
            with self.lock:
                return self.records.get((self.owner.capture().version, query.query_id))

    return LocalReview, raw, changed, query


def p10_1b_publication_probe(expected_digest):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    LocalReview, raw, changed, query = p10_1b_fixture(expected_digest)
    # Negative control. A separate version check admits a stale write.
    split = LocalReview()
    token, payload = split.stage()
    assert split.owner.capture().version is token
    split.update(token, changed)
    split.records[token, query.query_id] = payload
    assert len(split.records) == 1 and split.current() is None

    first = LocalReview()
    staged = first.stage()
    original, data = staged
    assert token == original and token is not original
    assert first.publish((token, data)) == "stale"
    assert first.publish((original, data + b" ")) == "unissued"
    assert not first.records
    other = first.update(original, changed)
    assert first.publish(staged) == "stale" and not first.records
    restored = first.update(other, raw)
    assert restored.digest == original.digest and restored.revision == 2
    assert first.publish(staged) == "stale" and not first.records
    assert first.publish((restored, data)) == "unissued" and not first.records
    fresh = first.stage()
    assert fresh[0] is restored and fresh[1] == data
    assert first.publish(fresh) == "stored"
    assert first.publish(fresh) == "retry"
    assert first.publish((restored, data + b" ")) == "conflict"
    assert len(first.records) == 1 and first.current() == data

    # Force contention after the version check and before the private write.
    second = LocalReview()
    ready = second.stage()
    checked, attempted = Event(), Event()

    def contending_writer():
        assert checked.wait(5)
        if second.lock.acquire(blocking=False):
            second.lock.release()
            raise AssertionError("unprotected publication interval")
        attempted.set()
        return second.update(ready[0], changed)

    def pause():
        checked.set()
        assert attempted.wait(5)

    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(contending_writer)
        assert second.publish(ready, pause) == "stored"
        assert future.result(timeout=5).revision == 1
    assert second.trace == ["publish", "commit"]
    assert second.current() is None and len(second.records) == 1
    assert second.publish(ready) == "stale"
    return {"split_stale_writes":len(split.records), "writer_first":first.trace,
            "publication_first":second.trace, "restored_revision":restored.revision,
            "historical_records":len(second.records), "current_after_commit":False,
            "result_sha256":expected_digest, "scope":"cooperating_in_process_test_only"}


def test_p10_1b_version_bound_publication(record_testsuite_property):
    rows = tree_rows()
    previous = p10_1b_predecessor_rows(rows)
    m = p10_1b_manifest()
    assert m["originals"] == P10_1B_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_1c_predecessor_rows(rows)) == m["expected"][2] == 3059
    assert blob_id((ROOT/P10_1B_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_1B_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "d750745585a53b714326d2f3128a3746b44fc9d4"
    assert m["accepted"]["github_run_id"] == "51986097872"
    prior = p10_1a_manifest()["previous"]
    assert receipt["prior_sha256"] == prior["sha256"]
    assert receipt["cases"]["late"]["private_records"] == 1
    assert receipt["cases"]["restored"]["outcome"] == "returned"
    assert receipt["cases"]["revision_restore"]["outcome"] == "record/version"
    assert receipt["authority"] == "HOLD" and receipt["atomic_publication"] is False
    digest = json.loads(p9_2_decode(prior, 1024*1024))["observation"]["result_sha256"]
    results = p10_1b_publication_probe(digest)
    record_testsuite_property("p10_1b_version_bound_publication", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"], "results":results,
        "operational_publication":False, "qualification_status":receipt["qualification_status"],
        "residual_status":receipt["residual_status"], "other_residuals":receipt["other_residuals"],
        "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_1c_writer_probe(digest):
    from graph_engine.model.versioned_snapshot import encode_working_graph, SnapshotRefusal
    LocalReview, raw, changed, query = p10_1b_fixture(digest)

    # A detached checkout can be edited without advancing the owner.
    direct = LocalReview()
    staged = direct.stage()
    token, data = staged
    version, copy = direct.owner.checkout()
    copy.edges.reverse()
    assert encode_working_graph(copy) == changed
    assert direct.owner.capture().raw == raw and version is token

    # Execute a real owner commit at the exact gap used by P10.1b.
    events = []
    def bypass():
        assert direct.lock.locked()
        revision = direct.owner.commit(token, 1, changed)
        events.append(("owner", revision.version.revision))

    outcome = direct.publish(staged, bypass)
    events.append((outcome, direct.owner.capture().version.revision))
    assert events == [("owner", 1), ("stored", 1)]
    assert direct.records == {(token, query.query_id): data} and direct.current() is None
    assert direct.publish(staged) == "stale"
    assert direct.trace == ["publish"]  # direct commit escaped coordinator accounting

    # A raw map write can bypass stage provenance and result validation.
    injected = LocalReview()
    key = (injected.owner.capture().version, query.query_id)
    injected.records[key] = b"unissued"
    assert injected.current() == b"unissued" and not injected.trace

    class LostResponse(Exception):
        pass

    def drop():
        raise LostResponse()

    def attempt(review, item, after):
        if not after:
            return review.publish(item, drop)
        assert review.publish(item) == "stored"
        drop()

    def recover(review, item):
        # Query historical outcome separately from whether the version is current.
        with review.lock:
            if not any(item is issued for issued in review.issued):
                return "unknown"
            version, payload = item
            stored = review.records.get((version, query.query_id))
            if stored is None:
                return "absent"
            if stored != payload:
                return "conflict"
            return "current" if review.owner.capture().version is version else "historical"

    outcomes = {}
    for after in (False, True):
        for advance in (False, True):
            review = LocalReview()
            item = review.stage()
            with pytest.raises(LostResponse):
                attempt(review, item, after)
            assert not review.lock.locked() and len(review.records) == int(after)
            if advance:
                review.update(item[0], changed)
            status = recover(review, item)
            assert status == (("historical" if advance else "current") if after else "absent")
            retry = review.publish(item)
            assert retry == ("stale" if advance else ("retry" if after else "stored"))
            assert review.trace.count("publish") == int(after or not advance)
            assert len(review.records) == int(after or not advance)
            assert review.current() == (None if advance else data)
            name = ("after" if after else "before") + ("_advanced" if advance else "_same")
            outcomes[name] = [status, retry]

    same = LocalReview()
    issued = same.stage()
    clone = (issued[0], issued[1])
    assert clone is not issued and same.publish(clone) == "unissued"
    assert same.publish(issued) == "stored"
    assert same.publish(clone) == "retry" and recover(same, clone) == "unknown"
    assert same.publish((issued[0], b"changed")) == "conflict"
    assert same.current() == data and same.trace == ["publish"]
    reset = LocalReview()
    assert reset.owner.capture().version == issued[0]
    assert reset.publish(issued) == "stale" and recover(reset, issued) == "unknown"
    assert not reset.records

    # The owner's retry contract covers the latest parent only.
    owner = reset.owner
    parent = owner.capture().version
    committed = owner.commit(parent, 1, changed)
    assert owner.commit(parent, 1, changed) is committed
    with pytest.raises(SnapshotRefusal):
        owner.commit(parent, 1, raw)
    restored = owner.commit(committed.version, 2, raw)
    with pytest.raises(SnapshotRefusal):
        owner.commit(parent, 1, changed)
    assert owner.capture() is restored
    return {"bypass":events, "direct_map_read_unvalidated":True, "loss_matrix":outcomes,
            "reconstructed_retry":"content_match_only", "new_registry":"unknown",
            "owner_retry":"latest_parent_only", "scope":"test_only_process_local"}


def test_p10_1c_writer_coverage_and_retry_recovery(record_testsuite_property):
    rows = tree_rows()
    previous = p10_1c_predecessor_rows(rows)
    m = p10_1c_manifest()
    assert m["originals"] == P10_1C_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_1d_predecessor_rows(rows)) == m["expected"][2] == 3061
    assert blob_id((ROOT/P10_1C_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_1C_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "89a89df57910721ae4e565a3d885d72c057f3d1d"
    assert m["accepted"]["github_run_id"] == "51989213167"
    assert receipt["prior_sha256"] == p10_1b_manifest()["previous"]["sha256"]
    assert receipt["results"]["publication_first"] == ["publish", "commit"]
    assert receipt["results"]["split_stale_writes"] == 1
    assert receipt["authority"] == "HOLD" and receipt["operational_publication"] is False
    results = p10_1c_writer_probe(receipt["results"]["result_sha256"])
    record_testsuite_property("p10_1c_writer_coverage_and_retry_recovery", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"], "results":results,
        "operational_publication":False, "qualification_status":receipt["qualification_status"],
        "residual_status":receipt["residual_status"], "other_residuals":receipt["other_residuals"],
        "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_1d_receipt_probe(digest):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier, Lock
    LocalReview, raw, changed, query = p10_1b_fixture(digest)

    def interface():
        # Keep the owner, staged payloads and operation ledger inside the fixture.
        local = LocalReview()
        gate = Lock()
        issued = {}
        ledger = {}

        def stage():
            with gate:
                handle = object()
                issued[handle] = local.stage()
                return handle

        def update(parent, data):
            if type(parent) is not int or type(data) is not bytes:
                raise ValueError("invalid update")
            with gate:
                version = local.owner.capture().version
                if version.revision != parent:
                    return "stale"
                return local.update(version, data).revision

        def operation(op, handle, write=False):
            if type(op) is not str or not op or type(handle) is not object:
                raise ValueError("invalid request")
            with gate:
                if handle not in issued:
                    return "unknown"
                version, payload = issued[handle]
                current = local.owner.capture().version
                if op in ledger:
                    original, bound, qid, stored = ledger[op]
                    if original is not handle:
                        return "conflict"
                    assert bound is version and qid == query.query_id and stored == payload
                    return "current" if current is version else "historical"
                if not write:
                    return "absent"
                if version is not current:
                    return "stale"
                if any(v is version and q == query.query_id for _,v,q,_ in ledger.values()):
                    return "already_bound"
                # One insertion stores both immutable result bytes and receipt.
                ledger[op] = (handle, version, query.query_id, payload)
                return "stored"

        class Writer:
            __slots__ = ()
            def stage(self):
                return stage()
            def update(self, parent, data):
                return update(parent, data)
            def publish(self, op, handle):
                return operation(op, handle, True)
            def lookup(self, op, handle):
                return operation(op, handle)
            def current(self):
                with gate:
                    current = local.owner.capture().version
                    return next((b for _,v,q,b in ledger.values()
                                 if current is v and q == query.query_id), None)
            def count(self):
                with gate:
                    return len(ledger)
        return Writer()

    class LostReply(Exception):
        pass

    def send(writer, handle, after):
        if after:
            assert writer.publish("op", handle) == "stored"
        raise LostReply()

    outcomes = {}
    for after in (False, True):
        for advance in (False, True):
            writer = interface()
            assert {k for k in dir(writer) if not k.startswith("_")} == {
                "stage", "update", "publish", "lookup", "current", "count"}
            for name in ("owner", "records", "issued", "ledger"):
                with pytest.raises(AttributeError):
                    setattr(writer, name, {})
            handle = writer.stage()
            with pytest.raises(LostReply):
                send(writer, handle, after)
            if advance:
                assert writer.update(0, changed) == 1
            status = writer.lookup("op", handle)
            retry = writer.publish("op", handle)
            if after:
                assert status == retry == ("historical" if advance else "current")
            else:
                assert status == "absent" and retry == ("stale" if advance else "stored")
            assert writer.count() == int(after or not advance)
            if advance:
                assert writer.current() is None
            else:
                assert hashlib.sha256(writer.current()).hexdigest() == digest
            key = ("after" if after else "before") + ("_advanced" if advance else "_same")
            outcomes[key] = [status, retry]

    writer = interface()
    handle = writer.stage()
    other = writer.stage()
    barrier = Barrier(2)
    def submit():
        barrier.wait(timeout=5)
        return writer.publish("op", handle)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(submit) for _ in range(2)]
        replies = sorted(f.result(timeout=5) for f in futures)
    assert replies == ["current", "stored"] and writer.count() == 1
    assert writer.publish("op", other) == "conflict"
    assert writer.publish("alias", handle) == "already_bound"
    assert writer.publish("alias", other) == "already_bound"
    assert writer.publish("op", object()) == "unknown"
    assert writer.update(0, changed) == 1 and writer.update(0, raw) == "stale"
    assert writer.update(1, raw) == 2 and writer.current() is None
    assert writer.lookup("op", handle) == writer.publish("op", handle) == "historical"
    fresh = writer.stage()
    assert writer.publish("op", fresh) == "conflict"
    assert writer.publish("fresh", fresh) == "stored" and writer.count() == 2
    assert hashlib.sha256(writer.current()).hexdigest() == digest
    reset = interface()
    assert reset.lookup("op", handle) == reset.publish("op", handle) == "unknown"
    assert reset.current() is None and reset.count() == 0
    return {"loss_matrix":outcomes, "concurrent":replies, "restored":"historical",
            "new_registry":"unknown", "scope":"test_only_live_writer", "durable":False}


def test_p10_1d_exclusive_writer_and_receipts(record_testsuite_property):
    rows = tree_rows()
    previous = p10_1d_predecessor_rows(rows)
    m = p10_1d_manifest()
    assert m["originals"] == P10_1D_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_1e_predecessor_rows(rows)) == m["expected"][2] == 3063
    assert blob_id((ROOT/P10_1D_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_1D_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "0d57f624efdb033c86babf5cb623cfa3f1cd5a9e"
    assert m["accepted"]["github_run_id"] == "51990448657"
    prior = p10_1c_manifest()["previous"]
    assert receipt["prior_sha256"] == prior["sha256"]
    assert receipt["results"]["loss_matrix"]["after_advanced"] == ["historical", "stale"]
    assert receipt["results"]["loss_matrix"]["before_advanced"] == ["absent", "stale"]
    assert receipt["authority"] == "HOLD" and receipt["operational_publication"] is False
    digest = json.loads(p9_2_decode(prior, 1024*1024))["results"]["result_sha256"]
    results = p10_1d_receipt_probe(digest)
    record_testsuite_property("p10_1d_exclusive_writer_and_receipts", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"], "results":results,
        "operational_publication":False, "qualification_status":receipt["qualification_status"],
        "residual_status":receipt["residual_status"], "other_residuals":receipt["other_residuals"],
        "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_1e_lifetime_probe(digest):
    from threading import Lock
    LocalReview, raw, changed, query = p10_1b_fixture(digest)

    class Window:
        """Serial test model. One pending stage and a contiguous receipt suffix."""
        def __init__(self, limit):
            if type(limit) is not int or limit < 1:
                raise ValueError("invalid retention limit")
            self.limit = limit
            self.epoch = object()
            self.local = LocalReview()
            self.lock = Lock()
            self.high = 0
            self.pending = None
            self.history = {}
            self.closed = False

        def stage(self):
            with self.lock:
                if self.closed or self.pending is not None:
                    raise RuntimeError("unavailable")
                if self.high and self.history[self.high][0] is self.local.owner.capture().version:
                    raise RuntimeError("already published")
                item = self.local.stage()
                # Transfer the payload out of the prior test fixture's issuance list.
                transferred = self.local.issued.pop()
                assert transferred is item and not self.local.issued
                key = (self.epoch, self.high + 1)
                self.pending = (key, item)
                return key

        def advance(self):
            with self.lock:
                if self.closed or self.pending is not None:
                    raise RuntimeError("unavailable")
                parent = self.local.owner.capture().version
                return self.local.owner.commit(parent, parent.revision + 1, raw).version

        def resolve(self, key, write=False):
            with self.lock:
                if (self.closed or type(key) is not tuple or len(key) != 2 or
                        key[0] is not self.epoch or type(key[1]) is not int or key[1] < 1):
                    return "unknown"
                n = key[1]
                current = self.local.owner.capture().version
                if n <= self.high:
                    if n <= self.high - self.limit:
                        return "expired"
                    return "current" if self.history[n][0] is current else "historical"
                if self.pending is None or self.pending[0] != key:
                    return "unknown"
                if not write:
                    return "pending"
                version, payload = self.pending[1]
                assert version is current and hashlib.sha256(payload).hexdigest() == digest
                self.history[n] = (version, payload)
                self.high = n
                self.pending = None
                if n > self.limit:
                    del self.history[n - self.limit]
                return "stored"

        def close(self):
            with self.lock:
                self.closed = True
                self.history.clear()
                self.pending = None

    for invalid in (False, 0, -1):
        with pytest.raises(ValueError):
            Window(invalid)
    rows = []
    pairs = 0
    for limit in (1, 2, 4):
        writer = Window(limit)
        keys = []
        for n in range(1, 9):
            if n > 1:
                version = writer.advance()
                assert version.revision == n - 1
            key = writer.stage()
            keys.append(key)
            assert writer.resolve(key) == "pending"
            with pytest.raises(RuntimeError):
                writer.advance()
            with pytest.raises(RuntimeError):
                writer.stage()
            assert writer.resolve((key[0], n + 1), True) == "unknown"
            assert writer.resolve((key[0], True), True) == "unknown"
            assert writer.resolve(key, True) == "stored"
            with pytest.raises(RuntimeError):
                writer.stage()
            assert writer.high == n and writer.pending is None
            assert list(writer.history) == list(range(max(1, n - limit + 1), n + 1))
            assert not writer.local.issued and not writer.local.records
            before = dict(writer.history)
            for i, old in enumerate(keys, 1):
                pairs += 1
                expected = "current" if i == n else ("historical" if n-i < limit else "expired")
                assert writer.resolve(old) == writer.resolve((old[0], i), True) == expected
            assert writer.history == before and writer.high == n
        rows.append({"limit":limit, "retained":len(writer.history), "expired":8-limit})
        writer.advance()
        abandoned = writer.stage()
        writer.close()
        writer.close()
        assert not writer.history and writer.pending is None
        with pytest.raises(RuntimeError):
            writer.stage()
        with pytest.raises(RuntimeError):
            writer.advance()
        fresh = Window(limit)
        new = fresh.stage()
        assert new[1] == keys[0][1] and new[0] is not keys[0][0]
        for old in keys + [abandoned]:
            assert writer.resolve(old, True) == fresh.resolve(old, True) == "unknown"
        assert fresh.high == 0 and not fresh.history
        assert fresh.resolve(new, True) == "stored"
        assert fresh.resolve(keys[0], True) == "unknown" and fresh.high == 1
        fresh.close()
    assert pairs == 108
    return {"windows":rows, "replay_pairs":pairs, "epoch_change":"unknown",
            "identity":"live_epoch_and_sequence", "durable":False, "pending_limit":1}


def test_p10_1e_writer_lifetime_and_retention(record_testsuite_property):
    rows = tree_rows()
    previous = p10_1e_predecessor_rows(rows)
    m = p10_1e_manifest()
    assert m["originals"] == P10_1E_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_1f_predecessor_rows(rows)) == m["expected"][2] == 3065
    assert blob_id((ROOT/P10_1E_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_1E_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "f2b38e6d1ae1a110ac623603098ab6db3f1e263c"
    assert m["accepted"]["github_run_id"] == "51991850169"
    prior = p10_1d_manifest()["previous"]
    assert receipt["prior_sha256"] == prior["sha256"]
    assert receipt["results"]["new_registry"] == "unknown" and receipt["results"]["durable"] is False
    assert receipt["authority"] == "HOLD" and receipt["operational_publication"] is False
    older = p10_1c_manifest()["previous"]
    assert json.loads(p9_2_decode(prior, 1024*1024))["prior_sha256"] == older["sha256"]
    digest = json.loads(p9_2_decode(older, 1024*1024))["results"]["result_sha256"]
    results = p10_1e_lifetime_probe(digest)
    record_testsuite_property("p10_1e_writer_lifetime_and_retention", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"], "results":results,
        "operational_publication":False, "qualification_status":receipt["qualification_status"],
        "residual_status":receipt["residual_status"], "other_residuals":receipt["other_residuals"],
        "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_1f_gap_probe(digest):
    from concurrent.futures import ThreadPoolExecutor
    from itertools import permutations
    from threading import Barrier, Lock
    LocalReview, raw, changed, query = p10_1b_fixture(digest)

    class Writer:
        """Test-only, dense issuance and sparse publication. Retain by completion."""
        def __init__(self):
            self.local = LocalReview()
            self.epoch = object()
            self.lock = Lock()
            self.last = 0
            self.pending = {}
            self.done = {}
            self.result = None

        def issue(self):
            with self.lock:
                if len(self.pending) >= 3:
                    raise RuntimeError("pending capacity")
                item = self.local.stage()
                transferred = self.local.issued.pop()
                assert item is transferred and not self.local.issued
                self.last += 1
                self.pending[self.last] = item
                return self.epoch, self.last

        def advance(self):
            with self.lock:
                parent = self.local.owner.capture().version
                self.local.owner.commit(parent, parent.revision + 1, raw)
                self.result = None

        def apply(self, key, action="lookup"):
            with self.lock:
                if (type(key) is not tuple or len(key) != 2 or key[0] is not self.epoch
                        or type(key[1]) is not int or not 1 <= key[1] <= self.last):
                    return "unknown"
                n = key[1]
                if n not in self.pending:
                    return self.done.get(n, "expired")
                if action == "lookup":
                    return "pending"
                if action not in ("cancel", "abandon", "publish"):
                    raise ValueError("invalid action")
                version, data = self.pending[n]
                if action == "publish":
                    if self.local.owner.capture().version is not version:
                        outcome = "stale"
                    elif self.result is not None:
                        outcome = "already_bound"
                    else:
                        assert hashlib.sha256(data).hexdigest() == digest
                        self.result = (n, version, data)
                        outcome = "published"
                else:
                    outcome = "cancelled" if action == "cancel" else "abandoned"
                del self.pending[n]
                self.done[n] = outcome
                if len(self.done) > 2:
                    del self.done[next(iter(self.done))]
                return outcome

    expected = ("cancelled", "abandoned", "published")
    actions = ("cancel", "abandon", "publish")
    schedules = 0
    for order in permutations(range(3)):
        w = Writer()
        keys = [w.issue() for _ in range(3)]
        with pytest.raises(RuntimeError):
            w.issue()
        assert w.last == 3 and w.apply((w.epoch, 4), "publish") == "unknown"
        assert w.apply((w.epoch, True), "cancel") == "unknown"
        assert w.apply((object(), 1), "abandon") == "unknown"
        with pytest.raises(ValueError):
            w.apply(keys[0], "invalid")
        for step, i in enumerate(order):
            assert w.apply(keys[i], actions[i]) == expected[i]
            assert list(w.done) == [j+1 for j in order[:step+1][-2:]]
            for j in range(3):
                if j not in order[:step+1]:
                    assert w.apply(keys[j]) == "pending"
                else:
                    answer = expected[j] if j in order[:step+1][-2:] else "expired"
                    for action in actions:
                        assert w.apply(keys[j], action) == answer
        assert not w.pending and w.result[0] == 3
        assert w.apply(w.issue(), "publish") == "already_bound"
        assert w.result[0] == 3
        schedules += 1

    # Leave an early stage pending through repeated eviction of later receipts.
    w = Writer()
    early = w.issue()
    for _ in range(8):
        later = w.issue()
        assert w.apply(later, "cancel") == "cancelled"
        assert w.apply(early) == "pending" and len(w.done) <= 2
    assert w.apply(early, "abandon") == "abandoned"
    assert w.apply(early, "publish") == "abandoned" and w.result is None
    old = w.issue()
    w.advance()
    assert w.apply(old, "publish") == "stale"
    fresh = w.issue()
    assert w.apply(fresh, "publish") == "published"
    assert w.apply(early, "publish") == "expired" and w.result[0] == fresh[1]
    assert Writer().apply(fresh, "publish") == "unknown"

    # Exercise both serial orders, then require a concurrent run to match one.
    def compete(order):
        writer = Writer()
        key = writer.issue()
        if order:
            replies = [writer.apply(key, action) for action in order]
        else:
            barrier = Barrier(2)
            def run(action):
                barrier.wait(timeout=5)
                return writer.apply(key, action)
            with ThreadPoolExecutor(max_workers=2) as pool:
                tasks = [pool.submit(run, action) for action in ("cancel", "publish")]
                replies = [task.result(timeout=5) for task in tasks]
        assert replies[0] == replies[1] == writer.apply(key)
        assert len(writer.done) == 1 and not writer.pending
        assert (writer.result is not None) == (replies[0] == "published")
        return replies[0]

    assert compete(("cancel", "publish")) == "cancelled"
    assert compete(("publish", "cancel")) == "published"
    assert compete(None) in ("cancelled", "published")
    return {"completion_orders":schedules, "later_cancellations":8, "pending_capacity":3,
            "receipt_capacity":2, "eviction":"completion_order", "race":"single_terminal_outcome",
            "abandonment":"explicit", "dense_issuance":True, "durable":False}


def test_p10_1f_cancellation_and_sequence_gaps(record_testsuite_property):
    rows = tree_rows()
    previous = p10_1f_predecessor_rows(rows)
    m = p10_1f_manifest()
    assert m["originals"] == P10_1F_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_1g_predecessor_rows(rows)) == m["expected"][2] == 3067
    assert blob_id((ROOT/P10_1F_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_1F_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "c97dcd087c67505fc86e821cb126d5348ab83093"
    assert m["accepted"]["github_run_id"] == "51993291094"
    assert receipt["results"]["replay_pairs"] == 108 and receipt["results"]["pending_limit"] == 1
    assert receipt["authority"] == "HOLD" and receipt["operational_publication"] is False
    for manifest in (p10_1e_manifest(), p10_1d_manifest(), p10_1c_manifest()):
        prior = manifest["previous"]
        assert receipt["prior_sha256"] == prior["sha256"]
        receipt = json.loads(p9_2_decode(prior, 1024*1024))
    results = p10_1f_gap_probe(receipt["results"]["result_sha256"])
    accepted = json.loads(p9_2_decode(m["previous"], 1024*1024))
    record_testsuite_property("p10_1f_cancellation_and_sequence_gaps", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"], "results":results,
        "operational_publication":False, "qualification_status":accepted["qualification_status"],
        "residual_status":accepted["residual_status"], "other_residuals":accepted["other_residuals"],
        "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_1g_assess(originals, replay, public, entry):
    assert len(originals) == len(replay) == 7
    baseline = originals[0]
    for old, new in zip(originals, replay):
        assert old["authority"] == "HOLD" and old["OI10"] == "OPEN"
        for key in ("qualification_status", "residual_status", "other_residuals"):
            assert old[key] == baseline[key]
        assert new == dict(old, source=originals[-1]["source"], current_tree=originals[-1]["current_tree"])
    assert baseline["qualification_status"] == {k:v["status"] for k,v in entry["qualifications"].items()}
    assert baseline["residual_status"] == {k:v["status"] for k,v in entry["residuals"].items()}
    assert baseline["other_residuals"] == entry["other_residuals"]
    assert entry["contract_dispositions"]["C03"]["activation"] == "HOLD"
    assert baseline["observation"]["ordinals"] == [1,2,3,4,0]
    assert baseline["observation"]["order_only_source_change"] == "LEGACY_ACCEPTED"
    assert all(r["atomic_publication"] is False for r in originals[:2])
    assert originals[1]["cases"]["restored"]["outcome"] == "returned"
    assert originals[1]["cases"]["revision_restore"]["outcome"] == "record/version"
    assert all(r["operational_publication"] is False for r in originals[2:])
    b,c,d,e,f = [r["results"] for r in originals[2:]]
    assert b["result_sha256"] == baseline["observation"]["result_sha256"]
    assert b["publication_first"] == ["publish","commit"] and b["split_stale_writes"] == 1
    assert c["bypass"] == [["owner",1],["stored",1]] and c["direct_map_read_unvalidated"] is True
    assert c["loss_matrix"]["after_advanced"] == ["historical","stale"]
    assert d["loss_matrix"]["after_advanced"] == ["historical","historical"]
    assert d["new_registry"] == "unknown" and e["epoch_change"] == "unknown"
    assert e["replay_pairs"] == 108 and f["completion_orders"] == 6
    assert f["dense_issuance"] is True and f["abandonment"] == "explicit"
    assert all(r["durable"] is False for r in (d,e,f))
    routes = public["routes"]
    receivers = {"reference":"GraphTraversalEngine", "networkx":"NetworkXGraphTraversalEngine",
                 "scipy":"NativeAdapterGraphTraversalEngine"}
    assert set(routes) == set(receivers) and len(public["eight_candidate_modules_reached"]) == 8
    ref = routes["reference"]["results"]
    assert set(ref) == {"p81-dependency","p81-impact","p81-path","p81-structural"}
    for route, receiver in receivers.items():
        data = routes[route]
        assert any(c["callee"] == "graph_engine.algorithms.bounded_traversal"
                   and c["callee_function"] == "drive" and c["receiver"] == receiver
                   and c["count"] == 5 for c in data["calls"])
        assert set(data["results"]) == set(ref)
        for q, result in data["results"].items():
            for field in ("analysis_id","entities","evidence_ids","status"):
                assert result[field] == ref[q][field]
    return "ELIGIBLE_BOUNDED_REFERENCE_CLOSURE_AFTER_CI"


def test_p10_1g_consolidation_and_c03_entry(record_testsuite_property):
    from copy import deepcopy
    rows = tree_rows()
    previous = p10_1g_predecessor_rows(rows)
    m = p10_1g_manifest()
    assert m["originals"] == P10_1G_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2_predecessor_rows(rows)) == m["expected"][2] == 3069
    assert blob_id((ROOT/P10_1G_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_1G_REPORT]
    sources = [p10_1a_manifest(), p10_1b_manifest(), p10_1c_manifest(), p10_1d_manifest(),
               p10_1e_manifest(), p10_1f_manifest(), m]
    runs = [51983927218,51986097872,51989213167,51990448657,51991850169,51993291094,51995091482]
    originals = []
    parent = p10_1_manifest()
    for source, run in zip(sources, runs):
        receipt = json.loads(p9_2_decode(source["previous"], 1024*1024))
        assert source["accepted"]["github_run_id"] == str(run)
        assert source["accepted"]["source_commit_sha"] == receipt["source"]
        assert receipt["accepted"] == parent["accepted"]
        assert receipt["prior_sha256"] == parent["previous"]["sha256"]
        originals.append(receipt)
        parent = source
    assert originals[-1]["source"] == "4bf62910923570b1d5f95a8c6de7bc11e7db699b"
    assert originals[-1]["current_tree"] == git_tree(previous)
    replay = [json.loads(p9_2_decode(v,1024*1024)) for v in m["replays"]]
    public = json.loads(p9_2_decode(m["public"],1024*1024))
    entry = p10_0_load_manifest()
    decision = p10_1g_assess(originals, replay, public, entry)
    controls = (lambda r,p:r.pop(), lambda r,p:r[0].update(authority="OPEN"),
                lambda r,p:r[1]["cases"].pop("late"), lambda r,p:r[4]["results"].update(durable=True),
                lambda r,p:r[6].update(operational_publication=True),
                lambda r,p:p["routes"]["scipy"].update(calls=[]),
                lambda r,p:p["routes"]["networkx"]["results"]["p81-path"].update(status="different"))
    for change in controls:
        r,p = deepcopy(replay),deepcopy(public)
        change(r,p)
        with pytest.raises(AssertionError):
            p10_1g_assess(originals,r,p,entry)
    record_testsuite_property("p10_1g_consolidation_and_c03_entry", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "receipt_sha256":[v["previous"]["sha256"] for v in sources],
        "runs":runs, "decision":decision, "negative_controls":len(controls),
        "next":"P10.2_C03_TEST_ONLY", "native_occurrence_qualified":False,
        "operational_publication":False, "qualification_status":originals[0]["qualification_status"],
        "residual_status":originals[0]["residual_status"], "other_residuals":originals[0]["other_residuals"],
        "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_2_probe(route, fault=None, guarded=False):
    from dataclasses import replace
    from unittest.mock import patch
    from contextlib import ExitStack
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.model.versioned_snapshot import encode_working_graph
    from graph_engine.algorithms import bounded_traversal as kernel

    graph = SemanticGraph([SemanticNode(k, "item") for k in "ABC"], [
        SemanticEdge("A", target, "LINK", {"value": [value]})
        for target, value in (("C", None), ("B", True), ("B", True), ("B", 1), ("B", 1.0))
    ])
    raw = encode_working_graph(graph)
    query = GraphQuery("p101", QueryType.STRUCTURAL, ("A",))
    service = SemanticGraphAnalysisService(graph, traversal_backend=route, verify_backend_parity=True)
    engine = service.engine
    traversal = engine.traversal_engine
    expected = [(1,"B","true"),(2,"B","true"),(3,"B","1"),(4,"B","1.0"),(0,"C","null")]
    walks, reads = [], []
    drive = kernel.drive

    def observe(root, depth, steps, visited, provider, effect):
        assert (root, depth) == ("A", 1)
        seen = []
        def check(pending, edge):
            i = pending.token
            assert type(i) is int and engine.graph.edges[i] is edge
            assert pending.current == edge.source_id == "A" and edge.relation_type == "LINK"
            assert pending.neighbor == edge.target_id
            seen.append((i, pending.neighbor, json.dumps(edge.attributes["value"][0])))
            return effect(pending, edge)
        state = drive(root, depth, steps, visited, provider, check)
        walks.append(seen)
        assert state.stop_reason is None and not state.stopped
        return state

    class OracleRefusal(RuntimeError):
        pass

    def adjacent(node, direction):
        rows = list(real(node, direction))
        assert node == "A" and len(rows) == 5
        assert all(type(r.occurrence_id) is int and r.source_id == "A" and
                   r.relation_type == "LINK" and r.metadata == {} for r in rows)
        def values(records):
            return [(r.occurrence_id,r.target_id,json.dumps(r.attributes["value"][0])) for r in records]
        # CSR enumerates in source order. NetworkX orders by target and occurrence.
        assert values(rows) == (expected if route == "networkx" else expected[-1:] + expected[:-1])
        a,b = [i for i,r in enumerate(rows) if r.occurrence_id in (1,2)]
        if fault == "duplicate":
            rows[b] = rows[a]
        elif fault == "missing":
            rows.pop(b)
        elif fault == "swap":
            rows[a], rows[b] = rows[b], rows[a]
        elif fault == "type":
            rows[a] = replace(rows[a], attributes={"value":[1]})
        elif fault == "value":
            rows[a] = replace(rows[a], attributes={"value":[7]})
        reads.append(values(rows))
        if guarded and sorted(values(rows), key=lambda x:x[1]) != expected:
            raise OracleRefusal("typed occurrence mismatch")
        return iter(rows) if route == "networkx" else tuple(rows)

    try:
        assert encode_working_graph(engine.graph) == raw
        with ExitStack() as stack:
            stack.enter_context(patch.object(kernel, "drive", observe))
            if route != "reference":
                adapter = traversal.adapter
                real = adapter.iter_adjacent_edge_occurrences
                if route == "networkx":
                    import networkx as nx
                    assert isinstance(adapter.graph, nx.MultiDiGraph)
                    assert len(adapter.graph.succ["A"]["B"]) == 4 and len(adapter.graph.succ["A"]["C"]) == 1
                else:
                    from scipy.sparse import isspmatrix_csr
                    assert isspmatrix_csr(adapter.matrix)
                    before = adapter.native_adjacency_report()
                stack.enter_context(patch.object(adapter,"iter_adjacent_edge_occurrences",adjacent))
            if fault == "caller":
                graph.edges[0].attributes["value"].append("changed")
            try:
                result = service.analyze(query)
            except RuntimeError as exc:
                assert len(service.memory) == 0
                if guarded:
                    assert type(exc) is OracleRefusal and len(reads) == 1 and not walks
                elif fault == "caller":
                    assert str(exc) == "canonical_graph_changed:before_analysis" and not reads and not walks
                else:
                    assert len(reads) == 1 and fault in ("duplicate","missing","value","type")
                    assert type(exc).__name__ == {
                        "networkx":("BackendParityError" if fault=="missing" else "BackendProjectionError"),
                        "scipy":("NativeAdapterParityError" if fault=="missing" else "NativeAdapterProjectionError")
                    }[route]
                return {"refused":type(exc).__name__, "private_records":0}
        assert not guarded and fault in (None,"swap")
        if fault is None:
            clean = SemanticGraphAnalysisService(graph, traversal_backend=route, verify_backend_parity=True)
            try:
                assert clean.analyze(query).to_dict() == result.to_dict()
            finally:
                clean.engine.close()
        assert p10_2h1_retained(service.memory, result) and len(service.memory) == 1
        assert encode_working_graph(graph) == encode_working_graph(engine.graph) == raw
        assert result.discovered_entities == ("B","C") and len(result.evidence) == 4
        fields = result.to_dict()
        metadata = fields.pop("metadata")
        if route == "reference":
            assert walks == [expected] and not reads
        else:
            assert len(reads) == 1 and len(walks) == 2 and walks[1] == expected
            assert walks[0] == (expected[1::-1]+expected[2:] if fault=="swap" else expected)
            assert metadata["computation_backend"] == route
            counts = metadata["backend_analysis_execution"]
            assert [counts[k] for k in ("native_adjacency_lookups","native_edge_occurrences_read",
                     "parity_verified_walks","parity_failures","walks_failed")] == [1,5,1,0,0]
            if route == "scipy":
                after = adapter.native_adjacency_report()
                assert [after[k]-before[k] for k in ("csr_row_lookups","native_pair_entries_read")] == [1,2]
        return {"fields":hashlib.sha256(json.dumps(fields,sort_keys=True).encode()).hexdigest(),
                "walks":walks, "adapter_rows":reads, "metadata":metadata, "private_records":1}
    finally:
        engine.close()


def test_p10_2_native_occurrence_projection(record_testsuite_property):
    rows = tree_rows()
    previous = p10_2_predecessor_rows(rows)
    m = p10_2_manifest()
    assert m["originals"] == P10_2_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2a_predecessor_rows(rows)) == m["expected"][2] == 3071
    assert blob_id((ROOT/P10_2_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_2_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "ea8eb77ec32f7cc7b907820117ba2b9aeb70a0b0"
    assert m["accepted"]["github_run_id"] == "51997076204"
    assert receipt["decision"] == "ELIGIBLE_BOUNDED_REFERENCE_CLOSURE_AFTER_CI"
    assert receipt["negative_controls"] == 7 and receipt["authority"] == "HOLD"
    sources = [p10_1a_manifest(),p10_1b_manifest(),p10_1c_manifest(),p10_1d_manifest(),
               p10_1e_manifest(),p10_1f_manifest(),p10_1g_manifest()]
    assert receipt["receipt_sha256"] == [x["previous"]["sha256"] for x in sources]
    baseline = p10_2_probe("reference")
    observations = {}
    for route in ("networkx","scipy"):
        normal = p10_2_probe(route)
        assert normal["fields"] == baseline["fields"]
        assert normal["walks"] == baseline["walks"] * 2
        controls = {fault:p10_2_probe(route,fault) for fault in
                    ("caller","duplicate","missing","value","type","swap")}
        for fault in ("type","swap"):
            if fault == "type":
                assert controls[fault]["private_records"] == 0
            else:
                assert controls[fault]["fields"] == baseline["fields"]
            controls["guarded_"+fault] = p10_2_probe(route,fault,True)
        observations[route] = {"normal":normal, "controls":controls}
    record_testsuite_property("p10_2_native_occurrence_projection", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"],
        "reference":baseline, "routes":observations, "C03":"OPEN_TYPED_AND_ORDER_GAPS",
        "operational_publication":False, "qualification_status":receipt["qualification_status"],
        "residual_status":receipt["residual_status"], "other_residuals":receipt["other_residuals"],
        "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_2a_guard(graph):
    """Test-only outgoing adjacency contract for ordered plain JSON payloads."""
    from graph_engine.model.snapshot_integrity import freeze_ordered, equal_ordered

    def payload(edge):
        return [edge.source_id, edge.target_id, edge.relation_type, edge.attributes, edge.metadata]

    by_source = {}
    for i, edge in enumerate(graph.edges):
        tie = (edge.target_id, edge.relation_type, edge.source_id)
        by_source.setdefault(edge.source_id, {})[i] = (tie, freeze_ordered(payload(edge)))

    def check(node, records):
        expected = by_source.get(node, {})
        seen, last = set(), {}
        for record in records:
            i = record.occurrence_id
            if type(i) is not int or i not in expected or i in seen:
                raise RuntimeError("occurrence")
            tie, witness = expected[i]
            if not equal_ordered(payload(record), witness):
                raise RuntimeError("payload")
            if i <= last.get(tie, -1):
                raise RuntimeError("tie_order")
            seen.add(i)
            last[tie] = i
        if len(seen) != len(expected):
            raise RuntimeError("incomplete")
    return check


def p10_2a_probe(route, parity, fault, guarded):
    from dataclasses import replace
    from unittest.mock import patch
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.model.versioned_snapshot import encode_working_graph
    from graph_engine.algorithms import bounded_traversal as kernel

    graph = SemanticGraph([SemanticNode(k, "item") for k in "ABC"], [
        SemanticEdge("A", target, "LINK", {"value": [value]}, {"nested":{"zero":0.0}})
        for target, value in (("C", None), ("B", True), ("B", True), ("B", 1), ("B", 1.0))
    ] + [SemanticEdge("C","A","LINK")])
    query = GraphQuery("p102a", QueryType.STRUCTURAL, ("A",))
    raw = encode_working_graph(graph)
    check = p10_2a_guard(graph)
    service = SemanticGraphAnalysisService(graph, traversal_backend=route, verify_backend_parity=parity)
    if route == "reference":
        try:
            result = service.analyze(query)
            assert result.discovered_entities == ("B","C") and len(result.evidence) == 4
            fields = result.to_dict()
            fields.pop("metadata")
            return hashlib.sha256(json.dumps(fields,sort_keys=True).encode()).hexdigest()
        finally:
            service.engine.close()
    adapter = service.engine.traversal_engine.adapter
    adjacent = adapter.iter_adjacent_edge_occurrences
    drive = kernel.drive
    calls, walks = [], []

    def inject(node, direction):
        rows = list(adjacent(node, direction))
        calls.append(node)
        assert node == "A" and sorted(r.occurrence_id for r in rows) == [0,1,2,3,4]
        pos = {r.occurrence_id:i for i,r in enumerate(rows)}
        a,b = pos[1],pos[2]
        if fault == "bool_int":
            rows[a] = replace(rows[a], attributes={"value":[1]})
        elif fault == "int_float":
            rows[pos[3]] = replace(rows[pos[3]], attributes={"value":[1.0]})
        elif fault == "signed_zero":
            rows[a] = replace(rows[a], metadata={"nested":{"zero":-0.0}})
        elif fault == "swap":
            rows[a], rows[b] = rows[b], rows[a]
        elif fault == "missing":
            rows.pop(b)
        elif fault == "duplicate":
            rows[b] = rows[a]
        elif fault == "foreign":
            rows[b] = replace(rows[b], occurrence_id=5)
        elif fault == "bool_id":
            rows[a] = replace(rows[a], occurrence_id=True)
        elif fault == "other_group":
            row = rows.pop(pos[0])
            rows.insert(0 if pos[0] else len(rows), row)
        if guarded:
            check(node, rows)
        return iter(rows) if route == "networkx" else tuple(rows)

    def observe(*args):
        state = drive(*args)
        assert state.stop_reason is None
        walks.append([step.incidence.token for step in state.steps])
        return state

    try:
        with patch.object(adapter, "iter_adjacent_edge_occurrences", inject), patch.object(kernel, "drive", observe):
            try:
                result = service.analyze(query)
            except RuntimeError as exc:
                assert calls == ["A"] and len(service.memory) == 0
                if guarded:
                    assert type(exc) is RuntimeError and not walks
                    return str(exc)
                if fault in ("bool_int","int_float","signed_zero"):
                    assert not walks
                    assert str(exc) == (p10_2k_error(route) if route == "networkx"
                                        else "scipy_native_edge_occurrence_semantic_mismatch")
                    return "typed_projection_refusal"
                assert fault == "missing" and parity and len(walks) == 2
                assert type(exc).__name__ in ("BackendParityError","NativeAdapterParityError")
                return "parity_refused"
        assert calls == ["A"] and p10_2h1_retained(service.memory, result)
        expected = [1,2,3,4,0]
        native = {"missing":[1,3,4,0], "swap":[2,1,3,4,0]}.get(fault, expected)
        assert walks == ([native,expected] if parity else [native])
        counts = result.metadata["backend_analysis_execution"]
        assert counts["parity_verified_walks"] == int(parity)
        assert counts["native_adjacency_lookups"] == 1
        assert counts["native_edge_occurrences_read"] == len(native)
        fields = result.to_dict()
        fields.pop("metadata")
        return hashlib.sha256(json.dumps(fields,sort_keys=True).encode()).hexdigest()
    finally:
        service.engine.close()
        assert encode_working_graph(graph) == raw


def test_p10_2a_typed_order_and_completeness(record_testsuite_property):
    rows = tree_rows()
    previous = p10_2a_predecessor_rows(rows)
    m = p10_2a_manifest()
    assert m["originals"] == P10_2A_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2b_predecessor_rows(rows)) == m["expected"][2] == 3073
    assert blob_id((ROOT/P10_2A_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_2A_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "afc65877906f2339e9f55070e4fd8e820a72ec24"
    assert m["accepted"]["github_run_id"] == "51999069762"
    assert receipt["prior_sha256"] == p10_2_manifest()["previous"]["sha256"]
    assert receipt["C03"] == "OPEN_TYPED_AND_ORDER_GAPS" and receipt["authority"] == "HOLD"
    reference = p10_2a_probe("reference", True, "clean", False)
    candidate = {"clean":reference, "other_group":reference, "bool_int":"payload",
                 "int_float":"payload", "signed_zero":"payload", "swap":"tie_order",
                 "missing":"incomplete", "duplicate":"occurrence", "foreign":"occurrence",
                 "bool_id":"occurrence"}
    matrix = {}
    for route in ("networkx","scipy"):
        controls = receipt["routes"][route]["controls"]
        assert controls["type"]["private_records"] == controls["swap"]["private_records"] == 1
        for parity in (True,False):
            baseline = dict.fromkeys(("clean","other_group","swap"),reference)
            baseline.update(dict.fromkeys(("bool_int","int_float","signed_zero"),"typed_projection_refusal"))
            baseline["missing"] = "parity_refused" if parity else reference
            for guarded, expected in ((False,baseline),(True,candidate)):
                outcomes = {k:p10_2a_probe(route,parity,k,guarded) for k in expected}
                assert outcomes == expected
                matrix[f"{route}/parity={parity}/guard={guarded}"] = outcomes
    assert sum(map(len,matrix.values())) == 68
    record_testsuite_property("p10_2a_typed_order_and_completeness", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"],
        "reference":reference, "matrix":matrix, "C03":"TEST_ONLY_OUTGOING_CANDIDATE",
        "operational_publication":False, "qualification_status":receipt["qualification_status"],
        "residual_status":receipt["residual_status"], "other_residuals":receipt["other_residuals"],
        "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_2b_guard(graph):
    from graph_engine.model.snapshot_integrity import freeze_ordered, equal_ordered
    index = {}
    def payload(edge):
        return [edge.source_id, edge.target_id, edge.relation_type, edge.attributes, edge.metadata]
    for i,edge in enumerate(graph.edges):
        tie = (edge.source_id, edge.target_id, edge.relation_type)
        item = tie, freeze_ordered(payload(edge))
        for node,side in ((edge.source_id,"outgoing"),(edge.target_id,"incoming")):
            index.setdefault((node,side), {})[i] = item
            index.setdefault((node,"both"), {})[i] = item

    def check(node, direction, records):
        if direction not in ("outgoing","incoming","both"):
            raise RuntimeError("direction")
        expected = index.get((node,direction), {})
        seen, last = set(), {}
        for record in records:
            i = record.occurrence_id
            if type(i) is not int or i not in expected or i in seen:
                raise RuntimeError("occurrence")
            tie, witness = expected[i]
            if not equal_ordered(payload(record), witness):
                raise RuntimeError("payload")
            if i <= last.get(tie,-1):
                raise RuntimeError("tie_order")
            seen.add(i)
            last[tie] = i
        if len(seen) != len(expected):
            raise RuntimeError("incomplete")
    return check


def p10_2b_run(route, parity, case, fault=None, guarded=True, reuse=False):
    from contextlib import ExitStack
    from dataclasses import replace
    from unittest.mock import patch
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.model.versioned_snapshot import encode_working_graph
    from graph_engine.algorithms import bounded_traversal as kernel

    direction, options, expected, stop, hits = case
    graph = SemanticGraph([SemanticNode(k,"item") for k in "ABCD"], [
        SemanticEdge(u,v,"OTHER" if i==5 else "LINK", {"v":[True]}, {"z":-0.0})
        for i,(u,v) in enumerate(("AA","BA","BA","AB","AB","CA","AC","DB","BD"))])
    raw = encode_working_graph(graph)
    query = GraphQuery("p102b",QueryType.DEPENDENCY,("A",),
                       {"direction":direction,"relation_types":["LINK"],**options})
    check = None if reuse else p10_2b_guard(graph)
    service = SemanticGraphAnalysisService(graph, traversal_backend=route, verify_backend_parity=parity)
    drive = kernel.drive
    walks, reads = [], []

    def observe(*args):
        state = drive(*args)
        walks.append([s.incidence.token for s in state.steps])
        assert state.stop_reason == stop
        return state

    def adjacent(node, side):
        assert side.value == direction
        rows = list(real(node,side))
        pos = {r.occurrence_id:i for i,r in enumerate(rows)}
        reads.append([node,sorted(pos)])
        if node == "A":
            if fault == "loop":
                rows.append(rows[pos[0]])
            elif fault == "swap":
                a,b = pos[1],pos[2]
                rows[a], rows[b] = rows[b], rows[a]
            elif fault == "typed":
                rows[pos[1]] = replace(rows[pos[1]],attributes={"v":[1]})
            elif fault == "foreign":
                rows[pos[1]] = replace(rows[pos[1]],occurrence_id=3)
            elif fault in ("filtered","beyond_limit"):
                rows.pop(pos[5 if fault=="filtered" else 6])
        if node == "B" and fault == "second_hop":
            rows.pop(pos[7])
        if guarded:
            check(node,side.value,rows)
        return iter(rows) if route=="networkx" else tuple(rows)

    try:
        with ExitStack() as stack:
            stack.enter_context(patch.object(kernel,"drive",observe))
            if route != "reference":
                adapter = service.engine.traversal_engine.adapter
                real = adapter.iter_adjacent_edge_occurrences
                if reuse:
                    check = p10_2c_reuse(service.engine.traversal_engine, route)
                stack.enter_context(patch.object(adapter,"iter_adjacent_edge_occurrences",adjacent))
            try:
                result = service.analyze(query)
            except RuntimeError as exc:
                assert fault and guarded and type(exc) is RuntimeError
                assert len(service.memory)==0 and not walks
                assert reads[-1][0] == ("B" if fault=="second_hop" else "A")
                return str(exc)
        assert not fault or not guarded
        assert walks == [expected] * (2 if parity and route!="reference" else 1)
        assert result.discovered_entities == tuple(hits)
        assert result.metadata["stop_reason"] == stop and result.metadata["truncated"] == (stop is not None)
        assert result.metadata["examined_edges"] == len(expected)
        assert p10_2h1_retained(service.memory, result)
        fields = result.to_dict()
        meta = fields["metadata"]
        if route != "reference":
            counts = meta["backend_analysis_execution"]
            assert meta["computation_backend"] == route and counts["walks_succeeded"] == 1
            assert counts["parity_verified_walks"] == int(parity)
            assert counts["native_adjacency_lookups"] == len(reads)
            assert counts["native_edge_occurrences_read"] == sum(len(ids) for _,ids in reads)-int(bool(fault))
            first = {"outgoing":[0,3,4,6], "incoming":[0,1,2,5], "both":list(range(7))}
            oracle = [["A",first[direction]]]
            if options.get("max_depth")==2:
                oracle.extend([["B",[1,2,3,4,7,8]],["C",[5,6]]])
            assert reads == oracle
        fields["metadata"] = {k:v for k,v in meta.items() if not k.startswith("backend_") and k != "computation_backend"}
        return hashlib.sha256(json.dumps(fields,sort_keys=True).encode()).hexdigest()
    finally:
        service.engine.close()
        assert encode_working_graph(graph)==raw


def p10_2b_matrix(reuse=False):
    cases = {
        "out":("outgoing",{},[0,3,4,6],None,"BC"),
        "in":("incoming",{},[0,1,2],None,"B"),
        "both":("both",{},[0,3,4,1,2,6],None,"BC"),
        "other":("both",{"relation_types":["OTHER"]},[5],None,"C"),
        "none":("both",{"relation_types":["ABSENT"]},[],None,""),
        "steps":("both",{"max_traversal_steps":2},[0,3],"max_traversal_steps","B"),
        "exact":("both",{"max_traversal_steps":6},[0,3,4,1,2,6],None,"BC"),
        "visited":("both",{"max_visited_nodes":2},[0,3,4,1,2,6],"max_visited_nodes","B"),
        "depth":("both",{"max_depth":2},[0,3,4,1,2,6,3,4,1,2,8,7,6],None,"BCD"),
    }
    faults = {"loop":("both","occurrence"),"swap":("in","tie_order"),"typed":("in","payload"),
              "foreign":("in","occurrence"),"filtered":("in","incomplete"),
              "beyond_limit":("steps","incomplete"),"second_hop":("depth","incomplete")}
    ref = {k:p10_2b_run("reference",False,v) for k,v in cases.items()}
    matrix = {}
    for route in ("networkx","scipy"):
        for parity in (False,True):
            normal = {k:p10_2b_run(route,parity,v,reuse=reuse) for k,v in cases.items()}
            assert normal == ref
            refused = {}
            for fault,(name,reason) in faults.items():
                refused[fault] = p10_2b_run(route,parity,cases[name],fault,reuse=reuse)
                assert refused[fault] == reason
            for fault in ("filtered","beyond_limit"):
                name = faults[fault][0]
                assert p10_2b_run(route,parity,cases[name],fault,False) == ref[name]
            matrix[f"{route}/{parity}"] = {"normal":normal,"refused":refused,
                                          "hidden_omissions":["filtered","beyond_limit"]}
    return matrix


def test_p10_2b_directional_projection(record_testsuite_property):
    rows = tree_rows()
    previous = p10_2b_predecessor_rows(rows)
    m = p10_2b_manifest()
    assert m["originals"] == P10_2B_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2c_predecessor_rows(rows)) == m["expected"][2] == 3075
    assert blob_id((ROOT/P10_2B_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_2B_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "a2a8d305ac4ea908cde410a1d0eef43ab804cb2b"
    assert m["accepted"]["github_run_id"] == "52043584743"
    assert receipt["prior_sha256"] == p10_2a_manifest()["previous"]["sha256"]
    assert receipt["C03"] == "TEST_ONLY_OUTGOING_CANDIDATE" and receipt["authority"] == "HOLD"
    assert sum(map(len,receipt["matrix"].values())) == 68
    for route in ("networkx","scipy"):
        assert receipt["matrix"][route+"/parity=False/guard=False"]["missing"] == receipt["reference"]
        assert receipt["matrix"][route+"/parity=True/guard=False"]["missing"] == "parity_refused"
    matrix = p10_2b_matrix()
    assert len(matrix) == 4
    record_testsuite_property("p10_2b_directional_projection", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"], "matrix":matrix,
        "C03":"TEST_ONLY_DIRECTIONAL_CANDIDATE", "operational_publication":False,
        "qualification_status":receipt["qualification_status"], "residual_status":receipt["residual_status"],
        "other_residuals":receipt["other_residuals"], "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_2c_reuse(traversal, route):
    """Test-only reuse for a stable, already validated native traversal."""
    from graph_engine.model.snapshot_integrity import equal_ordered
    if route == "networkx":
        from audit_engine.semantic_audit.graph.backend.networkx_traversal import _p6e_matches as matches
        captured = traversal._p6e_witness
    elif route == "scipy":
        from audit_engine.semantic_audit.graph.backend.adapter_traversal import _p6f4c_matches as matches
        captured = traversal._p6f4c_witness
    else:
        raise ValueError("unsupported route")
    for graph in (traversal._caller_graph, traversal.graph):
        if not matches(graph, captured, traversal._source_fingerprint):
            raise ValueError("reuse unavailable")
    edges = dict(captured[1][1])["edges"][1]
    counts = {}
    if len(edges) != len(traversal._edge_occurrences):
        raise ValueError("occurrence length")
    for i,edge in enumerate(traversal._edge_occurrences):
        if edge is not traversal.graph.edges[i]:
            raise ValueError("occurrence binding")
        src, dst = edge.source_id, edge.target_id
        counts.setdefault(src,[0,0,0])[0] += 1
        counts.setdefault(dst,[0,0,0])[1] += 1
        if src == dst:
            counts[src][2] += 1

    def check(node, direction, records):
        out, inc, loops = counts.get(node,(0,0,0))
        size = {"outgoing":out, "incoming":inc, "both":out+inc-loops}[direction]
        seen, last = set(), {}
        for record in records:
            i = record.occurrence_id
            if type(i) is not int or i < 0 or i >= len(edges) or i in seen:
                raise RuntimeError("occurrence")
            expected = dict(edges[i][1])
            src, dst = expected["source"][1], expected["target"][1]
            if not ((direction != "incoming" and node == src) or
                    (direction != "outgoing" and node == dst)):
                raise RuntimeError("occurrence")
            payload = {"source":record.source_id,"target":record.target_id,
                       "relation":record.relation_type,"attributes":record.attributes,
                       "metadata":record.metadata}
            if not equal_ordered(payload, edges[i]):
                raise RuntimeError("payload")
            tie = (src,dst,record.relation_type)
            if i <= last.get(tie,-1):
                raise RuntimeError("tie_order")
            seen.add(i)
            last[tie] = i
        if len(seen) != size:
            raise RuntimeError("incomplete")
    return check


def p10_2c_compatibility(route):
    from unittest.mock import patch
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.contracts.traversal import TraversalDirection
    from dataclasses import replace
    results = []
    for value in ([True], (True,)):
        graph = SemanticGraph([SemanticNode(k,"item") for k in "ABC"], [
            SemanticEdge("A","B","LINK",{"data":value}),SemanticEdge("C","A","LINK")])
        service = SemanticGraphAnalysisService(graph, traversal_backend=route)
        t = service.engine.traversal_engine
        try:
            if type(value) is tuple:
                with pytest.raises(ValueError):
                    p10_2c_reuse(t,route)
                result = service.analyze(GraphQuery("legacy",QueryType.STRUCTURAL,("A",)))
                assert result.discovered_entities == ("B",)
                results.append("tuple_legacy_only")
                continue
            check = p10_2c_reuse(t,route)
            attr = "_p6e_witness" if route == "networkx" else "_p6f4c_witness"
            with patch.object(t,attr,None):
                with pytest.raises(ValueError):
                    p10_2c_reuse(t,route)
            results.append("missing_witness")
            with patch.object(t,"_edge_occurrences",tuple(reversed(t._edge_occurrences))):
                with pytest.raises(ValueError):
                    p10_2c_reuse(t,route)
            results.append("permuted_binding")
            graph.edges.reverse()
            with pytest.raises(ValueError):
                p10_2c_reuse(t,route)
            graph.edges.reverse()
            results.append("caller_reordered")
            row = next(iter(t.adapter.iter_adjacent_edge_occurrences("A",TraversalDirection.OUTGOING)))
            t._edge_occurrences[0].attributes["data"][0] = 1
            forged = replace(row, attributes={"data":[1]})
            assert forged.attributes == t.graph.edges[0].attributes
            with pytest.raises(RuntimeError):
                check("A","outgoing",[forged])
            with pytest.raises(ValueError):
                p10_2c_reuse(t,route)
            results.append("canonical_drift")
        finally:
            service.engine.close()
    return results


def p10_2c_cost(route, size, measure=False):
    """Optional isolated local measurement. CI only asserts structural properties."""
    import inspect
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.contracts.traversal import TraversalDirection
    graph = SemanticGraph([SemanticNode(str(i),"item") for i in range(32)], [
        SemanticEdge(str(i%32), str((i+i//32)%32),"LINK",{"n":[i, True]}, {"v":-0.0})
        for i in range(size)])
    service = SemanticGraphAnalysisService(graph, traversal_backend=route)
    try:
        t = service.engine.traversal_engine
        records = list(t.adapter.iter_adjacent_edge_occurrences("0",TraversalDirection.BOTH))
        factories = {"detached":lambda:p10_2b_guard(graph),"reuse":lambda:p10_2c_reuse(t,route)}
        guards = {k:factory() for k,factory in factories.items()}
        for check in guards.values():
            check("0","both",records)
        detached = inspect.getclosurevars(guards["detached"]).nonlocals["index"]
        reused = inspect.getclosurevars(guards["reuse"]).nonlocals
        captured = t._p6e_witness if route=="networkx" else t._p6f4c_witness
        assert reused["edges"] is dict(captured[1][1])["edges"][1]
        entries = sum(map(len,detached.values()))
        loops = sum(e.source_id==e.target_id for e in graph.edges)
        assert entries == 4*size-loops and len(reused["counts"]) == 32
        assert sum(sum(c[:2]) for c in reused["counts"].values()) == 2*size
        result = {"edges":size,"loops":loops,"detached_entries":entries,"count_slots":96,
                  "rows_checked":len(records),"shared_witness":True}
        if measure:
            import gc, statistics, time, tracemalloc
            if tracemalloc.is_tracing():
                raise RuntimeError("run in isolated interpreter")
            for name, factory in factories.items():
                samples = []
                for _ in range(7):
                    gc.collect()
                    start = time.perf_counter_ns()
                    guard = factory()
                    build = time.perf_counter_ns()-start
                    start = time.perf_counter_ns()
                    for _ in range(20):
                        guard("0","both",records)
                    lookup = (time.perf_counter_ns()-start)/20
                    del guard
                    gc.collect()
                    tracemalloc.start()
                    try:
                        guard = factory()
                        gc.collect()
                        retained, peak = tracemalloc.get_traced_memory()
                    finally:
                        tracemalloc.stop()
                    del guard
                    samples.append((build,lookup,retained,peak))
                result[name] = [round(statistics.median(c)) for c in zip(*samples)]
        return result
    finally:
        service.engine.close()


def test_p10_2c_cost_and_reuse(record_testsuite_property):
    rows = tree_rows()
    previous = p10_2c_predecessor_rows(rows)
    m = p10_2c_manifest()
    assert m["originals"] == P10_2C_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2d_predecessor_rows(rows)) == m["expected"][2] == 3077
    assert blob_id((ROOT/P10_2C_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_2C_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "0c9efb9dd139b6ce94f1e20cbe5a071f71c2aed6"
    assert m["accepted"]["github_run_id"] == "52047986465"
    assert receipt["prior_sha256"] == p10_2b_manifest()["previous"]["sha256"]
    assert receipt["C03"] == "TEST_ONLY_DIRECTIONAL_CANDIDATE" and receipt["authority"] == "HOLD"
    matrix = p10_2b_matrix(reuse=True)
    assert matrix == receipt["matrix"]
    compatibility, costs = {}, {}
    for route in ("networkx","scipy"):
        compatibility[route] = p10_2c_compatibility(route)
        costs[route] = [p10_2c_cost(route,n) for n in (128,1024)]
        expected = [{k:v for k,v in row.items() if k not in ("detached","reuse")}
                    for row in m["local_measurements"][route]]
        assert costs[route] == expected
    record_testsuite_property("p10_2c_cost_and_reuse", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"], "matrix":matrix,
        "compatibility":compatibility, "structural_cost":costs,
        "C03":"TEST_ONLY_REUSE_CONDITIONAL", "operational_publication":False,
        "qualification_status":receipt["qualification_status"], "residual_status":receipt["residual_status"],
        "other_residuals":receipt["other_residuals"], "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_2e_binding(service, route):
    """Test-only bridge bound immediately after construction, before any queries."""
    t = service.engine.traversal_engine
    if route == "networkx":
        from audit_engine.semantic_audit.graph.backend.networkx_traversal import _p6e_matches as matches
        field = "_p6e_witness"
    elif route == "scipy":
        from audit_engine.semantic_audit.graph.backend.adapter_traversal import _p6f4c_matches as matches
        field = "_p6f4c_witness"
    else:
        raise ValueError("route")
    baseline = getattr(t, field, None)
    if baseline is None:
        return None  # No independent ordered baseline. Leave legacy admission untouched.
    digest, caller, canonical = t._source_fingerprint, t._caller_graph, t.graph
    adapter, occurrences = t.adapter, t._edge_occurrences

    def validate():
        current = getattr(t, field, None)
        if (service.engine.traversal_engine is not t or t.adapter is not adapter
                or t._source_fingerprint != digest or t._caller_graph is not caller
                or t.graph is not canonical or t._edge_occurrences is not occurrences
                or (current is not None and current is not baseline)
                or not all(matches(g, baseline, digest) for g in (caller, canonical))
                or len(occurrences) != len(canonical.edges)
                or any(a is not b for a,b in zip(occurrences, canonical.edges))):
            raise ValueError("stale binding")
        return "detached" if current is None else "reuse"

    validate()
    return validate, adapter, lambda mode: (
        p10_2c_reuse(t, route) if mode == "reuse" else p10_2b_guard(canonical))


def p10_2e_owner(service, route):
    """Test prototype. Only the owner receives the invalidation operation."""
    from contextlib import contextmanager
    from collections import namedtuple
    binding = p10_2e_binding(service, route)
    if binding is None:
        return None
    validate, adapter, factory = binding
    View = namedtuple("View", ["mode", "check"])
    closed = False
    active = None

    def invalidate():
        nonlocal closed, active
        closed, active = True, None

    @contextmanager
    def acquire():
        nonlocal active
        if closed or active is not None:
            raise RuntimeError("unavailable")
        token = active = object()
        try:
            mode = validate()
            guard = factory(mode)

            failed = False

            def current():
                if failed or active is not token:
                    raise RuntimeError("expired")
                if validate() != mode:
                    raise ValueError("mode changed")

            def check(node, direction, records):
                nonlocal failed
                try:
                    current()
                    guard(node, direction, records)
                    current()
                except Exception:
                    failed = True
                    raise

            yield View(mode, check)
            current()
        finally:
            guard = None
            active = None

    return acquire, invalidate, adapter


def p10_2e_session(service, route):
    from unittest.mock import patch
    owner = p10_2e_owner(service, route)
    if owner is None:
        return None
    acquire, _, adapter = owner

    def analyze(query):
        reads = []
        real = adapter.iter_adjacent_edge_occurrences
        with acquire() as view:
            def checked(node, side):
                records = list(real(node, side))
                view.check(node, side.value, records)
                reads.append(len(records))
                return records

            with patch.object(adapter, "iter_adjacent_edge_occurrences", checked):
                result = service.analyze(query)
        return result, view.mode, reads
    return analyze


def p10_2d_session(service, route):
    from unittest.mock import patch
    binding = p10_2e_binding(service, route)
    if binding is None:
        return None
    validate, adapter, factory = binding

    def analyze(query):
        mode = validate()
        check = factory(mode)
        real = adapter.iter_adjacent_edge_occurrences
        reads = []

        def checked(node, side):
            records = list(real(node, side))
            check(node, side.value, records)
            reads.append(len(records))
            return records

        with patch.object(adapter, "iter_adjacent_edge_occurrences", checked):
            result = service.analyze(query)
        if validate() != mode:
            raise ValueError("mode changed")
        return result, mode, reads
    return analyze


def p10_2d_probe(route, parity, session=p10_2d_session):
    from unittest.mock import patch
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge

    query = GraphQuery("repeat", QueryType.STRUCTURAL, ("A",))
    def create(value):
        graph = SemanticGraph([SemanticNode(k,"item") for k in "ABC"], [
            SemanticEdge("A","B","LINK",{"data":value}), SemanticEdge("C","A","LINK")])
        return SemanticGraphAnalysisService(graph, traversal_backend=route, verify_backend_parity=parity)

    service = create((True,))
    try:
        assert session(service, route) is None
        assert service.analyze(query).discovered_entities == ("B",)
    finally:
        service.engine.close()

    service = create([True])
    try:
        t = service.engine.traversal_engine
        field = "_p6e_witness" if route == "networkx" else "_p6f4c_witness"
        witness = getattr(t,field)
        run = session(service, route)
        sequence, refusals = [], []
        def valid(mode):
            result, actual, reads = run(query)
            assert mode == actual and reads and sum(reads) == 1
            assert result.discovered_entities == ("B",)
            sequence.append(actual)
        def stale(label):
            with patch.object(service,"analyze",side_effect=AssertionError("late rejection")):
                with pytest.raises(ValueError) as err:
                    run(query)
                assert str(err.value) == "stale binding"
            refusals.append(label)
        valid("reuse")
        valid("reuse")
        for mode, value in (("reuse",witness), ("detached",None)):
            with patch.object(t,field,value):
                if value is None:
                    assert session(service,route) is None
                valid(mode)
                with patch.object(t.adapter,"iter_adjacent_edge_occurrences",return_value=iter(())):
                    with pytest.raises(RuntimeError) as err:
                        run(query)
                    assert str(err.value) == "incomplete"
                refusals.append(mode+"/omission")
                for name,graph in (("caller",t._caller_graph),("canonical",t.graph)):
                    graph.edges[0].attributes["data"][0] = 1
                    stale(mode+"/"+name)
                    graph.edges[0].attributes["data"][0] = True
                with patch.object(t,"_edge_occurrences",tuple(reversed(t._edge_occurrences))):
                    stale(mode+"/occurrences")
                real = service.analyze
                def late(q):
                    result = real(q)
                    t._caller_graph.edges.reverse()
                    return result
                with patch.object(service,"analyze",late):
                    with pytest.raises(ValueError) as err:
                        run(query)
                    assert str(err.value) == "stale binding"
                t._caller_graph.edges.reverse()
                refusals.append(mode+"/late")
                valid(mode)
        with patch.object(t,field,tuple(list(witness))):
            stale("replacement")
        valid("reuse")
        return {"calls":sequence,"refused":refusals,"unbound":"legacy_only"}
    finally:
        service.engine.close()


def test_p10_2d_repeated_calls(record_testsuite_property):
    rows = tree_rows()
    previous = p10_2d_predecessor_rows(rows)
    m = p10_2d_manifest()
    assert m["originals"] == P10_2D_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2e_predecessor_rows(rows)) == m["expected"][2] == 3079
    assert blob_id((ROOT/P10_2D_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_2D_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "0c0ceb8a487ebab52c7b9361dbc7d45bd9084ac9"
    assert m["accepted"]["github_run_id"] == "52050520704"
    assert receipt["prior_sha256"] == p10_2c_manifest()["previous"]["sha256"]
    assert receipt["C03"] == "TEST_ONLY_REUSE_CONDITIONAL" and receipt["authority"] == "HOLD"
    probes = {}
    for route in ("networkx","scipy"):
        for parity in (False,True):
            result = p10_2d_probe(route, parity)
            assert result["calls"] == ["reuse"]*4 + ["detached"]*2 + ["reuse"]
            assert len(set(result["refused"])) == 11
            probes[f"{route}/{parity}"] = result
    record_testsuite_property("p10_2d_repeated_calls", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"], "probes":probes,
        "C03":"TEST_ONLY_BOUND_SESSION", "operational_publication":False,
        "qualification_status":receipt["qualification_status"], "residual_status":receipt["residual_status"],
        "other_residuals":receipt["other_residuals"], "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_2e_lifetime(route):
    from unittest.mock import patch
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.contracts.traversal import TraversalDirection

    graph = SemanticGraph([SemanticNode(k,"item") for k in "AB"], [SemanticEdge("A","B","LINK")])
    service = SemanticGraphAnalysisService(graph, traversal_backend=route)
    engine = service.engine
    close = engine.close
    events = []
    try:
        acquire, invalidate, adapter = p10_2e_owner(service, route)
        rows = list(adapter.iter_adjacent_edge_occurrences("A",TraversalDirection.OUTGOING))
        assert len(rows) == 1
        args = ("A","outgoing",rows)
        with acquire() as first:
            assert first._fields == ("mode","check") and first.mode == "reuse"
            with pytest.raises(AttributeError):
                first.mode = "other"
            with pytest.raises(RuntimeError):
                with acquire():
                    raise AssertionError("nested grant")
            assert first.check(*args) is None
        events.extend(["immutable","exclusive"])
        with acquire() as second:
            with pytest.raises(RuntimeError):
                first.check(*args)
            second.check(*args)
        events.append("expired_after_success")
        with pytest.raises(RuntimeError) as err:
            with acquire() as failed:
                failed.check("A","outgoing",[])
        assert str(err.value) == "incomplete"
        with pytest.raises(RuntimeError):
            failed.check(*args)
        events.append("expired_after_error")
        with pytest.raises(RuntimeError) as err:
            with acquire() as caught:
                with pytest.raises(RuntimeError):
                    caught.check("A","outgoing",[])
                with pytest.raises(RuntimeError):
                    caught.check(*args)
        assert str(err.value) == "expired"
        events.append("caught_error_blocks_release")
        with pytest.raises(ValueError) as err:
            with acquire() as changed:
                graph.edges[0].attributes["changed"] = True
                changed.check(*args)
        assert str(err.value) == "stale binding"
        del graph.edges[0].attributes["changed"]
        with pytest.raises(RuntimeError):
            changed.check(*args)
        events.append("expired_after_drift")
        def close_owner():
            invalidate()
            events.append("revoked")
            close()
            events.append("closed")
        with patch.object(engine,"close",close_owner):
            with pytest.raises(RuntimeError) as err:
                with acquire() as live:
                    live.check(*args)
                    engine.close()
                    with pytest.raises(RuntimeError):
                        live.check(*args)
            assert str(err.value) == "expired"
        invalidate()
        with pytest.raises(RuntimeError):
            with acquire():
                raise AssertionError("grant after close")
        events.append("closed_owner_refused")
        return events
    finally:
        if "closed" not in events:
            close()


def test_p10_2e_read_only_snapshot(record_testsuite_property):
    rows = tree_rows()
    previous = p10_2e_predecessor_rows(rows)
    m = p10_2e_manifest()
    assert m["originals"] == P10_2E_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2f_predecessor_rows(rows)) == m["expected"][2] == 3081
    assert blob_id((ROOT/P10_2E_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_2E_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "1ef08f341fcd3bb4aecb8f904d7cf654f7acd3c8"
    assert m["accepted"]["github_run_id"] == "52051902485"
    assert receipt["prior_sha256"] == p10_2d_manifest()["previous"]["sha256"]
    assert receipt["C03"] == "TEST_ONLY_BOUND_SESSION" and receipt["authority"] == "HOLD"
    probes, lifetime = {}, {}
    for route in ("networkx","scipy"):
        lifetime[route] = p10_2e_lifetime(route)
        assert lifetime[route] == ["immutable","exclusive","expired_after_success",
            "expired_after_error","caught_error_blocks_release","expired_after_drift",
            "revoked","closed","closed_owner_refused"]
        for parity in (False,True):
            probes[f"{route}/{parity}"] = p10_2d_probe(route, parity, p10_2e_session)
    assert probes == receipt["probes"]
    record_testsuite_property("p10_2e_read_only_snapshot", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"], "probes":probes,
        "lifetime":lifetime, "C03":"TEST_ONLY_SCOPED_VIEW", "operational_publication":False,
        "qualification_status":receipt["qualification_status"], "residual_status":receipt["residual_status"],
        "other_residuals":receipt["other_residuals"], "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_2f_service(route, size):
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    graph = SemanticGraph([SemanticNode(str(i),"item") for i in range(size)], [
        SemanticEdge(str(i),str((i+1)%size),"LINK",{"data":[True]}) for i in range(size)])
    return SemanticGraphAnalysisService(graph, traversal_backend=route, verify_backend_parity=False)


def p10_2f_cost(route, size, depth):
    import sys
    from graph_engine.model import snapshot_integrity as integrity
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType

    query = GraphQuery("growth",QueryType.DEPENDENCY,("0",),
                       {"direction":"outgoing","max_depth":depth,"relation_types":["LINK"]})
    original = integrity.matches_witness
    counts = {}
    for name, factory in (("native",None), ("boundary",p10_2d_session), ("strict",p10_2e_session)):
        service = p10_2f_service(route,size)
        try:
            t = service.engine.traversal_engine
            run = factory(service,route) if factory else None
            if factory:
                assert run is not None
            hits = [0,0,0]
            local = []
            prior = sys.getprofile()
            def counted(frame,event,arg):
                if event == "return" and frame.f_code is original.__code__:
                    graph = frame.f_locals["graph"]
                    assert arg is True
                    source = frame.f_back
                    if source.f_code.co_name == "_p6e_matches":
                        if source.f_back.f_code.co_name == "_assert_source_unchanged":
                            if source.f_back.f_back.f_code.co_name == "_candidate_edges":
                                local.append(1)
                    hits[0 if graph is t._caller_graph else 1 if graph is t.graph else 2] += 1
            try:
                sys.setprofile(counted)
                if factory:
                    result, mode, reads = run(query)
                    assert mode == "reuse" and reads == [1]*depth
                else:
                    result = service.analyze(query)
            finally:
                sys.setprofile(prior)
            assert set(result.discovered_entities) == {str(i) for i in range(1,depth+1)}
            assert len(local) == (2*depth if route == "networkx" else 0)
            counts[name] = hits
        finally:
            service.engine.close()
    native = 9+depth if route == "networkx" else 10
    assert counts["native"] == [native,native,0]
    assert counts["boundary"][2] == counts["strict"][2] == 0
    for side in range(2):
        assert counts["boundary"][side] - counts["native"][side] == 3
        assert counts["strict"][side] - counts["boundary"][side] == 2*depth
    return {"nodes":size,"edges":size,"neighborhoods":depth,"matches":counts,
            "extra_strict_edge_comparisons":4*depth*size}


def p10_2f_drift(route, mode, target, fault):
    """Schedule controlled mutations around a real adapter batch, outside service dispatch."""
    from contextlib import contextmanager
    from graph_engine.contracts.traversal import TraversalDirection
    service = p10_2f_service(route,8)
    try:
        t = service.engine.traversal_engine
        graph = t._caller_graph if target == "caller" else t.graph
        data = graph.edges[-1].attributes["data"]
        if mode == "strict":
            acquire, _, adapter = p10_2e_owner(service,route)
        else:
            validate, adapter, factory = p10_2e_binding(service,route)
            @contextmanager
            def acquire():
                from types import SimpleNamespace
                initial = validate()
                yield SimpleNamespace(check=factory(initial))
                assert validate() == initial
        stage = "entry"
        try:
            with acquire() as view:
                rows = list(adapter.iter_adjacent_edge_occurrences("0",TraversalDirection.OUTGOING))
                assert len(rows) == 1
                if fault == "omission":
                    rows.clear()
                else:
                    assert data[0] is True
                    data[0] = 1
                    if fault == "between":
                        data[0] = True
                stage = "batch"
                view.check("0","outgoing",rows)
                if fault == "across":
                    data[0] = True
                stage = "exit"
        except (ValueError, RuntimeError) as err:
            assert str(err) == ("incomplete" if fault == "omission" else "stale binding")
            return stage
        return "missed"
    finally:
        service.engine.close()


def test_p10_2f_verification_growth(record_testsuite_property):
    rows = tree_rows()
    previous = p10_2f_predecessor_rows(rows)
    m = p10_2f_manifest()
    assert m["originals"] == P10_2F_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2g_predecessor_rows(rows)) == m["expected"][2] == 3083
    assert blob_id((ROOT/P10_2F_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_2F_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "358b3f6359b0ae6fe7cadd1cf9d2d7b3e9fb7969"
    assert m["accepted"]["github_run_id"] == "52056243453"
    assert receipt["prior_sha256"] == p10_2e_manifest()["previous"]["sha256"]
    assert receipt["C03"] == "TEST_ONLY_SCOPED_VIEW" and receipt["authority"] == "HOLD"
    costs, drift = {}, {}
    for route in ("networkx","scipy"):
        costs[route] = [p10_2f_cost(route,n,k) for n in (16,64) for k in (1,4,8)]
        for mode in ("strict","boundary"):
            for target in ("caller","canonical"):
                result = {f:p10_2f_drift(route,mode,target,f)
                          for f in ("omission","persistent","across","between")}
                assert result == {"omission":"batch","between":"missed",
                                  "persistent":"batch" if mode == "strict" else "exit",
                                  "across":"batch" if mode == "strict" else "missed"}
                drift[f"{route}/{mode}/{target}"] = result
    record_testsuite_property("p10_2f_verification_growth", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"],
        "costs":costs, "drift":drift, "C03":"BOUNDARY_REDUCTION_UNQUALIFIED",
        "operational_publication":False, "qualification_status":receipt["qualification_status"],
        "residual_status":receipt["residual_status"], "other_residuals":receipt["other_residuals"],
        "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_2g_seed():
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.model.versioned_snapshot import SnapshotRegistry, encode_working_graph
    raw = encode_working_graph(SemanticGraph([SemanticNode(k,"item") for k in "ABC"], [
        SemanticEdge("A","B","LINK",{"data":[True]}), SemanticEdge("B","C","LINK")]))
    return SnapshotRegistry().open("p102g",raw)


def p10_2g_transitions():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from graph_engine.model.versioned_snapshot import SnapshotRefusal, encode_working_graph
    owner = p10_2g_seed()
    first = owner.capture()
    token, work = owner.checkout()
    foreign = p10_2g_seed().capture().version
    assert token is first.version and token == foreign and token is not foreign
    work.edges[0].attributes["data"][0] = 1
    raw = encode_working_graph(work)
    assert raw != first.raw and owner.capture() is first
    def refuse(parent, revision, payload, reason):
        before = owner.capture()
        with pytest.raises(SnapshotRefusal) as err:
            owner.commit(parent,revision,payload)
        assert str(err.value) == reason and owner.capture() is before
    refuse(foreign,1,raw,"stale or foreign expected token")
    refuse(token,2,raw,"revision must be next")
    changed = owner.commit(token,1,raw)
    assert owner.commit(token,1,raw) is changed
    refuse(token,1,first.raw,"conflicting retry")
    restored = owner.commit(changed.version,2,first.raw)
    assert restored.raw == first.raw and restored.version.digest == token.digest
    assert restored.version is not token and restored.version.revision == 2
    refuse(token,3,raw,"stale or foreign expected token")
    # Coordinate two different writes against the same captured version.
    work.edges[0].attributes["data"][0] = False
    alternate = encode_working_graph(work)
    assert alternate != raw
    barrier = Barrier(2,timeout=10)
    def write(payload):
        barrier.wait()
        try:
            return owner.commit(restored.version,3,payload)
        except SnapshotRefusal as exc:
            assert str(exc) == "conflicting retry"
            return None
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(write,[raw,alternate]))
    assert results.count(None) == 1
    winner = owner.capture()
    assert any(item is winner for item in results)
    assert winner.version.revision == 3 and winner.raw in (raw,alternate)
    return {"revisions":[token.revision,changed.version.revision,restored.version.revision,3],
            "equal_digest_after_restore":True,"idempotent_retry":True,
            "refused":["foreign","skipped","conflicting","stale"],"concurrent_winners":1}


def p10_2g_surface(route):
    from graph_engine.model.versioned_snapshot import encode_working_graph
    from graph_engine.model.semantic_graph import SemanticEdge
    from graph_engine.contracts.traversal import TraversalDirection
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType

    owner = p10_2g_seed()
    first = owner.capture()
    token, caller = owner.checkout()
    alias = caller.edges[0].attributes["data"]
    service = SemanticGraphAnalysisService(caller,traversal_backend=route,verify_backend_parity=False)
    try:
        t = service.engine.traversal_engine
        assert t._caller_graph is caller and t.graph is not caller
        validate, adapter, factory = p10_2e_binding(service,route)
        check = factory(validate())
        def rows():
            return list(adapter.iter_adjacent_edge_occurrences("A",TraversalDirection.OUTGOING))
        def stable():
            assert owner.capture() is first and first.version is token
            assert encode_working_graph(owner.checkout()[1]) == first.raw
        def clean():
            stable()
            assert validate() == "reuse"
            check("A","outgoing",rows())
        clean()
        cases = []
        for name,graph in (("caller",caller),("canonical",t.graph)):
            nested = alias if name == "caller" else graph.edges[0].attributes["data"]
            for op in ("add_edge","reverse","nested","metadata"):
                if op == "add_edge":
                    graph.add_edge(SemanticEdge("C","A","LINK"))
                elif op == "reverse":
                    graph.edges.reverse()
                elif op == "nested":
                    nested[0] = 1
                else:
                    graph.nodes[0].metadata["extra"] = True
                assert encode_working_graph(graph) != first.raw
                stable()
                with pytest.raises(ValueError) as err:
                    validate()
                assert str(err.value) == "stale binding"
                if op == "add_edge":
                    graph.edges.pop()
                elif op == "reverse":
                    graph.edges.reverse()
                elif op == "nested":
                    nested[0] = True
                else:
                    del graph.nodes[0].metadata["extra"]
                clean()
                cases.append(name+"/"+op)
        if route == "networkx":
            payload = next(iter(t.native_graph["A"]["B"].values()))
        else:
            payload = adapter.metadata["edges"][0]
        payload["attributes"]["data"][0] = 1
        stable()
        assert validate() == "reuse"
        batch = rows()
        assert batch[0].attributes["data"][0] is not True
        with pytest.raises(RuntimeError) as err:
            check("A","outgoing",batch)
        assert str(err.value) == "payload"
        payload["attributes"]["data"][0] = True
        clean()
        # A committed change invalidates a latest-version request even when the
        # service's detached checkout remains internally consistent.
        query = GraphQuery("p102g",QueryType.STRUCTURAL,("A",))
        assert service.analyze(query).discovered_entities == ("B",)
        parent, work = owner.checkout()
        work.edges[0] = SemanticEdge("A","C","LINK")
        new = owner.commit(parent,1,encode_working_graph(work))
        assert owner.capture().version is not token and validate() == "reuse"
        assert service.analyze(query).discovered_entities == ("B",)
        fresh = SemanticGraphAnalysisService(owner.checkout()[1],traversal_backend=route,
                                             verify_backend_parity=False)
        try:
            assert fresh.analyze(query).discovered_entities == ("C",)
        finally:
            fresh.engine.close()
        restored = owner.commit(new.version,2,first.raw)
        assert restored.raw == first.raw and owner.capture().version is not token
        return {"outside_owner":cases,"projection":"row_only","old":"B","fresh":"C",
                "restored_revision":restored.version.revision}
    finally:
        service.engine.close()


def test_p10_2g_revision_ownership(record_testsuite_property):
    rows = tree_rows()
    previous = p10_2g_predecessor_rows(rows)
    m = p10_2g_manifest()
    assert m["originals"] == P10_2G_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2h_predecessor_rows(rows)) == m["expected"][2] == 3085
    assert blob_id((ROOT/P10_2G_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_2G_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "7fc61b3f89f2938c1a8d1b0ba7e1089e22677d99"
    assert m["accepted"]["github_run_id"] == "52057885726"
    assert receipt["prior_sha256"] == p10_2f_manifest()["previous"]["sha256"]
    assert receipt["C03"] == "BOUNDARY_REDUCTION_UNQUALIFIED" and receipt["authority"] == "HOLD"
    transitions = p10_2g_transitions()
    assert transitions["revisions"] == [0,1,2,3]
    surfaces = {route:p10_2g_surface(route) for route in ("networkx","scipy")}
    assert surfaces["networkx"] == surfaces["scipy"]
    assert len(set(surfaces["networkx"]["outside_owner"])) == 8
    record_testsuite_property("p10_2g_revision_ownership", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"],
        "transitions":transitions, "surfaces":surfaces, "C03":"REVISION_OWNED_COMMITS_ONLY",
        "operational_publication":False, "qualification_status":receipt["qualification_status"],
        "residual_status":receipt["residual_status"], "other_residuals":receipt["other_residuals"],
        "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def p10_2h_isolation(route, parity):
    from dataclasses import FrozenInstanceError
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.model.versioned_snapshot import SnapshotRegistry, encode_working_graph
    from graph_engine.contracts.traversal import TraversalDirection
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType

    shared = {"data":[True]}
    source = SemanticGraph([SemanticNode(k,"item") for k in "AB"], [
        SemanticEdge("A","B","LINK",shared,shared)])
    raw = encode_working_graph(source)
    owner = SnapshotRegistry().open("p102h",raw)
    baseline = owner.capture()
    with pytest.raises(TypeError):
        baseline.raw[0] = 0
    with pytest.raises(FrozenInstanceError):
        baseline.raw = b""
    with pytest.raises(FrozenInstanceError):
        baseline.version.revision = 8
    shared["data"][0] = 1
    assert source.edges[0].metadata["data"][0] is not True
    assert encode_working_graph(source) != raw
    _, graph = owner.checkout()
    _, twin = owner.checkout()
    assert graph.edges[0].attributes["data"] is not graph.edges[0].metadata["data"]
    service = SemanticGraphAnalysisService(graph, traversal_backend=route, verify_backend_parity=parity)
    try:
        t = service.engine.traversal_engine
        query = GraphQuery("isolation",QueryType.STRUCTURAL,("A",))
        result = service.analyze(query)
        assert result.discovered_entities == ("B",)
        assert t._edge_occurrences[0] is t.graph.edges[0]
        native = (next(iter(t.native_graph["A"]["B"].values())) if route == "networkx"
                  else t.adapter.metadata["edges"][0])
        def read():
            row, = t.adapter.iter_adjacent_edge_occurrences("A",TraversalDirection.OUTGOING)
            return row
        row, other = read(), read()
        paths = {}
        for attr in ("attributes","metadata"):
            for name,edge in (("caller",graph.edges[0]),("sibling",twin.edges[0]),
                              ("canonical",t.graph.edges[0]),("projection_input",t.adapter.semantic_graph.edges[0]),
                              ("row",row),("other_row",other)):
                paths[name+"/"+attr] = getattr(edge,attr)
            paths["native/"+attr] = native[attr]
            paths["evidence/"+attr] = result.evidence[0].provenance["edge_"+attr]
        for container in (list(paths.values()),[p["data"] for p in paths.values()]):
            assert len({id(x) for x in container}) == len(paths)
        for key,payload in paths.items():
            assert all(p["data"][0] is True for p in paths.values())
            payload["data"][0] = 1
            assert [name for name,p in paths.items() if p["data"][0] is not True] == [key]
            assert owner.capture() is baseline and encode_working_graph(owner.checkout()[1]) == raw
            payload["data"][0] = True
        assert service.analyze(query).to_dict() == result.to_dict()
        return {"paths":sorted(paths),"frozen_snapshot":True,"occurrence":"canonical_reference"}
    finally:
        service.engine.close()




def p10_2h1_sources():
    """Checked predecessors for shallow historical replay, separate from live tests."""
    m = p10_2h1_manifest()
    assert set(m["before"]) == set(m["after"]) == set(P10_2H1_SOURCES)
    sources = {}
    for path, record in m["before"].items():
        assert blob_id(p10_2k_prior(path)) == m["after"][path]
        raw = p9_2_decode(record, 2*1024*1024)
        assert blob_id(raw) == P10_2H1_ORIGINALS[path]
        sources[path] = raw
    return sources


def p10_2h1_prior(path):
    if path in P10_2H1_SOURCES:
        return p10_2h1_sources()[path]
    return p10_2k_prior(path)


def p10_2h1_historical_objects(rows):
    wanted = {oid for _, _, oid in rows}
    return {blob_id(b): b for b in (p10_7d_sources() | p10_4a_sources() | p10_3a_sources() | p10_2k1_sources() | p10_2k_sources() | p10_2h1_sources()).values() if blob_id(b) in wanted}


def p10_2h1_production():
    return {blob_id(raw):raw for path,raw in (p10_7d_sources() | p10_4a_sources() | p10_3a_sources() | p10_2k1_sources() | p10_2k_sources() | p10_2h1_sources()).items()
            if path.startswith("audit_engine/")}


def p10_2h1_retained(memory, result):
    stored = memory.get(result.analysis_id)
    return stored is not result and stored == result and stored.to_dict() == result.to_dict()


def p10_2h_memory(route):
    from copy import deepcopy
    from dataclasses import replace
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType

    _, graph = p10_2g_seed().checkout()
    service = SemanticGraphAnalysisService(graph, traversal_backend=route)
    try:
        query = GraphQuery("retention",QueryType.STRUCTURAL,("A",))
        result = service.analyze(query)
        key = result.analysis_id
        memory = service.memory
        def get():
            return memory.get(key,current_graph_fingerprint=result.graph_fingerprint)
        def data(item):
            return item.evidence[0].provenance["edge_attributes"]["data"]
        expected = deepcopy(result.to_dict())
        assert p10_2h1_retained(memory,result)
        assert memory.get(key,current_graph_fingerprint="different") is None
        exported = result.to_dict()
        exported["evidence"][0]["provenance"]["edge_attributes"]["data"][0] = False
        exported["parameters"]["relation_types"].append("OTHER")
        assert result.to_dict() == get().to_dict() == expected
        data(result)[0] = False
        result.parameters["relation_types"].append("OTHER")
        assert data(get())[0] is True and get().to_dict() == expected
        assert graph.edges[0].attributes["data"][0] is True
        assert service.engine.graph.edges[0].attributes["data"][0] is True
        assert service.analyze(query).to_dict() == expected
        with pytest.raises(ValueError) as err:
            memory.record(result)
        assert "Analysis identity collision" in str(err.value)
        historical = memory.get(key,current_graph_fingerprint="different",allow_stale=True)
        for reader in (get(),historical):
            assert reader.to_dict() == expected
            data(reader)[0] = False
            reader.parameters["relation_types"].append("OTHER")
            assert get().to_dict() == expected
        assert service.analyze(query).to_dict() == expected and len(memory) == 1
        obs = replace(result.observations[0],metadata={"nested":[1]})
        extra = replace(result,analysis_id="nested",observations=(obs,),metadata={"nested":[2]})
        memory.record(extra)
        copy = extra.to_dict()
        copy["metadata"]["nested"].clear()
        copy["observations"][0]["metadata"]["nested"].clear()
        assert extra.metadata["nested"] == [2] and obs.metadata["nested"] == [1]
        extra.metadata["nested"].clear()
        obs.metadata["nested"].clear()
        saved = memory.get("nested")
        assert saved.metadata["nested"] == [2] and saved.observations[0].metadata["nested"] == [1]
        return {"returned_write_retained":False,"retrieved_write_retained":False,
                "export_parameters_shared":False,"export_evidence_shared":False,
                "retry_collision":False,"conflict_refused":True,"nested_metadata_isolated":True}
    finally:
        service.engine.close()


def test_p10_2h_snapshot_isolation(record_testsuite_property):
    rows = tree_rows()
    previous = p10_2h_predecessor_rows(rows)
    m = p10_2h_manifest()
    assert m["originals"] == P10_2H_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2h1_predecessor_rows(rows)) == m["expected"][2] == 3087
    assert blob_id((ROOT/P10_2H_REPORT).read_bytes()) == m["report"] == {p:h for p,mode,h in rows}[P10_2H_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "e04deaad8284a01dcd55ca994a82f18d79b1bdb8"
    assert m["accepted"]["github_run_id"] == "52062172677"
    assert receipt["prior_sha256"] == p10_2g_manifest()["previous"]["sha256"]
    assert receipt["C03"] == "REVISION_OWNED_COMMITS_ONLY" and receipt["authority"] == "HOLD"
    isolation = {f"{route}/{parity}":p10_2h_isolation(route,parity)
                 for route in ("networkx","scipy") for parity in (False,True)}
    assert all(len(item["paths"]) == 16 for item in isolation.values())
    memory = {route:p10_2h_memory(route)
              for route in ("reference","networkx","scipy")}
    assert memory["networkx"] == memory["scipy"] == memory["reference"]
    record_testsuite_property("p10_2h_snapshot_isolation", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"],
        "isolation":isolation, "memory":memory, "C03":"RESULT_ISOLATION_CORRECTED",
        "operational_publication":False, "qualification_status":receipt["qualification_status"],
        "residual_status":receipt["residual_status"], "other_residuals":receipt["other_residuals"],
        "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def test_p10_2h1_retention_correction(record_testsuite_property):
    rows = tree_rows()
    previous = p10_2h1_predecessor_rows(rows)
    m = p10_2h1_manifest()
    assert m["originals"] == P10_2H1_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2i4_predecessor_rows(rows)) == m["expected"][2] == 3089
    current = {p:h for p,mode,h in rows}
    assert blob_id((ROOT/P10_2H1_REPORT).read_bytes()) == m["report"] == current[P10_2H1_REPORT]
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["current_tree"] == git_tree(previous)
    assert receipt["source"] == m["accepted"]["source_commit_sha"] == "3ba0787a6e1166852b88567a9c24fbe4c518e719"
    assert m["accepted"]["github_run_id"] == "52067144667"
    assert receipt["prior_sha256"] == p10_2h_manifest()["previous"]["sha256"]
    assert receipt["C03"] == "RESULT_ALIAS_OPEN" and receipt["authority"] == "HOLD"
    parent = m["failed_reconciliation_parent"]
    parent_rows = restore_rows(p10_2i4_predecessor_rows(rows), parent["changed_from_failed"], set())
    assert git_tree(parent_rows) == parent["tree"]
    failed = m["failed_candidate"]
    assert git_tree(restore_rows(parent_rows, failed["changed_from_failed"], set())) == failed["tree"]
    capture = "audit_engine/semantic_audit/graph/analysis/intent_capture.py"
    assert current[capture] == m["after"][capture] == blob_id((ROOT / capture).read_bytes())
    record_testsuite_property("p10_2h2a_reconciliation", json.dumps({
        "failed_parent": parent["commit"], "failed_run": parent["run"],
        "ordered_capture": blob_id(p10_2h1_prior(capture)), "live_intent_capture": current[capture],
        "publication_authorized": False}, sort_keys=True))
    for path,raw in p10_2h1_sources().items():
        actual = p10_2k_prior(path)
        assert current[path] == (p10_2k_manifest()["after"] | p10_2k1_manifest()["after"] | p10_2k2_manifest()["after"] | p10_3a_manifest()["after"] | p10_3b_manifest()["after"] | p10_4a_manifest()["after"] | p10_4b_manifest()["after"] | p10_7a_manifest()["after"] | p10_7a1_manifest()["after"] | p10_7d_manifest()["after"] | p10_7d1_manifest()["after"] | c09_4_manifest()["after"]).get(path,m["after"][path])
        assert blob_id(actual) == m["after"][path] != blob_id(raw)
        compile(actual,path,"exec")
        if path.startswith("audit_engine/"):
            added = {"memory.py": {"copy", "enum", "functools"}, "observations.py": {"copy"},
                     "results.py": {"copy"}, "intent_capture.py": set()}
            assert set(p9_1_imports(actual,path)) == set(p9_1_imports(raw,path)) | added[Path(path).name]
        with pytest.raises(AssertionError):
            p10_2h1_predecessor_rows([[p,mode,"0"*40 if p == path else h] for p,mode,h in rows])
    outcomes = {}
    for route in ("reference","networkx","scipy"):
        prior = receipt["memory"][route]["existing"]
        assert prior["returned_write_retained"] and prior["retrieved_write_retained"]
        assert prior["retry_collision"] and prior["export_parameters_shared"]
        outcomes[route] = p10_2h_memory(route)
        assert not any(outcomes[route][k] for k in prior)
    record_testsuite_property("p10_2h1_retention_correction", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"],
        "memory":outcomes, "C03":"RESULT_ISOLATION_CORRECTED", "operational_publication":False,
        "qualification_status":receipt["qualification_status"], "residual_status":receipt["residual_status"],
        "other_residuals":receipt["other_residuals"], "OI10":"OPEN", "authority":"HOLD"}, sort_keys=True))


def test_p10_2h2_typed_retries_and_capture(record_testsuite_property):
    from dataclasses import replace
    from unittest.mock import patch
    from audit_engine.semantic_audit.graph.analysis.memory import GraphAnalysisMemory
    from audit_engine.semantic_audit.graph.analysis.intent_capture import capture_analysis, IntentCaptureError
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService

    query = GraphQuery("retry", QueryType.STRUCTURAL, ("A",))
    _, graph = p10_2g_seed().checkout()
    capture_analysis(graph, query)
    original = GraphAnalysisMemory.get
    def forged(memory, key):
        value = original(memory, key)
        value.evidence[0].provenance["edge_attributes"]["data"][0] = 1
        return value
    with patch.object(GraphAnalysisMemory, "get", forged):
        with pytest.raises(IntentCaptureError) as refused:
            capture_analysis(graph, query)
        assert str(refused.value) == "private_memory_scope"
    counts = {}
    for route in ("reference", "networkx", "scipy"):
        service = SemanticGraphAnalysisService(graph, traversal_backend=route)
        try:
            actual = service.analyze(query)
            key = actual.analysis_id
            prior = service.memory._entries[key]
            with patch.object(type(actual), "to_dict", side_effect=AssertionError("retry export")):
                service.memory.record(actual)
            assert service.memory._entries[key] is prior
            actual.evidence[0].provenance["edge_attributes"]["data"][0] = 1
            with pytest.raises(ValueError):
                service.memory.record(actual)
            clean = service.memory.get(key)
            assert clean.evidence[0].provenance["edge_attributes"]["data"][0] is True
            count = 1
            for field in ("metadata", "parameters"):
                for left, right in ((True, 1), (1, 1.0), (-0.0, 0.0), ([1], (1,)), ([1, 2], [2, 1])):
                    memory = GraphAnalysisMemory()
                    def item(v):
                        return replace(clean, **{field: {"nested": [v], "other": 0}})
                    memory.record(item(left))
                    entry = memory._entries[key]
                    memory.record(replace(clean, **{field: {"other": 0, "nested": [left]}}))
                    with pytest.raises(ValueError):
                        memory.record(item(right))
                    assert memory._entries[key] is entry
                    assert repr(getattr(memory.get(key), field)["nested"][0]) == repr(left)
                    count += 1
            counts[route] = count
        finally:
            service.engine.close()
    record_testsuite_property("p10_2h2_typed_retries", json.dumps(counts, sort_keys=True))


def p10_2i_session(owner, route):
    """Test-only pinned adjacency access. No public dispatch or result publication."""
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from graph_engine.model.versioned_snapshot import decode_graph
    from graph_engine.contracts.traversal import TraversalDirection

    snapshot = owner.capture()
    trusted = decode_graph(snapshot.raw)
    nodes = frozenset(node.node_id for node in trusted.nodes)
    verify = p10_2b_guard(trusted)
    service = SemanticGraphAnalysisService(decode_graph(snapshot.raw), traversal_backend=route,
                                          verify_backend_parity=False)
    adapter = service.engine.traversal_engine.adapter

    def read(node, direction, relations=None, *, latest=False):
        if node not in nodes:
            raise ValueError("unknown node")
        if latest and owner.capture() is not snapshot:
            raise RuntimeError("stale admission")
        rows = list(adapter.iter_adjacent_edge_occurrences(node, TraversalDirection(direction)))
        verify(node, direction, rows)
        answer = tuple(row.occurrence_id for row in rows
                       if relations is None or row.relation_type in relations)
        if latest and owner.capture() is not snapshot:
            raise RuntimeError("stale completion")
        return snapshot.version, answer

    return read, service  # instrumentation handle for fault injection only


def test_p10_2i_version_bound_rows(record_testsuite_property):
    import sys
    from dataclasses import replace
    from unittest.mock import patch
    from graph_engine.model import snapshot_integrity
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from graph_engine.model.versioned_snapshot import SnapshotRegistry, encode_working_graph
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType

    costs = []
    def measured(action):
        hits = [0, 0]
        def observe(frame, event, arg):
            if event == "call":
                if frame.f_code is snapshot_integrity.matches_witness.__code__:
                    hits[0] += 1
                elif frame.f_code is SemanticGraph.get_node.__code__:
                    hits[1] += 1
        previous = sys.getprofile()
        try:
            sys.setprofile(observe)
            return action(), hits
        finally:
            sys.setprofile(previous)

    for route in ("networkx", "scipy"):
        for size, width in ((16, 1), (64, 1), (64, 128)):
            graph = SemanticGraph([SemanticNode(str(i), "T") for i in range(size)], [
                SemanticEdge(str(i), str((i+1) % size), "LINK", {"data": ["x"*width]})
                for i in range(size)])
            owner = SnapshotRegistry().open("ring", encode_working_graph(graph))
            read, service = p10_2i_session(owner, route)
            try:
                for depth in (1, 4, 8):
                    query = GraphQuery("ring"+str(depth), QueryType.DEPENDENCY, ("0",),
                                       {"direction":"outgoing", "max_depth":depth, "relation_types":["LINK"]})
                    result, native = measured(lambda: service.analyze(query))
                    assert set(result.discovered_entities) == {str(i+1) for i in range(depth)}
                    assert native[0] == (18+2*depth if route == "networkx" else 20)
                    for repeat in range(2):
                        rows, local = measured(lambda: [read(str(i), "outgoing", latest=True)
                                                        for i in range(depth)])
                        assert all(v is owner.capture().version and ids == (i,)
                                   for i, (v, ids) in enumerate(rows))
                        assert local == [0, 0]
                    costs.append([route, size, width, depth, native, local])
            finally:
                service.engine.close()

        graph = SemanticGraph([SemanticNode(k, "T") for k in "ABC"], [
            SemanticEdge("A", "B", "LINK", {"v":[True]}), SemanticEdge("A", "B", "LINK"),
            SemanticEdge("A", "A", "LOOP"), SemanticEdge("C", "A", "LINK")])
        raw = encode_working_graph(graph)
        owner = SnapshotRegistry().open("faults", raw)
        read, service = p10_2i_session(owner, route)
        try:
            adapter = service.engine.traversal_engine.adapter
            real = adapter.iter_adjacent_edge_occurrences
            token, work = owner.checkout()
            graph.edges[0].attributes["v"][0] = 1
            work.edges[0].attributes["v"][0] = 1
            assert sorted(read("A", "both")[1]) == [0, 1, 2, 3]
            assert sorted(read("A", "incoming")[1]) == [2, 3]
            assert read("A", "outgoing", {"LINK"})[1] == (0, 1)
            assert read("A", "both", set())[1] == ()
            with pytest.raises(ValueError):
                read("missing", "both")
            for fault in ("omit", "duplicate", "reverse", "data", "metadata", "ordinal"):
                def damaged(node, side):
                    rows = list(real(node, side))
                    index = next(i for i, r in enumerate(rows) if r.occurrence_id == 0)
                    if fault == "omit":
                        return rows[:index]+rows[index+1:]
                    if fault == "duplicate":
                        return rows+[rows[index]]
                    if fault == "reverse":
                        return rows[::-1]
                    edit = {"data":{"attributes":{"v":[1]}}, "metadata":{"metadata":{"m":1}},
                            "ordinal":{"occurrence_id":False}}[fault]
                    rows[index] = replace(rows[index], **edit)
                    return rows
                with patch.object(adapter, "iter_adjacent_edge_occurrences", damaged):
                    with pytest.raises(RuntimeError):
                        read("A", "outgoing", {"LOOP"})
            def publish(node, side):
                batch = list(real(node, side))
                owner.commit(token, 1, encode_working_graph(work))
                return batch
            with patch.object(adapter, "iter_adjacent_edge_occurrences", publish):
                with pytest.raises(RuntimeError) as err:
                    read("A", "both", latest=True)
                assert str(err.value) == "stale completion"
            owner.commit(owner.capture().version, 2, raw)
            assert read("A", "both")[0] is token
            with pytest.raises(RuntimeError):
                read("A", "both", latest=True)
        finally:
            service.engine.close()
    record_testsuite_property("p10_2i_version_bound_rows", json.dumps({
        "columns":["backend","nodes","payload_width","depth","service_matches_get_node","rows_matches_get_node"],
        "cases":costs, "publication":"HOLD", "scope":"adapter rows only"}, sort_keys=True))


def p10_2i4_ring(size, width):
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    return SemanticGraph([SemanticNode(str(i), "T") for i in range(size)], [
        SemanticEdge(str(i), str((i+1) % size), "LINK", {"data":[True, "x"*width]})
        for i in range(size)])


def p10_2i4_open(graph, route, candidate, parity=False, *, omit=False):
    """Private test session. Only writes through advance participate in publication."""
    import sys
    from threading import Lock
    from time import perf_counter_ns
    from graph_engine.model.versioned_snapshot import SnapshotRegistry, encode_working_graph, decode_graph
    from graph_engine.model.snapshot_integrity import freeze_ordered, equal_ordered
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.analysis.memory import GraphAnalysisMemory

    start = perf_counter_ns()
    owner = SnapshotRegistry().open("i4", encode_working_graph(graph))
    pinned = owner.capture()
    working = decode_graph(pinned.raw)
    prepared = perf_counter_ns()
    service = SemanticGraphAnalysisService(working, traversal_backend=route, verify_backend_parity=parity)
    built = perf_counter_ns()
    traversal = service.engine.traversal_engine
    gate = Lock()
    published = GraphAnalysisMemory()
    counts = {"local":0, "rows":0, "indexed":0}

    def current():
        if owner.capture() is not pinned:
            raise RuntimeError("superseded version")

    def advance(raw):
        with gate:
            version = owner.capture().version
            return owner.commit(version, version.revision+1, raw)

    def run(query, before_publish=None):
        current()
        # The service owns a private staging memory. It never writes to the
        # shared result store until the version is checked under the writer lock.
        result = service.analyze(query)
        if before_publish is not None:
            before_publish()
        with gate:
            current()
            published.record(result)
        return result

    def latest(key):
        with gate:
            return published.get(key) if owner.capture() is pinned else None

    try:
        if candidate:
            trusted = decode_graph(pinned.raw)
            check = p10_2b_guard(trusted)
            nodes = {n.node_id:n for n in traversal.graph.nodes}
            expected = {n.node_id:freeze_ordered([n.entity_type,n.attributes,n.metadata])
                        for n in trusted.nodes}
            assert len(nodes) == len(expected) == len(trusted.nodes)
            def indexed(key):
                counts["indexed"] += 1
                node = nodes.get(key)
                if node is not None and not equal_ordered(
                        [node.entity_type,node.attributes,node.metadata],expected[key]):
                    raise RuntimeError("indexed node changed")
                return node
            traversal.graph.get_node = indexed
            adjacent = traversal.adapter.iter_adjacent_edge_occurrences
            def verified(node, side):
                current()
                records = list(adjacent(node, side))
                if omit:
                    records = records[1:]
                check(node, side.value, records)
                counts["rows"] += 1
                return records
            traversal.adapter.iter_adjacent_edge_occurrences = verified
            if route == "networkx":
                # Experimental instrumentation on one receiver only. The same
                # error code is shared by the projection and walk boundaries.
                # Preserve those calls and the original paired-row provider.
                original = traversal._assert_source_unchanged
                provider = traversal._candidate_edges.__func__.__code__
                def guard(reason):
                    if sys._getframe(1).f_code is provider:
                        counts["local"] += 1
                        current()
                    else:
                        original(reason)
                traversal._assert_source_unchanged = guard
        setup = [prepared-start, built-prepared, perf_counter_ns()-built]
        return run, latest, advance, service, published, pinned, counts, setup
    except BaseException:
        service.engine.close()
        raise


def p10_2i4_measure(run, query):
    import sys
    from graph_engine.model.snapshot_integrity import matches_witness
    from graph_engine.model.semantic_graph import SemanticGraph
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    functions = (matches_witness, SemanticGraph.get_node, graph_fingerprint)
    codes = {f.__code__:i for i,f in enumerate(functions)}
    hits = [0]*len(codes)
    def observe(frame, event, arg):
        if event == "call" and frame.f_code in codes:
            hits[codes[frame.f_code]] += 1
    old = sys.getprofile()
    try:
        sys.setprofile(observe)
        result = run(query)
    finally:
        sys.setprofile(old)
    return result, hits


def p10_2i4_wire(result, semantic=False):
    value = result.to_dict()
    if semantic:
        value.pop("metadata")
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def p10_2i4_cost(route, size, width, depth):
    import gc
    import tracemalloc
    from statistics import median
    from time import perf_counter_ns as clock
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService

    graph = p10_2i4_ring(size, width)
    query = GraphQuery("ring", QueryType.DEPENDENCY, ("0",),
                       {"direction":"outgoing", "max_depth":depth, "relation_types":["LINK"]})
    reference = SemanticGraphAnalysisService(graph)
    try:
        oracle = p10_2i4_wire(reference.analyze(query), True)
    finally:
        reference.engine.close()
    sessions, samples, report = {}, {False:[], True:[]}, {}
    expected = None
    try:
        for mode in (False, True):
            start = clock()
            sessions[mode] = p10_2i4_open(graph, route, mode)
            run, latest, _, _, _, _, counts, setup = sessions[mode]
            ready = clock()
            result = run(query)
            end = clock()
            assert p10_2i4_wire(result, True) == oracle
            if expected is None:
                expected = p10_2i4_wire(result)
            assert p10_2i4_wire(result) == p10_2i4_wire(latest(result.analysis_id)) == expected
            assert result.metadata["backend_analysis_execution"]["native_adjacency_lookups"] == depth
            before = counts.copy()
            retry, calls = p10_2i4_measure(run, query)
            assert p10_2i4_wire(retry) == expected
            delta = {k:counts[k]-before[k] for k in before}
            assert delta["rows"] == (depth if mode else 0)
            assert delta["local"] == (depth if mode and route=="networkx" else 0)
            assert calls[0] == (20 if route=="scipy" else 18+(0 if mode else 2*depth))
            if mode:
                assert calls[1] == 0 and delta["indexed"] > 0
            report[mode] = dict(setup_ns=setup, cold_ns=end-start, first_ns=end-ready,
                                calls=calls, local=delta)
        assert report[False]["calls"][2] == report[True]["calls"][2]
        for i in range(10):
            for mode in ((False,True) if i%2 == 0 else (True,False)):
                run = sessions[mode][0]
                start = clock()
                value = run(query)
                elapsed = clock()-start
                assert p10_2i4_wire(value) == expected
                samples[mode].append(elapsed)
        for mode in (False, True):
            report[mode]["warm_ns"] = int(median(samples[mode]))
            report[mode]["samples_ns"] = samples[mode]
        fresh = {False:[], True:[]}
        for i in range(4):
            request = GraphQuery("fresh"+str(i), query.query_type, query.source_entities, query.constraints)
            pair = []
            for mode in ((False,True) if i%2 == 0 else (True,False)):
                start = clock()
                value = sessions[mode][0](request)
                fresh[mode].append(clock()-start)
                pair.append(p10_2i4_wire(value))
            assert pair[0] == pair[1]
        for mode in (False, True):
            assert len(sessions[mode][4]) == 5
            report[mode]["fresh_ns"] = int(median(fresh[mode]))
            report[mode]["fresh_samples_ns"] = fresh[mode]
    finally:
        for session in sessions.values():
            session[3].engine.close()
    # Independent allocation pass, excluded from latency measurements.
    if not tracemalloc.is_tracing() and depth in (1,32):
        for mode in (False, True):
            gc.collect()
            tracemalloc.start()
            try:
                trial = p10_2i4_open(graph, route, mode)
                try:
                    trial[0](query)
                    retained, peak = tracemalloc.get_traced_memory()
                    for i in range(4):
                        trial[0](GraphQuery("growth"+str(i), query.query_type, query.source_entities,
                                            query.constraints))
                    after, peak5 = tracemalloc.get_traced_memory()
                    report[mode].update(retained_bytes=retained, peak_bytes=peak,
                                        retained_five_bytes=after, peak_five_bytes=peak5)
                finally:
                    trial[3].engine.close()
            finally:
                tracemalloc.stop()
    return dict(route=route, nodes=size, width=width, depth=depth,
                baseline=report[False], candidate=report[True])


def p10_2i4_equivalence(route, parity):
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from audit_engine.semantic_audit.graph.queries.validation import GraphQueryValidationError
    from graph_engine.model.semantic_graph import SemanticEdge
    graph = p10_2i4_ring(8, 8)
    graph.edges.extend([SemanticEdge("0","1","LINK",{"data":[1]}),
                        SemanticEdge("0","0","LOOP"), SemanticEdge("2","0","IMPORTS")])
    queries = [
        GraphQuery("structure", QueryType.STRUCTURAL, ("0",)),
        GraphQuery("both", QueryType.DEPENDENCY, ("0",), {"direction":"both","max_depth":2}),
        GraphQuery("incoming", QueryType.DEPENDENCY, ("0",), {"direction":"incoming","relation_types":["LINK"]}),
        GraphQuery("none", QueryType.DEPENDENCY, ("0",), {"relation_types":[]}),
        GraphQuery("path", QueryType.PATH, ("0",), {"target_entity":"3","max_depth":4}),
        GraphQuery("impact", QueryType.IMPACT, ("0",), {"relation_types":["LINK","IMPORTS"]}),
    ]
    baseline = SemanticGraphAnalysisService(graph, traversal_backend=route, verify_backend_parity=parity)
    try:
        run, latest, _, service, published, _, counts, _ = p10_2i4_open(graph, route, True, parity)
        try:
            for query in queries:
                expected = p10_2i4_wire(baseline.analyze(query))
                value = run(query)
                assert p10_2i4_wire(value) == expected
                value.metadata["caller_edit"] = True
                assert p10_2i4_wire(latest(value.analysis_id)) == expected
            assert counts["rows"] > 0
            before = counts.copy()
            for query in (GraphQuery("bad",QueryType.STRUCTURAL,("absent",)),
                          GraphQuery("bad-path",QueryType.PATH,("0",))):
                with pytest.raises(GraphQueryValidationError) as a:
                    baseline.analyze(query)
                with pytest.raises(GraphQueryValidationError) as b:
                    run(query)
                assert str(a.value) == str(b.value)
            assert counts["rows"] == before["rows"] and len(published) == len(service.memory) == len(queries)
            return {"route":route, "parity":parity, "matches":len(queries), "rejected":2}
        finally:
            service.engine.close()
    finally:
        baseline.engine.close()


def p10_2i4_publication(route):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from unittest.mock import patch
    from graph_engine.model.versioned_snapshot import encode_working_graph, decode_graph
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType

    query = GraphQuery("publish", QueryType.STRUCTURAL, ("0",))
    outcomes = []
    for case in ("writer_first", "restore_bytes", "publisher_first", "missing", "typed", "write_failure"):
        run, latest, advance, service, store, snapshot, _, _ = p10_2i4_open(p10_2i4_ring(8,8), route, True, omit=case=="missing")
        try:
            work = decode_graph(snapshot.raw)
            work.edges[0].attributes["data"][0] = 1
            changed = encode_working_graph(work)
            assert changed != snapshot.raw
            if case in ("writer_first", "restore_bytes"):
                def update():
                    assert len(service.memory) == 1 and len(store) == 0
                    with ThreadPoolExecutor(max_workers=1) as pool:
                        assert pool.submit(advance, changed).result().version.revision == 1
                        if case == "restore_bytes":
                            assert pool.submit(advance, snapshot.raw).result().version.revision == 2
                with pytest.raises(RuntimeError) as refused:
                    run(query, update)
                assert str(refused.value) == "superseded version" and len(store) == 0
                with pytest.raises(RuntimeError):
                    run(query)
            elif case == "publisher_first":
                entered = Event()
                def writer():
                    entered.set()
                    return advance(changed)
                original = store.record
                tasks = []
                with ThreadPoolExecutor(max_workers=1) as pool:
                    def overlap(result):
                        tasks.append(pool.submit(writer))
                        assert entered.wait(5) and not tasks[0].done()
                        original(result)
                    with patch.object(store, "record", overlap):
                        value = run(query)
                    assert tasks[0].result().version.revision == 1
                assert latest(value.analysis_id) is None
                assert p10_2i4_wire(store.get(value.analysis_id)) == p10_2i4_wire(value)
            elif case == "write_failure":
                with patch.object(store, "record", side_effect=ValueError("injected write failure")):
                    with pytest.raises(ValueError) as err:
                        run(query)
                    assert str(err.value) == "injected write failure"
                assert not len(store)
                value = run(query)
                assert p10_2i4_wire(latest(value.analysis_id)) == p10_2i4_wire(value)
            else:
                traversal = service.engine.traversal_engine
                if case == "typed":
                    native = (next(iter(traversal.native_graph["0"]["1"].values()))
                              if route == "networkx" else traversal.adapter.metadata["edges"][0])
                    native["attributes"]["data"][0] = 1
                with pytest.raises(RuntimeError) as err:
                    run(query)
                assert str(err.value) == (p10_2k_error(route) if case == "typed" else "incomplete")
                assert len(store) == len(service.memory) == 0
            outcomes.append(case)
        finally:
            service.engine.close()
    return outcomes


def p10_2i4_unvisited(route):
    """Characterize a private native edit which compares equal under Python equality."""
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    run, latest, _, service, store, _, _, _ = p10_2i4_open(p10_2i4_ring(8,8), route, True)
    try:
        traversal = service.engine.traversal_engine
        native = (next(iter(traversal.native_graph["5"]["6"].values()))
                  if route == "networkx" else traversal.adapter.metadata["edges"][5])
        assert native["attributes"]["data"][0] is True
        native["attributes"]["data"][0] = 1
        for name, start in (("elsewhere", "0"), ("visited", "5")):
            with pytest.raises(RuntimeError) as err:
                run(GraphQuery(name, QueryType.STRUCTURAL, (start,)))
            assert str(err.value) == p10_2k_error(route)
            assert len(store) == len(service.memory) == 0
        return "UNVISITED_TYPE_CHANGE_REJECTED"
    finally:
        service.engine.close()


def p10_2i4_cases():
    # Preload each backend. Cold means a new graph version and session, not a new process.
    for route in ("networkx","scipy"):
        warm = p10_2i4_open(p10_2i4_ring(4,1), route, True)
        warm[3].engine.close()
        for size,width,depth in ((16,1,1),(64,1,1),(64,1,8),(64,128,8),(192,128,8),(192,128,32)):
            yield p10_2i4_cost(route,size,width,depth)


def test_p10_2i4_end_to_end_and_publication(record_testsuite_property):
    rows = tree_rows()
    prior = p10_2i4_predecessor_rows(rows)
    m = p10_2i4_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2j_predecessor_rows(rows)) == m["expected"][2] == 3091
    assert m["originals"] == P10_2I4_ORIGINALS
    assert m["report"] == blob_id((ROOT/P10_2I4_REPORT).read_bytes()) == {p:h for p,_,h in rows}[P10_2I4_REPORT]
    assert m["accepted"]["github_run_id"] == "52091464492"
    assert m["accepted"]["source_commit_sha"] == "ba9915ee84ae862c195edcde8a9ae843cd48ca81"
    receipts = json.loads(p9_2_decode(m["previous"], 1024*1024))
    retention = json.loads(receipts["p10_2h1_retention_correction"])
    assert retention["source"] == m["accepted"]["source_commit_sha"]
    assert retention["current_tree"] == git_tree(prior)
    assert retention["authority"] == "HOLD"
    live = json.loads(receipts["p10_2h2a_reconciliation"])
    assert live["live_intent_capture"] == p10_2h1_manifest()["after"]["audit_engine/semantic_audit/graph/analysis/intent_capture.py"]
    assert json.loads(receipts["p10_2h2_typed_retries"]) == {"networkx":11,"reference":11,"scipy":11}
    old = json.loads(receipts["p10_2i_version_bound_rows"])["cases"]
    assert len(old) == 18 and all(case[-1] == [0,0] for case in old)
    measurements = list(p10_2i4_cases())
    assert len(measurements) == 12
    equivalence, publication, residual = [], {}, {}
    for route in ("networkx","scipy"):
        for parity in (False,True):
            equivalence.append(p10_2i4_equivalence(route,parity))
        publication[route] = p10_2i4_publication(route)
        residual[route] = p10_2i4_unvisited(route)
    record_testsuite_property("p10_2i4_end_to_end_and_publication", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":m["accepted"], "prior_sha256":m["previous"]["sha256"],
        "setup_order":["snapshot","service","index_and_guards"],
        "call_order":["matches_witness","linear_get_node","graph_fingerprint"],
        "measurements":measurements, "equivalence":equivalence, "publication":publication,
        "residual":residual, "authority":"HOLD", "OI10":"OPEN", "operational_publication":False,
        "qualification_status":retention["qualification_status"],
        "residual_status":retention["residual_status"], "other_residuals":retention["other_residuals"]
    }, sort_keys=True))


def p10_2j_review(receipt):
    """Validate the complete measured cohort. No speed threshold can authorize adoption."""
    from statistics import median
    routes = ("networkx", "scipy")
    assert receipt["authority"] == "HOLD" and receipt["operational_publication"] is False
    assert receipt["OI10"] == "OPEN"
    assert receipt["call_order"] == ["matches_witness", "linear_get_node", "graph_fingerprint"]
    assert receipt["setup_order"] == ["snapshot", "service", "index_and_guards"]
    assert receipt["equivalence"] == [
        dict(route=r, parity=p, matches=6, rejected=2) for r in routes for p in (False, True)]
    assert receipt["publication"] == {r:["writer_first", "restore_bytes", "publisher_first",
                                         "missing", "typed", "write_failure"] for r in routes}
    assert receipt["residual"] == {r:"UNVISITED_TYPE_CHANGE_UNDETECTED" for r in routes}
    cells = {(r,n,w,d) for r in routes for n,w,d in
             ((16,1,1),(64,1,1),(64,1,8),(64,128,8),(192,128,8),(192,128,32))}
    rows = receipt["measurements"]
    assert len(rows) == len(cells)
    summary = {}
    for row in rows:
        key = tuple(row[k] for k in ("route","nodes","width","depth"))
        assert key in cells
        cells.remove(key)
        route, size, width, depth = key
        a, b = row["baseline"], row["candidate"]
        nx = route == "networkx"
        assert a["calls"] == [18+2*depth if nx else 20, 2+depth if nx else 2, 1]
        assert b["calls"] == [18 if nx else 20, 0, 1]
        assert b["local"]["rows"] == depth and b["local"]["local"] == (depth if nx else 0)
        for arm in (a,b):
            assert len(arm["setup_ns"]) == 3
            assert arm["cold_ns"] >= sum(arm["setup_ns"])+arm["first_ns"] > 0
            for metric, count in (("samples_ns",10), ("fresh_samples_ns",4)):
                samples = arm[metric]
                assert len(samples) == count and all(type(t) is int and t > 0 for t in samples)
                assert int(median(samples)) == arm["warm_ns" if count == 10 else "fresh_ns"]
            if depth in (1,32):
                assert arm["peak_bytes"] >= arm["retained_bytes"] > 0
                assert arm["peak_five_bytes"] >= arm["retained_five_bytes"] > 0
        if depth == 32:
            summary[route] = {k:[a[k],b[k]] for k in ("warm_ns","fresh_ns","cold_ns","peak_bytes")}
    assert not cells
    return summary


def p10_2j_ownership(route, parity):
    """Test a leaked native handle against the service and a fresh isolated session."""
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from graph_engine.model.versioned_snapshot import SnapshotRegistry, encode_working_graph, decode_graph
    from graph_engine.contracts.traversal import TraversalDirection

    owner = SnapshotRegistry().open("ownership", encode_working_graph(p10_2i4_ring(8,8)))
    pinned = owner.capture()
    def open_session():
        return SemanticGraphAnalysisService(decode_graph(pinned.raw), traversal_backend=route,
                                            verify_backend_parity=parity)
    def edge(adapter):
        if route == "networkx":
            return next(iter(adapter.export()["5"]["6"].values()))
        return adapter.metadata["edges"][5]
    def audit(adapter):
        graph = decode_graph(pinned.raw)
        verify = p10_2b_guard(graph)
        for node in graph.nodes:
            records = list(adapter.iter_adjacent_edge_occurrences(node.node_id, TraversalDirection.OUTGOING))
            verify(node.node_id, "outgoing", records)

    query = GraphQuery("visited", QueryType.STRUCTURAL, ("5",))
    original = open_session()
    try:
        adapter = original.engine.traversal_engine.adapter
        assert adapter.export() is adapter.backend_graph()
        audit(adapter)
        leaked = edge(adapter)["attributes"]["data"]
        assert leaked[0] is True
        leaked[0] = 1
        assert owner.capture() is pinned
        with pytest.raises(RuntimeError) as fault:
            audit(adapter)
        assert str(fault.value) == "payload"
        # P10.2k requires rejection before publication, including remote edits.
        for q in (GraphQuery("elsewhere", QueryType.STRUCTURAL, ("0",)), query):
            with pytest.raises(RuntimeError) as err:
                original.analyze(q)
            assert str(err.value) == p10_2k_error(route)
            assert type(leaked[0]) is int and len(original.memory) == 0
        leaked[0] = True
        result = original.analyze(query)
        assert result.evidence[0].provenance["edge_attributes"]["data"][0] is True
        assert len(original.memory) == 1
        expected = p10_2i4_wire(result)
    finally:
        original.engine.close()
    isolated = open_session()
    try:
        second = isolated.engine.traversal_engine.adapter
        assert second is not adapter and second.export() is not adapter.export()
        assert edge(second)["attributes"]["data"] is not leaked
        leaked[0] = False
        assert edge(second)["attributes"]["data"][0] is True
        audit(second)
        clean = isolated.analyze(query)
        assert p10_2i4_wire(clean) == expected
        clean.evidence[0].provenance["edge_attributes"]["data"][0] = False
        assert p10_2i4_wire(isolated.memory.get(clean.analysis_id)) == expected
        audit(second)
        assert owner.capture() is pinned
    finally:
        isolated.engine.close()
    return dict(route=route, parity=parity, native_handle_exposed=True,
                baseline_typed_edit_detected=True, canonical_evidence_preserved=True,
                independent_scan_detected=True, previous_handle_isolated=True)


def test_p10_2j_adoption_decision(record_testsuite_property):
    from copy import deepcopy
    rows = tree_rows()
    prior = p10_2j_predecessor_rows(rows)
    m = p10_2j_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2k_predecessor_rows(rows)) == m["expected"][2] == 3093
    assert m["originals"] == P10_2J_ORIGINALS and m["authority"] == "HOLD"
    assert m["report"] == blob_id((ROOT/P10_2J_REPORT).read_bytes()) == {p:h for p,_,h in rows}[P10_2J_REPORT]
    accepted = m["accepted"]
    assert accepted["github_run_id"] == "52121241009" and accepted["source_profile_id"] == "G3.0.115"
    assert accepted["bundle_sha256"] == "4ed80182c82dc41c294a12a2dbd993808e5fa5b37a06331e99e8e377c292e59e"
    receipt = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert receipt["source"] == accepted["source_commit_sha"] == "deea8916a5251a7bac861987c7f4668cd81a1bd2"
    assert receipt["current_tree"] == git_tree(prior)
    assert receipt["prior_sha256"] == p10_2i4_manifest()["previous"]["sha256"]
    assert receipt["accepted"] == p10_2i4_manifest()["accepted"]
    summary = p10_2j_review(receipt)
    for fault in ("duplicate", "timing", "scans", "missing", "concealed", "authority"):
        bad = deepcopy(receipt)
        if fault == "duplicate":
            bad["measurements"][0] = bad["measurements"][1]
        elif fault == "timing":
            bad["measurements"][0]["candidate"]["warm_ns"] += 1
        elif fault == "scans":
            bad["measurements"][0]["candidate"]["calls"][0] += 1
        elif fault == "missing":
            bad["publication"]["scipy"].remove("writer_first")
        elif fault == "concealed":
            del bad["residual"]["networkx"]
        else:
            bad["operational_publication"] = True
        with pytest.raises(AssertionError):
            p10_2j_review(bad)
    probes = [p10_2j_ownership(r,p) for r in ("networkx","scipy") for p in (False,True)]
    assert m["decision"] == "RETAIN_BASELINE" and m["production_changes"] is False
    record_testsuite_property("p10_2j_adoption_decision", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(), "current_tree":git_tree(rows),
        "accepted":accepted, "prior_sha256":m["previous"]["sha256"], "depth_32":summary,
        "ownership":probes, "negative_controls":6, "decision":m["decision"],
        "authority":"HOLD", "operational_publication":False, "OI10":"OPEN", "C03":"OPEN",
        "qualification_status":receipt["qualification_status"], "residual_status":receipt["residual_status"],
        "other_residuals":receipt["other_residuals"]},sort_keys=True))


def p10_2k_error(route):
    return ("networkx_projection_semantic_payload_mismatch" if route == "networkx"
            else "native_edge_projection_semantic_mismatch")


def p10_2k_sources():
    m = p10_2k_manifest()
    assert set(m["before"]) == set(m["after"]) == set(P10_2K_SOURCES)
    sources = {}
    for path, record in m["before"].items():
        assert blob_id(p10_2k1_prior(path)) == m["after"][path], path
        raw = p9_2_decode(record, 2*1024*1024)
        assert blob_id(raw) == P10_2K_ORIGINALS[path]
        sources[path] = raw
    return sources


def p10_2k_prior(path):
    if path in P10_2K_SOURCES:
        m = p10_2k_manifest()
        assert blob_id(p10_2k1_prior(path)) == m["after"][path]
        raw = p9_2_decode(m["before"][path], 2*1024*1024)
        assert blob_id(raw) == P10_2K_ORIGINALS[path]
        return raw
    return p10_2k1_prior(path)


def test_p10_2k_typed_projection_integrity(record_testsuite_property):
    from audit_engine.semantic_audit.graph.backend.optional_backend_support import projection_equal
    rows = tree_rows()
    m = p10_2k_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2k1_predecessor_rows(rows)) == m["expected"][2] == 3095
    assert m["originals"] == P10_2K_ORIGINALS
    assert blob_id((ROOT/P10_2K_REPORT).read_bytes()) == m["report"] == {p:h for p,_,h in rows}[P10_2K_REPORT]
    accepted = m["accepted"]
    assert accepted["github_run_id"] == "52122885326" and accepted["source_profile_id"] == "G3.0.115"
    assert accepted["bundle_sha256"] == "f6c49c17e261a123f9dbd74b927112bde59fbc0b5fe31e624a4f78573dd0c005"
    prior = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert prior["source"] == accepted["source_commit_sha"] == "35e323ee5e30125a0ac5a2233acfda55d89b5f32"
    assert prior["current_tree"] == git_tree(p10_2k_predecessor_rows(rows))
    assert prior["decision"] == "RETAIN_BASELINE" and prior["authority"] == "HOLD"
    assert len(prior["ownership"]) == 4 and all(x["baseline_typed_edit_detected"] is False for x in prior["ownership"])
    for path, old in p10_2k_sources().items():
        live = (ROOT/path).read_bytes()
        compile(live, path, "exec")
        if path.startswith("audit_engine/"):
            assert p9_1_imports(live,path) == p9_1_imports(old,path)
    assert projection_equal({"a":[True,1],"b":0}, {"b":0,"a":[True,1]})
    for left,right in [(True,1),(False,0),(1,1.0),(-0.0,0.0),({True:0},{1:0}),([1],(1,))]:
        for a,b in ((left,right),(right,left)):
            assert not projection_equal({"nested":[a]}, {"nested":[b]})
    checks = [p10_2j_ownership(route, parity) for route in ("networkx","scipy") for parity in (True,False)]
    assert all(c["baseline_typed_edit_detected"] for c in checks)
    record_testsuite_property("p10_2k_typed_projection_integrity",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "accepted":accepted,"prior_sha256":m["previous"]["sha256"],"ownership":checks,
        "rejected_before_publication":8,"decision":"RETAIN_BASELINE","authority":"HOLD",
        "operational_publication":False,"OI10":"OPEN"},sort_keys=True))


def p10_2k1_prior(path):
    if path not in P10_2K1_SOURCES:
        return p10_3a_prior(path)
    m = p10_2k1_manifest()
    assert blob_id(p10_2k2_prior(path)) == m["after"][path], path
    raw = p9_2_decode(m["before"][path], 2*1024*1024)
    assert blob_id(raw) == P10_2K1_ORIGINALS[path]
    return raw


def p10_2k1_sources():
    return {path:p10_2k1_prior(path) for path in P10_2K1_SOURCES}


def test_p10_2k1_source_and_receipt_reconciliation(record_testsuite_property):
    m = p10_2k1_manifest()
    rows = tree_rows()
    prior = p10_2k1_predecessor_rows(rows)
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2k2_predecessor_rows(rows)) == m["expected"][2] == 3097
    assert m["originals"] == P10_2K1_ORIGINALS
    assert m["report"] == blob_id((ROOT/P10_2K1_REPORT).read_bytes()) == {p:h for p,_,h in rows}[P10_2K1_REPORT]
    assert set(m["before"]) == set(m["after"]) == set(P10_2K1_SOURCES)
    assert all(p.startswith("tests/structural_organization/") for p in P10_2K1_SOURCES)
    before_session = p10_3a_predecessor_rows(rows)
    assert [r for r in before_session if r[0].startswith(("audit_engine/","graph_engine/"))] == [
        r for r in prior if r[0].startswith(("audit_engine/","graph_engine/"))]
    for path,raw in p10_2k1_sources().items():
        assert raw != (ROOT/path).read_bytes()
        with pytest.raises(AssertionError):
            p10_2k1_predecessor_rows([[p,mode,"0"*40 if p == path else h] for p,mode,h in rows])
    failed = m["failed"]
    assert failed["github_run_id"] == "52126821480" and failed["source_profile_id"] == "G3.0.115"
    assert failed["source_commit_sha"] == "b2f49f7953fb154f300740f20170120ef18bd8e8"
    assert m["outcome"] == {"tests":3807,"failures":108,"errors":26,"skipped":0}
    original = json.loads(p9_2_decode(m["previous"],1024*1024))
    assert original["current_tree"] == git_tree(prior) and original["source"] == failed["source_commit_sha"]
    assert original["rejected_before_publication"] == 8 and original["authority"] == "HOLD"
    assert m["archive"] == p10_2k_manifest()["accepted"]
    assert len(m["evidence"]) == 2
    for pair in m["evidence"].values():
        raw = json.dumps(json.loads(pair["historical"]),sort_keys=True,separators=(",",":")).encode("ascii")
        assert pair["previous"] == {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"kind":"json"}
        assert pair["live"]["sha256"] != pair["previous"]["sha256"]
    record_testsuite_property("p10_2k1_source_and_receipt_reconciliation",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "failed":failed,"replayed_sources":sorted(m["before"]),"historical_run":m["archive"]["github_run_id"],
        "production_changed":False,"authority":"HOLD","OI10":"OPEN"},sort_keys=True))


def p10_2k2_prior(path):
    """Undo only the reviewed census edits, checking both blob identities."""
    raw = p10_3a_prior(path)
    if path != P9_2A_OI10:
        return raw
    replay = p10_2l1_manifest()["replay"]
    assert path == replay["path"] and blob_id(raw) == replay["after"]
    addition = replay["addition"].encode()
    assert raw.count(addition) == 1
    raw = raw.replace(addition,b"",1)
    assert blob_id(raw) == P10_2L1_ORIGINALS[path]
    m = p10_2k2_manifest()
    assert blob_id(raw) == m["after"][path]
    lines = raw.splitlines(keepends=True)
    for start, end, new, old in reversed(m["edits"]):
        assert b"".join(lines[start:end]) == new.encode()
        lines[start:end] = old.encode().splitlines(keepends=True)
    result = b"".join(lines)
    assert blob_id(result) == P10_2K2_ORIGINALS[path]
    return result


def test_p10_2k2_transitive_replay(record_testsuite_property):
    import test_oi10_p7_1a_constructor_census as census
    rows = tree_rows()
    prior = p10_2k2_predecessor_rows(rows)
    m = p10_2k2_manifest()
    assert m["originals"] == P10_2K2_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2l_predecessor_rows(rows)) == m["expected"][2] == 3099
    assert blob_id((ROOT/P10_2K2_REPORT).read_bytes()) == m["report"] == {p:h for p,_,h in rows}[P10_2K2_REPORT]
    assert set(m["after"]) == {P9_2A_OI10}
    assert blob_id(p10_2k2_prior(P9_2A_OI10)) == P10_2K2_ORIGINALS[P9_2A_OI10]
    assert all(p.startswith(("tests/","docs/")) for p in P10_2K2_ORIGINALS)
    assert m["failed"]["github_run_id"] == "52134356179"
    assert m["failed"]["source_commit_sha"] == "b78579e6485423020126b572f854a58e0eb7b8d3"
    assert m["failed"]["source_profile_id"] == "G3.0.115"
    assert m["outcome"] == {"tests":3808,"errors":0,"failures":8,"skipped":0}
    original = json.loads(p9_2_decode(m["previous"],1024*1024))
    assert original["current_tree"] == git_tree(prior)
    assert original["source"] == m["failed"]["source_commit_sha"]
    assert original["rejected_before_publication"] == 8
    path = census.P10_2K2_PROBE
    old, live = p10_2k1_prior(path), (ROOT/path).read_bytes()
    cases = m["cases"]
    assert [(c["name"],c["line"]) for c in cases] == [("DerivedGraph",187),("DerivedNode",191)]
    adjusted = census.p10_2k2_locations(old,live,cases)
    assert [c["line"] for c in adjusted] == [191,195]
    assert [c["line"] for c in cases] == [187,191]
    for altered, batch in ((live.replace(b"graph = fixture()",b"graph = None"), cases),
                           (live, cases[:1]), (live, [dict(c,line=0) for c in cases])):
        with pytest.raises(AssertionError):
            census.p10_2k2_locations(old,altered,batch)
    pilot = census.p734_load()
    pins = pilot["runtime_pins"] | pilot["qualification_pins"]
    assert len(pins) == 24
    assert {p for p,h in pins.items() if h != blob_id((ROOT/p).read_bytes())} == {
        p for p in P10_2K_SOURCES if p.startswith("audit_engine/")}
    for p,h in pins.items():
        census.p10_2k1_source(p,h)
    record_testsuite_property("p10_2k2_transitive_replay",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "failed":m["failed"],"observer_lines":[c["line"] for c in adjusted],
        "pilot_pins":len(pins),"negative_controls":3,"production_changed":False,
        "authority":"HOLD","OI10":"OPEN"},sort_keys=True))


def p10_2l1_registry():
    """Capture live identities, including each class's individual method bindings."""
    from audit_engine.semantic_audit.graph.analysis import traversal
    from audit_engine.semantic_audit.graph.backend import adapter_traversal, networkx_traversal
    policy = traversal._binding_policy
    assert policy is adapter_traversal._binding_policy is networkx_traversal._binding_policy
    classes = (traversal.GraphTraversalEngine, networkx_traversal.NetworkXGraphTraversalEngine,
               adapter_traversal.NativeAdapterGraphTraversalEngine)
    assert len(policy.expected) == 3 and set(policy.expected) == set(classes)
    return policy, policy.expected, [(cls, row, dict(row)) for cls,row in policy.expected.items()]


def p10_2l1_unchanged(before):
    policy, registry, rows = p10_2l1_registry()
    assert policy is before[0] and registry is before[1]
    assert len(rows) == len(before[2])
    for (cls,row,_),(old_cls,old_row,saved) in zip(rows,before[2]):
        assert cls is old_cls and row is old_row
        assert row.keys() == saved.keys() and all(row[k] is fn for k,fn in saved.items())


def p10_2l1_child(route, depth, fault):
    import os
    import sys
    assert __name__ == "_p10_2l1_worker" and sys.flags.isolated and __debug__
    before = p10_2l1_registry()
    closed = []
    try:
        cell = p10_2l1_measure(route, depth, fault, closed)
    except RuntimeError as exc:
        if not fault or str(exc) != "P10.2l.1 injected constructor boundary":
            raise
        assert closed == [route,"reference"]
        cell = None
    else:
        assert not fault and closed == [route,route,"reference"]
    # Confirm the historical registration actually occurred, including in
    # the failure case. The process owns this registry for its entire life.
    added = set(before[1]) - {entry[0] for entry in before[2]}
    assert len(before[1]) == 4 and len(added) == 1
    historical, = added
    assert historical.__module__ == "p10_2l_prior_" + (
        "networkx_traversal" if route == "networkx" else "adapter_traversal")
    assert all(before[1][cls] is row and row.keys() == saved.keys() and
               all(row[k] is v for k,v in saved.items()) for cls,row,saved in before[2])
    return {"pid":os.getpid(),"route":route,"depth":depth,"injected":fault,
            "closed":closed,"registered":len(before[1]),"cell":cell}


def p10_2l_pair(route, depth, *, fault=False):
    """Run one pair in a disposable interpreter. Never restore by clearing shared state."""
    import os
    import subprocess
    import sys
    from statistics import median
    assert route in ("networkx","scipy") and depth in (1,32) and type(fault) is bool
    before = p10_2l1_registry()
    script = """
import json, runpy, sys
sys.path.insert(0,sys.argv[1])
worker=runpy.run_path(sys.argv[2],run_name="_p10_2l1_worker")
result=worker["p10_2l1_child"](*json.load(sys.stdin))
print(json.dumps(result,allow_nan=False))
if result["injected"]:
    sys.exit(73)
"""
    try:
        completed = subprocess.run(
            [sys.executable,"-I","-B","-c",script,str(ROOT),
             str(ROOT/"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py")],
            cwd=ROOT, input=json.dumps([route,depth,fault]), text=True,
            capture_output=True, timeout=90, check=False)
        assert completed.returncode == (73 if fault else 0), completed.stderr[-4000:]
        report = json.loads(completed.stdout)
        assert report["pid"] != os.getpid() and report["registered"] == 4
        assert (report["route"],report["depth"]) == (route,depth) and report["injected"] is fault
        cell = report["cell"]
        if fault:
            assert cell is None and report["closed"] == [route,"reference"]
            return report
        assert report["closed"] == [route,route,"reference"]
        assert (cell["route"],cell["depth"],cell["nodes"],cell["width"]) == (route,depth,192,128)
        pairs = cell["pairs_ns"]
        assert len(pairs) == 8 and all(len(pair)==2 and all(type(t) is int and t>0 for t in pair)
                                       for pair in pairs)
        assert cell["median_ns"] == [median(v) for v in zip(*pairs)]
        assert cell["median_delta_ns"] == median(b-a for a,b in pairs)
        assert cell["calls"][0] == (18+2*depth if route=="networkx" else 20)
        return cell
    finally:
        p10_2l1_unchanged(before)


def p10_2l1_measure(route, depth, fault, closed):
    assert __name__ == "_p10_2l1_worker"
    import importlib
    from contextlib import ExitStack
    from statistics import median
    from time import perf_counter_ns
    from unittest.mock import patch
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType

    module, name = {"networkx":("networkx_traversal","NetworkXGraphTraversalEngine"),
                    "scipy":("adapter_traversal","NativeAdapterGraphTraversalEngine")}[route]
    backend = importlib.import_module("audit_engine.semantic_audit.graph.backend." + module)
    path = backend.__name__.replace(".", "/") + ".py"
    assert Path(backend.__file__).resolve() == (ROOT/path).resolve()
    prior = p10_2k_prior(path)
    assert blob_id(prior) == P10_2K_ORIGINALS[path]
    namespace = {"__name__":"p10_2l_prior_" + module}
    exec(compile(prior,path,"exec"),namespace)
    current = getattr(backend,name)
    historical = namespace[name]
    assert current is not historical
    query = GraphQuery("paired", QueryType.DEPENDENCY, ("0",),
                       {"direction":"outgoing", "max_depth":depth, "relation_types":["LINK"]})
    def build(target):
        service = SemanticGraphAnalysisService(p10_2i4_ring(192,128), traversal_backend=target,
                                               verify_backend_parity=False)
        def close():
            service.engine.close()
            closed.append(target)
        stack.callback(close)
        return service
    with ExitStack() as stack:
        oracle = p10_2i4_wire(build("reference").analyze(query),True)
        # Bind the earlier class only during construction. No instrumentation
        # or monkeypatch is active in either timed interval.
        try:
            with patch.object(backend,name,historical):
                previous = build(route)
                if fault:
                    raise RuntimeError("P10.2l.1 injected constructor boundary")
        finally:
            assert getattr(backend,name) is current
        live = build(route)
        assert type(previous.engine.traversal_engine) is historical
        assert type(live.engine.traversal_engine) is current
        services = (previous,live)
        counts = []
        expected = None
        for service in services:
            first = service.analyze(query)
            assert p10_2i4_wire(first,True) == oracle
            if expected is None:
                expected = p10_2i4_wire(first)
            assert p10_2i4_wire(first) == expected
            result,hits = p10_2i4_measure(service.analyze,query)
            assert p10_2i4_wire(result) == expected
            assert result.metadata["backend_analysis_execution"]["native_adjacency_lookups"] == depth
            counts.append(hits)
        assert counts[0] == counts[1]
        assert counts[1][0] == (18+2*depth if route=="networkx" else 20)
        pairs = []
        for i in range(8):
            elapsed = [0,0]
            for arm in ((0,1) if i%2==0 else (1,0)):
                start = perf_counter_ns()
                result = services[arm].analyze(query)
                elapsed[arm] = perf_counter_ns()-start
                assert elapsed[arm] > 0 and p10_2i4_wire(result) == expected
            pairs.append(elapsed)
        return {"route":route,"depth":depth,"nodes":192,"width":128,"calls":counts[1],
                "pairs_ns":pairs,"median_ns":[median(v) for v in zip(*pairs)],
                "median_delta_ns":median(b-a for a,b in pairs)}


def test_p10_2l_validation_and_traversal_costs(record_testsuite_property):
    from time import perf_counter_ns
    rows = tree_rows()
    prior = p10_2l_predecessor_rows(rows)
    m = p10_2l_manifest()
    assert m["originals"] == P10_2L_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2l1_predecessor_rows(rows)) == m["expected"][2] == 3101
    assert blob_id((ROOT/P10_2L_REPORT).read_bytes()) == m["report"] == {p:h for p,_,h in rows}[P10_2L_REPORT]
    assert all(p.startswith(("tests/","docs/")) for p in P10_2L_ORIGINALS)
    old, accepted = m["comparison"]
    assert old["receipt"] == p10_2k_manifest()["accepted"]
    assert accepted["receipt"]["github_run_id"] == "52140535277"
    assert accepted["receipt"]["bundle_sha256"] == "d4f302e6bd74e9bab8bcfeafae7d532a326341516c6d73cf5866980340a67949"
    assert accepted["receipt"]["source_profile_id"] == "G3.0.115"
    receipt = json.loads(p9_2_decode(m["previous"],1024*1024))
    assert receipt["source"] == accepted["receipt"]["source_commit_sha"] == "5723f824f22dc78f014c5cf0115a113d5a05aa98"
    assert receipt["current_tree"] == git_tree(prior)
    assert receipt["observer_lines"] == [191,195] and receipt["pilot_pins"] == 24
    assert receipt["authority"] == "HOLD" and receipt["negative_controls"] == 3
    assert old["groups"].keys() == accepted["groups"].keys()
    for run,n,p in ((old,3806,3026),(accepted,3809,3031)):
        assert (run["tests"],run["properties"]) == (n,p)
        assert sum(run["groups"].values()) == run["case_total_ms"] <= run["junit_ms"]
    # Separate replay from service timings. Verify the exact tree after each sample.
    replay = []
    for i in range(4):
        start = perf_counter_ns()
        restored = p10_0_predecessor_rows(rows)
        elapsed = perf_counter_ns()-start
        assert git_tree(restored) == "c6021524577e72e7ab0a7ff1c4a028d558448c37"
        if i:
            replay.append(elapsed)
    cells = [p10_2l_pair(route,depth) for route in ("networkx","scipy") for depth in (1,32)]
    assert sum(len(c["pairs_ns"]) for c in cells) == 32
    record_testsuite_property("p10_2l_validation_and_traversal_costs",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "accepted":accepted["receipt"],"replay_ns":replay,"measurements":cells,
        "arms":["prior_traversal","typed_traversal"],"parity":False,"production_changed":False,
        "timing_gate":False,"authority":"HOLD","OI10":"OPEN"},sort_keys=True))


def test_p10_2l1_exception_isolation(record_testsuite_property):
    rows = tree_rows()
    prior = p10_2l1_predecessor_rows(rows)
    m = p10_2l1_manifest()
    assert m["originals"] == P10_2L1_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_2m_predecessor_rows(rows)) == m["expected"][2] == 3103
    assert blob_id((ROOT/P10_2L1_REPORT).read_bytes()) == m["report"] == {p:h for p,_,h in rows}[P10_2L1_REPORT]
    assert all(p.startswith(("tests/","docs/")) for p in P10_2L1_ORIGINALS)
    assert m["failed"]["github_run_id"] == "52142779527"
    assert m["failed"]["source_profile_id"] == "G3.0.115"
    assert m["failed"]["bundle_sha256"] == "969531c11116a0c8fbd9d7d015c4f41c59aa993159fbe38c37795c843a5d1ca8"
    source = json.loads(p9_2_decode(m["previous"],1024*1024))
    assert source["source"] == m["failed"]["source_commit_sha"] == "8072132d44f3d683bfadd53dd8fed595be4b67e8"
    assert source["current_tree"] == git_tree(prior)
    assert m["outcome"] == {"tests":3810,"failures":1,"errors":0,"skipped":0}
    assert source["authority"] == "HOLD" and len(source["measurements"]) == 4
    before = p10_2l1_registry()
    failures = [p10_2l_pair(route,1,fault=True) for route in ("networkx","scipy")]
    p10_2l1_unchanged(before)
    record_testsuite_property("p10_2l1_exception_isolation",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "failed":m["failed"],"parent_classes":len(before[2]),"bindings_preserved":True,
        "failure_cleanup":{r["route"]:r["closed"] for r in failures},
        "authority":"HOLD","OI10":"OPEN","production_changed":False},sort_keys=True))


def test_p10_2m_historical_tree_reuse(record_testsuite_property):
    from time import perf_counter_ns

    rows = tree_rows()
    prior = p10_2m_predecessor_rows(rows)
    m = p10_2m_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_3_predecessor_rows(rows)) == m["expected"][2] == 3105
    assert m["originals"] == P10_2M_ORIGINALS and m["authority"] == "HOLD"
    assert blob_id((ROOT/P10_2M_REPORT).read_bytes()) == m["report"] == {p:h for p,_,h in rows}[P10_2M_REPORT]
    for path in m["prefixes"]:
        p10_2m_parent_doc(path, rows)
    accepted = m["accepted"]
    assert accepted["github_run_id"] == "52155633390" and accepted["source_profile_id"] == "G3.0.115"
    assert accepted["bundle_sha256"] == "0bb9aed63f85e171e5aaa9f222a2a006cbe3792923848e32b7eb755a3212d338"
    source = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert source["source"] == accepted["source_commit_sha"] == "a59a3b1b525aa5570a90684b31cdeadbd0be4843"
    assert source["current_tree"] == p10_2m_uncached(prior)
    assert source["bindings_preserved"] is True and source["authority"] == "HOLD"
    assert source["failure_cleanup"] == {r:[r,"reference"] for r in ("networkx","scipy")}

    cache = p10_2m_cached
    cache.cache_clear()
    sample = [["a","100644","0"*40], ["b","100644","1"*40]]
    original = git_tree(sample)
    assert git_tree([r[:] for r in sample]) == original == p10_2m_uncached(sample)
    assert cache.cache_info().hits == 1
    for field, replacement in enumerate(("c","100755","2"*40)):
        old = sample[0][field]
        sample[0][field] = replacement
        assert original != git_tree(sample) == p10_2m_uncached(sample)
        sample[0][field] = old
        assert git_tree(sample) == original
    assert git_tree(sample[:1]) != original
    assert git_tree(sample + [["c","100644","3"*40]]) != original
    assert git_tree(sample[::-1]) == original and cache.cache_info().misses == 7
    state = cache.cache_info()
    assert git_tree(iter(sample)) == original and cache.cache_info() == state
    for invalid, error in ((sample+sample, AssertionError), ([["x","100600","0"*40]], AssertionError),
                           ([["x","100644","z"*40]], ValueError)):
        for fn in (p10_2m_uncached, git_tree, git_tree):
            with pytest.raises(error):
                fn(invalid)
    assert cache.cache_info().currsize == state.currsize
    for i in range(P10_6_CACHE_SLOTS):
        git_tree([[str(i),"100644","0"*40]])
    state = cache.cache_info()
    assert state.currsize == state.maxsize == P10_6_CACHE_SLOTS
    assert cache.usage()[0] <= P10_7F_ROW_BUDGET == 131072
    oversized = [[str(i),"100644","0"*40] for i in range(P10_6_CACHE_ROWS + 1)]
    assert git_tree(oversized) == p10_2m_uncached(oversized)
    assert cache.cache_info() == state
    assert git_tree(sample) == original and cache.cache_info().misses == state.misses + 1

    cache.cache_clear()
    timings = []
    for i in range(4):
        start = perf_counter_ns()
        restored = p10_0_predecessor_rows(rows)
        timings.append(perf_counter_ns() - start)
        if i == 0:
            baseline = restored
            cold = cache.cache_info()
            assert 0 < cold.misses <= cold.maxsize
            assert p10_2m_uncached(baseline) == "c6021524577e72e7ab0a7ff1c4a028d558448c37"
        else:
            assert restored == baseline
            assert cache.cache_info().misses == cold.misses
            assert cache.cache_info().hits == cold.hits + i * (cold.hits + cold.misses)
    record_testsuite_property("p10_2m_historical_tree_reuse", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "accepted":accepted,"cold_ns":timings[0],"warm_ns":timings[1:],
        "cold_cache":cold._asdict(),"warm_hits":3*(cold.hits+cold.misses),
        "timing_gate":False,"production_changed":False,"authority":"HOLD","OI10":"OPEN"},sort_keys=True))


def p10_3_currentness():
    import json
    from audit_engine.semantic_audit.evolution import (
        SemanticGraphEvolutionService, IncrementalReverificationService,
        IncrementalReverificationExecutor, ReverificationReplayCatalog)
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from audit_engine.semantic_audit.verification.registry import VerifierRegistry
    from audit_engine.semantic_audit.verification.service import VerificationService
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge

    def graph(case):
        pairs = [("A","B",True), ("A","B",True), ("A","B",1), ("A","B",1.0),
                 ("A","C",None), ("B","D",2), ("C","D",3)]
        if case == "order":
            pairs.reverse()
        if case == "typed":
            pairs[0] = ("A","B",1)
        if case == "delete":
            pairs.pop(1)
        if case == "insert":
            pairs.append(("A","D",0))
        if case == "outside":
            pairs.append(("E","F",4))
        return SemanticGraph([SemanticNode(k,"item") for k in "ABCDEF"],
            [SemanticEdge(a,b,"IMPORTS",{"value":[v]}) for a,b,v in pairs])

    from audit_engine.semantic_audit.evolution.replay import (
        ReplaySelectionMode, rebase_verification_obligation, graph_query_from_analysis)
    from audit_engine.semantic_audit.evolution.conservative_path import assess_conservative_path
    from graph_engine.model.versioned_snapshot import encode_working_graph
    from audit_engine.semantic_audit.verification.models import VerificationObligation

    def wire(value):
        return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",",":"))

    def execute(g, q, ctx, route):
        service = SemanticGraphAnalysisService(g, semantic_context=ctx, traversal_backend=route)
        try:
            value = service.analyze(q)
            assert len(service.memory) == 1
            if route != "reference" and q.query_type is QueryType.PATH and "relation_types" not in q.constraints:
                counters = value.metadata["backend_analysis_execution"]
                assert counters["native_adjacency_lookups"] > 0 and counters["native_edge_occurrences_read"] > 0
                assert counters["parity_verified_walks"] == counters["walks_succeeded"] > 0
            return value, service.memory
        finally:
            service.engine.close()

    def binding(g, q, ctx, route):
        return encode_working_graph(g), wire(q.to_dict()), wire(ctx.to_dict()), route

    def compare(kind, mode, route, case):
        constraints = {"target_entity":"D"} if kind is QueryType.PATH else {}
        if mode == "explicit":
            constraints["relation_types"] = ["IMPORTS"]
        if mode == "empty":
            constraints["relation_types"] = []
        sources = ("D",) if kind is QueryType.IMPACT else ("A",)
        q = GraphQuery("current-" + kind.value, kind, sources, constraints)
        before, after = graph("same"), graph(case)
        initial = SemanticContext()
        ctx = SemanticContext(projection_contract_version="v2") if case == "context" else initial
        captured = binding(before, q, initial, route)
        old, memory = execute(before, q, initial, route)
        old_wire = wire(old.to_dict())
        if case == "same":
            altered = GraphQuery(q.query_id, kind, sources, dict(constraints, max_depth=7))
            assert binding(before, altered, initial, route) != captured
            assert binding(before, q, initial, "networkx" if route == "reference" else "reference") != captured
        detached = memory.get(old.analysis_id)
        assert detached is not old and wire(detached.to_dict()) == old_wire
        detached.metadata["external_edit"] = True
        assert wire(memory.get(old.analysis_id).to_dict()) == old_wire
        ev = SemanticGraphEvolutionService().compare(before_graph=before, after_graph=after,
                                                     after_context=ctx, artifacts=[old])
        plan = IncrementalReverificationService().assess(evolution=ev, artifacts=[old])
        conservative = assess_conservative_path(evolution=ev, artifacts=[old])
        catalog = ReverificationReplayCatalog()
        catalog.add_analysis(old)
        executor = IncrementalReverificationExecutor(VerificationService(VerifierRegistry()))
        result = executor.execute(evolution=ev, assessment=plan, catalog=catalog, after_graph=after)
        assert len(result.task_executions) == len(plan.reverification_plan.tasks)
        assert len(result.analyses) <= 1
        if not result.succeeded:
            assert kind is QueryType.IMPACT and not result.analyses and not result.replacements
            assert len(result.task_executions) == 1 and "not replayable" in result.task_executions[0].message
        snapshot = ev.after_snapshot
        retained = memory.get(old.analysis_id, current_graph_fingerprint=snapshot.graph_fingerprint,
                              current_semantic_context_fingerprint=snapshot.semantic_context_fingerprint)
        assert (retained is not None) == (case in ("same","order"))
        assert ev.graph_delta.is_noop == (case in ("same","order"))
        validity = ev.invalidation_report.artifacts[0].validity.value
        assert validity == ("current" if case in ("same","order") else
                            "stale" if case == "context" else "recheck_required")

        # Exercise the opt-in implementation separately from the legacy plan.
        from audit_engine.semantic_audit.evolution.reconciliation import OrderedAnalysisSession
        session = OrderedAnalysisSession(q, traversal_backend=route)
        first, first_action = session.resolve(before, semantic_context=initial)
        assert first_action == "refresh" and wire(first.to_dict()) == old_wire
        first.metadata["caller_edit"] = True
        candidate, action = session.resolve(after, semantic_context=ctx)
        assert (action == "retain") == (case == "same")
        assert action in ("retain", "refresh")
        retry, retry_action = session.resolve(after, semantic_context=ctx)
        assert retry_action == "retain" and retry is not candidate
        assert wire(retry.to_dict()) == wire(candidate.to_dict())
        assert binding(before, q, initial, route) == captured
        oracle, _ = execute(graph(case), GraphQuery(**json.loads(captured[1])), ctx, route)
        assert wire(candidate.to_dict()) == wire(oracle.to_dict())
        reference, _ = execute(graph(case), q, ctx, "reference")
        def differences(left, right):
            a, b = left.to_dict(), right.to_dict()
            assert a.keys() == b.keys()
            return sorted(k for k in a if wire(a[k]) != wire(b[k]))
        assert not set(differences(oracle, reference)) - {"metadata"}
        changed = differences(old, oracle)
        replay_diff = differences(result.analyses[0], reference) if result.analyses else None
        if replay_diff:
            assert mode == "default" and kind in (QueryType.STRUCTURAL, QueryType.PATH)
            assert graph_query_from_analysis(old).constraints["relation_types"] == []
            assert "relation_types" not in q.constraints and "status" in replay_diff
        if kind is QueryType.PATH and case == "order" and mode != "empty":
            assert old.analysis_id == oracle.analysis_id and "evidence" in changed and "observations" in changed
            assert not result.analyses and not conservative.reverification_plan.tasks
            try:
                memory.record(oracle)
            except ValueError as exc:
                assert "identity collision" in str(exc)
            else:
                raise AssertionError("different same-ID content overwrote prior memory")
        assert wire(memory.get(old.analysis_id).to_dict()) == old_wire
        obligation = VerificationObligation.from_analysis_result(old, obligation_type="currentness")
        outcomes = {}
        for selection in ReplaySelectionMode:
            rebased = rebase_verification_obligation(obligation, predecessor_analysis=old,
                successor_analysis=candidate, selection_mode=selection)
            successor = rebased.obligation
            outcomes[selection.value] = rebased.status.value
            assert (successor is not None) == (rebased.status.value == "replayed")
            if successor is not None:
                assert successor.source_analysis_id == candidate.analysis_id
                assert set(successor.evidence_ids) <= {e.evidence_id for e in candidate.evidence}
                assert set(successor.observation_ids) <= {o.observation_id for o in candidate.observations}
            if selection is ReplaySelectionMode.ANALYSIS_SCOPE:
                assert successor is not None
        return dict(kind=kind.value, mode=mode, route=route, case=case, validity=validity,
                    action=action, changed=changed, replay_diff=replay_diff, obligations=outcomes,
                    unsupported=not result.succeeded, tasks=len(result.task_executions), conservative=len(conservative.reverification_plan.tasks))

    return [compare(kind, mode, route, case)
            for kind in QueryType
            for mode in (("default","explicit","empty") if kind in (QueryType.STRUCTURAL,QueryType.PATH)
                         else ("default",))
            for route in ("reference","networkx","scipy")
            for case in ("same","order","typed","delete","insert","outside","context")]


def test_p10_3_currentness(record_testsuite_property):
    """Distinguish source inventory, observed calls, and differential results."""
    import subprocess
    import sys

    rows = tree_rows()
    prior = p10_3_predecessor_rows(rows)
    m = p10_3_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_3a_predecessor_rows(rows)) == m["expected"][2] == 3107
    assert m["authority"] == "HOLD" and m["originals"] == P10_3_ORIGINALS
    assert blob_id((ROOT/P10_3_REPORT).read_bytes()) == m["report"] == {p:h for p,_,h in rows}[P10_3_REPORT]
    for path in m["prefixes"]:
        p10_3_parent_doc(path, rows)
    accepted = m["accepted"]
    source = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert accepted["github_run_id"] == "52159713423" and accepted["source_profile_id"] == "G3.0.115"
    assert accepted["source_commit_sha"] == source["source"] == "2e08ea63a05fe27a51b80c9b288ff37dece67e21"
    assert source["current_tree"] == git_tree(prior)
    assert source["cold_cache"]["misses"] == 27 and source["warm_hits"] == 81
    assert source["authority"] == "HOLD" and not source["production_changed"]
    roots = ("graph_engine/",) + tuple("audit_engine/semantic_audit/" + name + "/" for name in
                                     ("graph","evolution","verification","rules","findings"))
    population = {p:h for p,_,h in rows if p.startswith(roots) and p.endswith(".py")}
    expected = dict(m["inventory"])
    for path, raw in p10_3a_sources().items():
        if path.startswith("audit_engine/"):
            assert expected[path] == blob_id(raw)
            expected[path] = p10_3a_manifest()["after"][path]
    for path, raw in p10_4a_sources().items():
        if path.startswith("audit_engine/"):
            assert expected[path] == blob_id(raw)
            expected[path] = p10_4a_manifest()["after"][path]
    assert population == expected and len(population) == 138
    for path, oid in population.items():
        raw = (ROOT/path).read_bytes()
        assert blob_id(raw) == oid
        ast.parse(raw, filename=path)

    # Keep instrumentation and all temporary result stores inside the worker.
    script = """
import json, runpy, sys
from pathlib import Path
assert __debug__
sys.path.insert(0,sys.argv[1])
fn = runpy.run_path(sys.argv[2], run_name="_p10_3_worker")["p10_3_currentness"]
seen = set()
def observe(frame, event, arg):
    if event == "call" and frame.f_code.co_flags & 1 and not frame.f_code.co_name.startswith("<"):
        seen.add(frame.f_code.co_filename)
sys.setprofile(observe)
try:
    cells = fn()
finally:
    sys.setprofile(None)
root = Path(sys.argv[1])
paths = sorted({Path(p).relative_to(root).as_posix() for p in seen if Path(p).is_relative_to(root)})
print(json.dumps([cells, paths], allow_nan=False))
"""
    completed = subprocess.run([sys.executable,"-I","-B","-c",script,str(ROOT),
        str(ROOT/"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py")],
        cwd=ROOT, capture_output=True, text=True, timeout=90, check=False)
    assert completed.returncode == 0, completed.stderr[-4000:]
    cells, paths = json.loads(completed.stdout)
    observed = sorted(set(paths) & set(population))
    assert "graph_engine/algorithms/bounded_traversal.py" in observed
    for module in ("delta","execution","impact","incremental","invalidation","propagation","replay","reverification"):
        assert "audit_engine/semantic_audit/evolution/" + module + ".py" in observed
    assert len(cells) == len({(c["kind"],c["mode"],c["route"],c["case"]) for c in cells}) == 168
    assert sum(c["action"] == "retain" for c in cells) == 24
    assert sum(len(c["obligations"]) for c in cells) == 504
    assert sum(bool(c["replay_diff"]) for c in cells) <= 18
    assert sum(c["unsupported"] for c in cells) <= 15
    assert sum(c["replay_diff"] == [] for c in cells) >= 45
    record_testsuite_property("p10_3_currentness", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "accepted":accepted,"inventory":len(population),"observed":observed,"cells":cells,
        "production_changed":True,"opt_in_session":True,"reuse_authorized":False,"authority":"HOLD","OI10":"OPEN"},sort_keys=True))


def p10_3a_prior(path):
    raw = p10_3b_prior(path)
    if path not in P10_3A_SOURCES:
        return raw
    m = p10_3a_manifest()
    assert blob_id(raw) == m["after"][path]
    if path == P9_2A_OI10:
        old, new = (v.encode() for v in m["census_edit"])
        assert raw.count(new) == 1
        raw = raw.replace(new, old, 1)
    else:
        raw = raw[:m["prefix_bytes"]]
    assert blob_id(raw) == P10_3A_ORIGINALS[path]
    return raw


def p10_3a_sources():
    return {path:p10_3a_prior(path) for path in P10_3A_SOURCES}


def p10_3a_faults():
    """Independent session lifecycle and refusal controls in the worker."""
    from unittest.mock import patch
    from audit_engine.semantic_audit.evolution.reconciliation import OrderedAnalysisSession
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge

    def reject(error, call):
        try:
            call()
        except error:
            return
        raise AssertionError("missing refusal")

    ctx = SemanticContext()
    graph = SemanticGraph([SemanticNode(k,"item") for k in "AB"], [SemanticEdge("A","B","IMPORTS")])
    query = GraphQuery("fault", QueryType.STRUCTURAL, ("A",), {"relation_types":["IMPORTS"]})
    session = OrderedAnalysisSession(query)
    query.constraints["relation_types"].clear()
    def resolve():
        return session.resolve(graph, semantic_context=ctx)
    original, action = resolve()
    assert action == "refresh" and original.discovered_entities
    empty, _ = OrderedAnalysisSession(query).resolve(graph, semantic_context=ctx)
    assert not empty.discovered_entities
    reject(ValueError, lambda: OrderedAnalysisSession(original))
    reject(ValueError, lambda: OrderedAnalysisSession(query, traversal_backend="unknown"))
    reject(ValueError, lambda: OrderedAnalysisSession(GraphQuery(
        "impact", QueryType.IMPACT, ("A",), {"max_depth":2})))
    reject(ValueError, lambda: session.resolve(graph, semantic_context=None))
    reject(ValueError, lambda: OrderedAnalysisSession(GraphQuery("multi",QueryType.IMPACT,("A","B"))))
    real = SemanticGraphAnalysisService.analyze
    calls = []
    def fail(service, request):
        calls.append("failure")
        reject(RuntimeError, resolve)
        raise ArithmeticError("injected analyzer fault")
    with patch.object(SemanticGraphAnalysisService, "analyze", fail):
        assert resolve()[1] == "retain" and not calls
        graph.edges.clear()
        reject(ArithmeticError, resolve)
        assert calls == ["failure"]
    def change(service, request):
        value = real(service, request)
        graph.edges.append(SemanticEdge("A","B","IMPORTS"))
        return value
    with patch.object(SemanticGraphAnalysisService, "analyze", change):
        reject(ValueError, resolve)
    retained, action = resolve()
    assert action == "retain" and retained.to_dict() == original.to_dict()
    graph.edges.clear()
    fresh, action = resolve()
    assert action == "refresh" and not fresh.discovered_entities
    return {"retry_without_execution":True,"reentry_refused":True,"post_compute_drift_refused":True,
            "prior_survived_failure":True,"detached_query":True,"unsupported_refused":True}


def test_p10_3a_ordered_session(record_testsuite_property):
    rows = tree_rows()
    prior = p10_3a_predecessor_rows(rows)
    m = p10_3a_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_3b_predecessor_rows(rows)) == m["expected"][2] == 3109
    assert m["authority"] == "HOLD" and m["originals"] == P10_3A_ORIGINALS
    assert set(m["after"]) == set(P10_3A_SOURCES)
    assert blob_id((ROOT/P10_3A_REPORT).read_bytes()) == m["report"] == {p:h for p,_,h in rows}[P10_3A_REPORT]
    for path in m["prefixes"]:
        p10_3a_parent_doc(path, rows)
    accepted = m["accepted"]
    source = json.loads(p9_2_decode(m["previous"], 1024*1024))
    assert accepted["github_run_id"] == "52162450225" and accepted["source_profile_id"] == "G3.0.115"
    assert accepted["source_commit_sha"] == source["source"] == "f37c8210410038c881ebd3541f140b4a49a29b30"
    assert source["current_tree"] == git_tree(prior) and source["authority"] == "HOLD"
    assert len(source["cells"]) == 168 and sum(bool(c["replay_diff"]) for c in source["cells"]) == 18
    assert sum(c["unsupported"] for c in source["cells"]) == 15
    engines = ("audit_engine/", "graph_engine/")
    live = {p:(mode,h) for p,mode,h in p10_4a_predecessor_rows(rows) if p.startswith(engines)}
    previous = {p:(mode,h) for p,mode,h in prior if p.startswith(engines)}
    assert live.keys() == previous.keys()
    assert {p for p in live if live[p] != previous[p]} == {"audit_engine/semantic_audit/evolution/reconciliation.py"}
    for path,raw in p10_3a_sources().items():
        assert blob_id(raw) == {p:h for p,_,h in prior}[path]
        assert m["after"][path] == {p:h for p,_,h in p10_3b_predecessor_rows(rows)}[path]
    script = """
import json, runpy, sys
assert __debug__
sys.path.insert(0,sys.argv[1])
worker=runpy.run_path(sys.argv[2], run_name="_p10_3a_worker")
print(json.dumps(worker["p10_3a_faults"]()))
"""
    import sys, subprocess
    run = subprocess.run([sys.executable,"-I","-B","-c",script,str(ROOT),
        str(ROOT/"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py")],
        cwd=ROOT, capture_output=True, text=True, timeout=90, check=False)
    assert run.returncode == 0, run.stderr[-4000:]
    controls = json.loads(run.stdout)
    assert len(controls) == 6 and all(v is True for v in controls.values())
    record_testsuite_property("p10_3a_ordered_session", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "controls":controls,"accepted":accepted,"default_changed":False,
        "authority":"HOLD","OI10":"OPEN"},sort_keys=True))


def p10_3b_prior(path):
    raw = p10_4a_prior(path)
    if path not in (P9_2A_CONSUMER, P9_2A_OI10):
        return raw
    m = p10_3b_manifest()
    assert blob_id(raw) == m["after"][path]
    old, new = (v.encode() for v in m["edits"][path])
    assert raw.count(new) == 1
    raw = raw.replace(new, old, 1)
    assert blob_id(raw) == P10_3B_ORIGINALS[path]
    return raw


def test_p10_3b_consumer_reconciliation(record_testsuite_property):
    rows = tree_rows()
    prior = p10_3b_predecessor_rows(rows)
    m = p10_3b_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_4a_predecessor_rows(rows)) == m["expected"][2] == 3111
    assert m["authority"] == "HOLD" and m["originals"] == P10_3B_ORIGINALS
    assert m["failed"]["github_run_id"] == "52208870558"
    assert m["failed"]["source_commit_sha"] == m["previous"]["source"] == "a659a6f7531a6d856f966da0a8476f7d4c3a3da5"
    assert m["failed"]["bundle_sha256"] == "3270eeb558a09735a6b03e76df7ba467dd5b428dcc08db51fd726f439260390d"
    assert git_tree(prior) == m["previous"]["current_tree"]
    assert len(m["previous"]["controls"]) == 6 and all(m["previous"]["controls"].values())
    assert blob_id((ROOT/P10_3B_REPORT).read_bytes()) == m["report"] == {p:h for p,_,h in rows}[P10_3B_REPORT]
    for path in m["prefixes"]:
        p10_3b_parent_doc(path, rows)
    assert set(m["after"]) == {P9_2A_CONSUMER,P9_2A_OI10}
    for path in m["after"]:
        assert blob_id(p10_3b_prior(path)) == {p:h for p,_,h in prior}[path]
        with pytest.raises(AssertionError):
            p10_3b_predecessor_rows([[p,mode,"0"*40 if p == path else h] for p,mode,h in rows])
    assert [r for r in p10_4a_predecessor_rows(rows) if r[0].startswith(("audit_engine/","graph_engine/"))] == [
        r for r in prior if r[0].startswith(("audit_engine/","graph_engine/"))]
    path = "audit_engine/semantic_audit/evolution/reconciliation.py"
    assert blob_id((ROOT/path).read_bytes()) == m["session"] == p10_3a_manifest()["after"][path]
    record_testsuite_property("p10_3b_consumer_reconciliation", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "failed":m["failed"],"session":m["session"],"production_changed":False,"authority":"HOLD"},sort_keys=True))


def p10_4_publication_worker():
    """Private, one-writer experiment with trusted, separately held expected bytes."""
    import json
    import os
    from pathlib import Path
    from tempfile import TemporaryDirectory, NamedTemporaryFile
    from unittest.mock import patch
    from audit_engine.semantic_audit.evolution.reconciliation import OrderedAnalysisSession
    from audit_engine.semantic_audit.evolution.serialization import write_json_artifact
    from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
    from audit_engine.semantic_audit.graph.analysis.serialization import AnalysisArtifactSerializer as Serializer
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge

    def wire(value):
        return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",",":")).encode()

    def admit(raw, expected):
        if type(raw) is not bytes or len(raw) > 1024*1024:
            raise ValueError("size or type")
        value = json.loads(raw.decode("utf-8"))
        if wire(value) != raw or raw != expected:
            raise ValueError("noncanonical or different from trusted capture")
        return value

    def publish(path, raw, expected, fault):
        admit(raw, expected)
        with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            stage = Path(stream.name)
            try:
                stream.write(raw[:len(raw)//2] if fault == "short" else raw)
                stream.flush()
                if fault == "flush":
                    raise OSError("injected before sync")
                os.fsync(stream.fileno())
                stream.close()
                admit(stage.read_bytes(), expected)
                if fault == "replace":
                    raise OSError("injected before replacement")
                os.replace(stage, path)
                if fault == "ack":
                    raise OSError("injected lost acknowledgment")
            finally:
                stream.close()
                stage.unlink(missing_ok=True)

    from audit_engine.semantic_audit.graph.analysis import serialization as storage
    from audit_engine.semantic_audit.evolution.serialization import read_json_artifact
    from contextlib import contextmanager

    @contextmanager
    def refuses(error):
        try:
            yield
        except error:
            return
        raise AssertionError("fault was not rejected")

    original_temp = storage.tempfile.NamedTemporaryFile
    def truncated(*args, **kwargs):
        stream = original_temp(*args, **kwargs)
        write = stream.write
        stream.write = lambda data: write(data[:12])
        return stream

    def corrupt(*args, **kwargs):
        stream = original_temp(*args, **kwargs)
        write = stream.write
        stream.write = lambda data: write(b"!" + data[1:])
        return stream

    def exercise(write, read, path, previous):
        write()
        expected = path.read_bytes()
        assert read()["result_count"] == 1
        path.write_bytes(previous)
        for obj, attr, options in (
            (storage.tempfile,"NamedTemporaryFile",dict(new=truncated)),
            (storage.tempfile,"NamedTemporaryFile",dict(new=corrupt)),
            (os,"fsync",dict(side_effect=OSError("sync"))),
            (os,"replace",dict(side_effect=OSError("replace"))),
        ):
            with patch.object(obj, attr, **options), refuses(OSError):
                write()
            assert path.read_bytes() == previous
            assert not list(path.parent.glob(".audit-*"))
        with patch.object(storage, "_sync_directory", side_effect=OSError("ack")), refuses(storage.PublicationUncertain):
            write()
        assert path.read_bytes() == expected and read()["result_count"] == 1
        write()
        assert path.read_bytes() == expected
        for bad in (expected[:-1], b"\xff", previous, expected+b" ", b'{"a":1,"a":2}',
                    b'{"result_count":true}', b'{"x":NaN}', b'{"x":1e999}', b'"\\ud800"'):
            path.write_bytes(bad)
            with refuses(ValueError):
                read()
        path.write_bytes(expected)
        with patch.object(storage,"MAX_ARTIFACT_BYTES",12):
            with refuses(ValueError):
                read()
            with refuses(ValueError):
                write()
        assert path.read_bytes() == expected

    reports = []
    with TemporaryDirectory() as directory:
        for route in ("reference","networkx","scipy"):
            path = Path(directory)/route
            g = SemanticGraph([SemanticNode(k,"item") for k in "ABC"], [
                SemanticEdge("A","B","IMPORTS",{"value":[v]}) for v in (True,1,1.0)])
            q = GraphQuery("publish", QueryType.STRUCTURAL, ("A",))
            session = OrderedAnalysisSession(q, traversal_backend=route)
            ctx = SemanticContext()
            old, _ = session.resolve(g, semantic_context=ctx)
            g.edges.append(SemanticEdge("A","C","IMPORTS"))
            new, action = session.resolve(g, semantic_context=ctx)
            assert action == "refresh" and old.analysis_id != new.analysis_id
            previous = wire(Serializer.bundle_to_dict([old]))
            value = Serializer.bundle_to_dict([new])
            raw = wire(value)
            assert raw != previous
            writers = (lambda: Serializer.write_bundle([new], path),lambda: write_json_artifact(value, path))
            readers = (lambda: Serializer.read_bundle(path, expected_results=[new]),
                       lambda: read_json_artifact(path, expected=value))
            for write, read in zip(writers, readers):
                exercise(write, read, path, previous)
                assert wire(read()) == raw
            path.write_bytes(previous)
            with refuses(ValueError):
                write_json_artifact({"bad":float("nan")}, path)
            assert path.read_bytes() == previous
            malformed = [raw[:-1], b"\xff", previous, raw+b" ", b'{"result_count":1,'+raw[1:],
                         wire(dict(value,result_count=True)), wire(dict(value,extra=0)),
                         wire(dict(value,results=[])), wire(dict(value,schema_version="unknown")),
                         b'{"x":NaN}', b"x"*(1024*1024+1)]
            for data in malformed:
                try:
                    publish(path, data, raw, None)
                except ValueError:
                    assert path.read_bytes() == previous
                else:
                    raise AssertionError("invalid candidate published")
            for fault in ("short","flush","replace","ack"):
                try:
                    publish(path, raw, raw, fault)
                except (OSError,ValueError):
                    expected = raw if fault == "ack" else previous
                    assert wire(admit(path.read_bytes(), expected)) == expected
                else:
                    raise AssertionError("missing fault")
            publish(path, raw, raw, None)
            assert path.read_bytes() == raw
            reports.append(dict(route=route,rejections=len(malformed),faults=4,writer_faults=10,reader_rejections=20))
        assert {p.name for p in Path(directory).iterdir()} == {r["route"] for r in reports}
    return reports


def test_p10_4_publication_pilot(record_testsuite_property):
    import sys, subprocess
    script = """
import json, runpy, sys
assert __debug__
sys.path.insert(0,sys.argv[1])
worker=runpy.run_path(sys.argv[2], run_name="_p10_4_worker")
print(json.dumps(worker["p10_4_publication_worker"]()))
"""
    run = subprocess.run([sys.executable,"-I","-B","-c",script,str(ROOT),
        str(ROOT/"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py")],
        cwd=ROOT, capture_output=True, text=True, timeout=90, check=False)
    assert run.returncode == 0, run.stderr[-4000:]
    reports = json.loads(run.stdout)
    assert reports == [dict(route=r,rejections=11,faults=4,writer_faults=10,reader_rejections=20)
                       for r in ("reference","networkx","scipy")]
    record_testsuite_property("p10_4_publication_pilot", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(tree_rows()),
        "routes":reports,"durability_established":False,"production_changed":True,
        "authority":"HOLD"},sort_keys=True))


def p10_4a_prior(path):
    raw = p10_4b_prior(path)
    if path not in P10_4A_SOURCES:
        return raw
    m = p10_4a_manifest()
    assert blob_id(raw) == m["after"][path]
    old, new = (v.encode() for v in m["edits"][path])
    assert raw.count(new) == 1
    raw = raw.replace(new, old, 1)
    assert blob_id(raw) == P10_4A_ORIGINALS[path]
    return raw


def p10_4a_sources():
    return {path:p10_4a_prior(path) for path in P10_4A_SOURCES}


def test_p10_4a_publication_contract(record_testsuite_property):
    rows = tree_rows()
    prior = p10_4a_predecessor_rows(rows)
    m = p10_4a_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_4b_predecessor_rows(rows)) == m["expected"][2] == 3113
    assert m["originals"] == P10_4A_ORIGINALS and set(m["after"]) == set(P10_4A_SOURCES)
    assert m["accepted"]["github_run_id"] == "52213522354"
    assert m["accepted"]["source_commit_sha"] == m["pilot"]["source"] == "d6ebe53676473ecd4575bbed9bfc49a85feaf1bf"
    assert m["accepted"]["bundle_sha256"] == "a7dc62148ace63a8c74448aa7aa7276ac705a1c4d132f122f5f2d585ac5ece7e"
    assert git_tree(prior) == m["pilot"]["current_tree"]
    assert sum(x["partial_writes"] for x in m["pilot"]["routes"]) == 6
    assert blob_id((ROOT/P10_4A_REPORT).read_bytes()) == m["report"] == {p:h for p,_,h in rows}[P10_4A_REPORT]
    for path in m["prefixes"]:
        p10_4a_parent_doc(path, rows)
    for path,raw in p10_4a_sources().items():
        assert blob_id(raw) == {p:h for p,_,h in prior}[path]
        with pytest.raises(AssertionError):
            p10_4a_predecessor_rows([[p,mode,"0"*40 if p == path else h] for p,mode,h in rows])
    assert {p for p in P10_4A_SOURCES if p.startswith("audit_engine/")} == {
        "audit_engine/semantic_audit/evolution/serialization.py",
        "audit_engine/semantic_audit/graph/analysis/serialization.py"}
    record_testsuite_property("p10_4a_publication_contract",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "accepted":m["accepted"],"writers":2,"scope":"trusted_single_writer","authority":"HOLD"},sort_keys=True))


def p10_4b_prior(path):
    raw = p10_7a_prior(path)
    if path not in P10_4B_ORIGINALS or not path.startswith("tests/structural_organization/test_oi10_"):
        return raw
    m = p10_4b_manifest()
    assert blob_id(raw) == m["after"][path]
    old, new = (v.encode() for v in m["edits"][path])
    assert raw.count(new) == 1
    raw = raw.replace(new, old, 1)
    assert blob_id(raw) == P10_4B_ORIGINALS[path]
    return raw


def test_p10_4b_historical_publication_consumers(record_testsuite_property):
    from unittest.mock import patch
    import test_oi10_p7_1a_constructor_census as census
    rows = tree_rows()
    prior = p10_4b_predecessor_rows(rows)
    m = p10_4b_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_6_predecessor_rows(rows)) == m["expected"][2] == 3115
    assert m["originals"] == P10_4B_ORIGINALS and set(m["after"]) == set(m["edits"])
    assert m["failed"]["github_run_id"] == "52216253080"
    assert m["failed"]["source_commit_sha"] == m["pilot"]["source"] == "89364b08a6846e025186fcde5fefd9a45ac77b04"
    assert m["failed"]["bundle_sha256"] == "c0198115d9451476a47013a4bce23a72f0ada77f948b3a951bf17ce4189a13cc"
    assert git_tree(prior) == m["pilot"]["current_tree"]
    assert sum(x["writer_faults"] for x in m["pilot"]["routes"]) == 30
    assert sum(x["reader_rejections"] for x in m["pilot"]["routes"]) == 60
    assert blob_id((ROOT/P10_4B_REPORT).read_bytes()) == m["report"] == {p:h for p,_,h in rows}[P10_4B_REPORT]
    for path in m["prefixes"]:
        p10_4b_parent_doc(path, rows)
    for path in m["after"]:
        assert blob_id(p10_4b_prior(path)) == {p:h for p,_,h in prior}[path]
        with pytest.raises(AssertionError):
            p10_4b_predecessor_rows([[p,mode,"0"*40 if p == path else h] for p,mode,h in rows])
    assert all(p.startswith(("tests/", "docs/")) for p in P10_4B_ORIGINALS)
    historical = p10_2h1_production()
    assert "7c260855ce25be31faa6d24498a47e9a24181ccd" in historical
    with patch.object(census, "git", side_effect=LookupError("shallow checkout")):
        for oid, raw in historical.items():
            assert census.p102h1_effect_blob(ROOT, oid) == raw and blob_id(raw) == oid
        with pytest.raises(LookupError):
            census.p102h1_effect_blob(ROOT, "0"*40)
    record_testsuite_property("p10_4b_historical_publication_consumers",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "failed":m["failed"],"offline_blobs":sorted(historical),"production_changed":False},sort_keys=True))


def p10_5_authority_worker():
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    import test_oi10_r3e4_envelope_lifecycle as fixture
    from audit_engine.semantic_audit.evolution.serialization import write_json_artifact, read_json_artifact
    from audit_engine.semantic_audit.evolution.reconciliation import OrderedAnalysisSession
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.analysis.engine import GraphAnalysisEngine

    life = fixture.life
    records = []
    counts_by_event = dict(anchor_refusals=0, flag_refusals=0, missing_verifiers=0, verifier_faults=0, engine_closes=0)
    for mode in ("canonical","ordered"):
        for backend in ("reference","networkx"):
            for case in ("order","context","source_absent"):
                for selection in fixture.ReplaySelectionMode:
                    with TemporaryDirectory() as work:
                        root = Path(work)
                        args, prepared, _ = fixture.setup(root, mode, backend, case, selection)
                        verifier = fixture.ObservationContractVerifier()
                        service = fixture.service_for(verifier)
                        raw = life.build_lifecycle_request(**args)
                        anchor = fixture.probe.sha(raw)
                        expected = {"request":raw.decode("utf-8"),"request_sha256":anchor}
                        path = root/"local-request.json"
                        write_json_artifact(expected,path)
                        admitted = read_json_artifact(path,expected=expected)
                        assert fixture.probe.sha(admitted["request"].encode()) == anchor
                        with fixture.no_legacy(), patch.object(service,"verify",wraps=service.verify) as spy:
                            for field in ("expected_lifecycle_request_sha256","expected_admission_sha256",
                                          "expected_preparation_sha256","expected_archive_sha256"):
                                altered = dict(args, expected_lifecycle_request_sha256=anchor)
                                altered[field] = "0"*64
                                try:
                                    life.execute_envelope_lifecycle(verification_service=service, **altered)
                                except life.EnvelopeLifecycleError:
                                    counts_by_event["anchor_refusals"] += 1
                                else:
                                    raise AssertionError(field)
                            assert spy.call_count == 0
                        result, value, calls = fixture.invoke(args,service,verifier)
                        fixture.check_record(value, prepared)
                        eligible = case != "source_absent" and not (
                            mode == "ordered" and selection is fixture.ReplaySelectionMode.EXACT_IDS)
                        assert result.request_sha256 == admitted["request_sha256"]
                        assert calls == ((1,2,1) if eligible else (0,0,0))
                        assert value["status"] == ("locally_reconciled" if eligible else "blocked")
                        assert (value["finding"] is not None) == eligible
                        assert (value["receipt"] is not None) == eligible
                        write_json_artifact(value,path)
                        for flag in life.AUTHORITY_FLAGS:
                            write_json_artifact(dict(value,**{flag:True}),path)
                            try:
                                read_json_artifact(path,expected=value)
                            except ValueError:
                                counts_by_event["flag_refusals"] += 1
                            else:
                                raise AssertionError(flag)
                        write_json_artifact(value,path)
                        assert read_json_artifact(path,expected=value) == value
                        records.append([mode,backend,case,selection.value,value["status"],list(calls)])
                        if not eligible or case != "order" or selection is not fixture.ReplaySelectionMode.ANALYSIS_SCOPE:
                            continue

                        _, missing, counts = fixture.invoke(args,fixture.service_for())
                        assert missing["reason"] == "runtime_verifier_missing" and counts == (0,0,0)
                        fixture.check_record(missing,prepared)
                        counts_by_event["missing_verifiers"] += 1
                        for fault, status in ((RuntimeError("injected"),"failed"),(KeyboardInterrupt(),"interrupted")):
                            with fixture.no_legacy(), patch.object(service,"verify",side_effect=fault) as spy:
                                failed = life.execute_envelope_lifecycle(
                                    expected_lifecycle_request_sha256=anchor, verification_service=service, **args).to_dict()
                            assert spy.call_count == 1 and failed["status"] == status
                            assert failed["receipt"] is failed["finding"] is failed["rule_evaluation"] is None
                            fixture.check_record(failed,prepared)
                            counts_by_event["verifier_faults"] += 1

                        # A failed or interrupted analysis must release its engine and session lock.
                        session = OrderedAnalysisSession(args["query"],traversal_backend=backend)
                        graph = args["predecessor_graph"]
                        context = args["predecessor_context"]
                        real_close = GraphAnalysisEngine.close
                        with patch.object(GraphAnalysisEngine,"close",autospec=True,side_effect=real_close) as close:
                            for fault in (RuntimeError("injected"),KeyboardInterrupt()):
                                with patch.object(SemanticGraphAnalysisService,"analyze",side_effect=fault):
                                    try:
                                        session.resolve(graph,semantic_context=context)
                                    except type(fault):
                                        pass
                                    else:
                                        raise AssertionError("fault swallowed")
                            assert close.call_count == 2
                            assert session.resolve(graph,semantic_context=context)[1] == "refresh"
                            assert session.resolve(graph,semantic_context=context)[1] == "retain"
                            assert close.call_count == 3
                            counts_by_event["engine_closes"] += close.call_count
    return records, counts_by_event


def test_p10_5_authority_and_cleanup(record_testsuite_property):
    import sys, subprocess
    script = """
import json, runpy, sys
assert __debug__
sys.path[:0] = sys.argv[1:3]
worker = runpy.run_path(sys.argv[3],run_name="_p10_5_worker")
print(json.dumps(worker["p10_5_authority_worker"]()))
"""
    directory = ROOT/"tests/structural_organization"
    run = subprocess.run([sys.executable,"-I","-B","-c",script,str(ROOT),str(directory),
        str(directory/"test_f2b6_cumulative_extraction_gate.py")],cwd=ROOT,
        capture_output=True,text=True,timeout=90,check=False)
    assert run.returncode == 0, run.stderr[-4000:]
    records, counts = json.loads(run.stdout)
    assert counts == dict(anchor_refusals=144, flag_refusals=252, missing_verifiers=4, verifier_faults=8, engine_closes=12)
    assert len(records) == len({tuple(row[:4]) for row in records}) == 36
    assert sum(row[4] == "locally_reconciled" for row in records) == 20
    record_testsuite_property("p10_5_authority_and_cleanup",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(tree_rows()),
        "records":records,"controls":counts,"authority":"HOLD","production_changed":False},sort_keys=True))


def p10_6_backend_matrix():
    """Compute one-hop expectations directly from the input edge list."""
    from collections import Counter
    from unittest.mock import patch
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge

    edges = ("abL", "baR", "abL", "aaL", "cbR", "acR", "bcL")
    records = []
    for route, parity in (("reference", True), ("networkx", False), ("networkx", True),
                          ("scipy", False), ("scipy", True)):
        counts = Counter()
        for order in (edges, edges[::-1]):
            graph = SemanticGraph([SemanticNode(i, "T") for i in "abcd"], [
                SemanticEdge(a, b, rel, {"slot":i, "flag":True})
                for i, (a, b, rel) in enumerate(order)])
            service = SemanticGraphAnalysisService(graph, traversal_backend=route, verify_backend_parity=parity)
            traversal = service.engine.traversal_engine
            native = route != "reference"
            try:
                for start in "abcd":
                    for direction in ("incoming", "outgoing", "both"):
                        for relation in (None, "L", "R"):
                            expected = {}
                            for i, (a, b, rel) in enumerate(order):
                                if relation and relation != rel:
                                    continue
                                if ((direction != "incoming" and a == start) or
                                        (direction != "outgoing" and b == start)):
                                    expected[i] = (a, rel, b)
                            constraints = {"direction":direction}
                            if relation:
                                constraints["relation_types"] = [relation]
                            query = GraphQuery(str(counts["queries"]), QueryType.STRUCTURAL, (start,), constraints)
                            if native:
                                adapter = traversal.adapter
                                method = adapter.iter_adjacent_edge_occurrences
                                with patch.object(adapter, "iter_adjacent_edge_occurrences", wraps=method) as calls:
                                    result = service.analyze(query)
                                assert any(c.args[0] == start and c.args[1].value == direction
                                           for c in calls.call_args_list)
                                counts["dispatches"] += 1
                            else:
                                result = service.analyze(query)
                            assert result.metadata["computation_backend"] == (route if native else "python_reference_traversal")
                            assert result.status.value == ("completed" if any(a != b for a,_,b in expected.values()) else "no_match")
                            assert set(result.discovered_entities) == {x for a,_,b in expected.values()
                                                                       for x in (a,b) if x != start}
                            evidence = {}
                            for e in result.evidence:
                                attrs = e.provenance["edge_attributes"]
                                assert attrs["flag"] is True and type(attrs["slot"]) is int
                                assert e.evidence_id not in evidence
                                evidence[e.evidence_id] = attrs["slot"]
                                assert expected[attrs["slot"]] == (e.subject_id,e.predicate,e.object_id)
                            assert sorted(evidence.values()) == sorted(expected)
                            observed = []
                            for o in result.observations:
                                assert o.depth == 1 and len(o.evidence_ids) == 1
                                slot = evidence[o.evidence_ids[0]]
                                assert expected[slot] == (o.subject_id,o.predicate,o.object_id)
                                observed.append(slot)
                            assert sorted(observed) == sorted(expected)
                            counts["queries"] += 1
                            counts["occurrences"] += len(observed)
                            counts["empty"] += int(not expected)
                if native:
                    for error in (RuntimeError("adapter fault"), KeyboardInterrupt("adapter interruption")):
                        before = len(service.memory)
                        query = GraphQuery("retry-"+type(error).__name__, QueryType.STRUCTURAL, ("b",))
                        with patch.object(adapter, "iter_adjacent_edge_occurrences", side_effect=error):
                            try:
                                service.analyze(query)
                            except type(error) as caught:
                                assert caught is error
                            else:
                                raise AssertionError("adapter failure swallowed")
                        assert len(service.memory) == before
                        retry = service.analyze(query)
                        assert len(service.memory) == before + 1 and set(retry.discovered_entities) == {"a","c"}
                        counts["retries"] += 1
            finally:
                service.engine.close()
                counts["closes"] += 1
        records.append([route, parity, dict(counts)])
    return records


def test_p10_6_backend_and_independent_regression(record_testsuite_property):
    rows = tree_rows()
    prior = p10_6_predecessor_rows(rows)
    m = p10_6_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_7_predecessor_rows(rows)) == m["expected"][2] == 3117
    assert m["originals"] == P10_6_ORIGINALS and m["authority"] == "HOLD"
    assert blob_id((ROOT/P10_6_REPORT).read_bytes()) == m["report"] == {p:h for p,_,h in rows}[P10_6_REPORT]
    for path in m["prefixes"]:
        p10_6_parent_doc(path, rows)
    receipt, life = m["accepted"], m["lifecycle"]
    assert receipt["github_run_id"] == "52220063208" and receipt["source_profile_id"] == "G3.0.115"
    assert receipt["source_commit_sha"] == life["source"] == "39263dc688ac459e992798fcc32d3966e9225951"
    assert receipt["bundle_sha256"] == "fc7330598216fef675fd49d554ac56aaa649501ea18df9c29d66a3c144bb6d90"
    assert life["current_tree"] == git_tree(prior) and life["authority"] == "HOLD"
    assert life["controls"] == dict(anchor_refusals=144, flag_refusals=252, missing_verifiers=4,
                                    verifier_faults=8, engine_closes=12)
    assert len(life["records"]) == 36 and sum(r[4] == "locally_reconciled" for r in life["records"]) == 20
    records = p10_6_backend_matrix()
    common = dict(queries=72, occurrences=108, empty=20, closes=2)
    assert records == [["reference", True, common]] + [
        [route, parity, dict(common, dispatches=72, retries=4)]
        for route in ("networkx", "scipy") for parity in (False, True)]
    record_testsuite_property("p10_6_backend_and_independent_regression",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "records":records, "authority":"HOLD", "production_changed":False,
        "regression_scope":"one-hop edge-list oracle", "prior_regression":"not_run"},sort_keys=True))


def test_p10_7_regression_reconciliation(record_testsuite_property):
    rows = tree_rows()
    prior = p10_7_predecessor_rows(rows)
    m = p10_7_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_7a_predecessor_rows(rows)) == m["expected"][2] == 3120
    assert m["originals"] == P10_7_ORIGINALS
    current = {p:h for p,_,h in rows}
    for path in m["prefixes"]:
        p10_7_parent_doc(path, rows)
    assert blob_id((ROOT/P10_7_REPORT).read_bytes()) == current[P10_7_REPORT] == m["report"]
    assert blob_id((ROOT/m["workflow"]).read_bytes()) == current[m["workflow"]] == m["workflow_blob"]
    receipt = m["failed"]
    assert receipt["github_run_id"] == "52222683058"
    assert receipt["source_commit_sha"] == m["backend"]["source"] == "9049b4d9a77f36604efe271926e3a1d5d61659ff"
    assert git_tree(prior) == m["backend"]["current_tree"]
    assert m["regression"]["status"] == "timeout" and m["regression"]["junit"] is None
    assert m["regression"]["log"]["sha256"] == "75ed4bd90e16b337933947217d3d60e549713a1129fcda2372e31544472ee683"
    assert m["markers"] == {".":2793, "F":23, "E":16, "s":8}
    assert [sum(r[2].get(k,0) for r in m["backend"]["records"]) for k in
            ("queries","dispatches","occurrences","retries","closes")] == [360,288,540,16,10]
    assert m["authority"] == m["backend"]["authority"] == "HOLD"
    assert m["residual_status"] == {"R"+str(i):"OPEN" for i in range(1,14)}
    assert m["qualification_status"] == dict({"Q%02d"%i:"OPEN" for i in range(1,10)},Q10="OPEN_DEFERRED")
    assert set(m["controls"]) == {"C%02d"%i for i in range(1,10)}
    assert m["controls"]["C09"] == "BLOCKED"
    paths = {p for p in current if p.startswith("tests/") and p.endswith(".py")
             and (Path(p).name.startswith("test_") or p.endswith("_test.py"))}
    targets = [x.strip()[2:] for x in (ROOT/"validation/profiles/G3.0.115.yaml").read_text().splitlines()
               if x.strip().startswith("- tests/")]
    assert len(paths) == 510 and len(targets) == len(set(targets)) == 145 and set(targets) < paths
    record_testsuite_property("p10_7_regression_reconciliation",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "controls":m["controls"], "residual_status":m["residual_status"], "authority":"HOLD",
        "qualification_status":m["qualification_status"], "prior_run":receipt["github_run_id"],
        "targeted_modules":len(targets),"deferred_modules":len(paths-set(targets)),
        "prior_regression":"timeout","closure":False},sort_keys=True))


def p10_7a_prior(path):
    raw = p10_7a1_prior(path)
    if path == c09_4_manifest()["fixture"]:
        raw = c09_4_restore(path,raw)
    if path not in P10_7A_ORIGINALS or not path.startswith("tests/structural_organization/test_"):
        return raw
    m = p10_7a_manifest()
    if path not in m["after"]:
        return raw
    assert blob_id(raw) == m["after"][path]
    old,new = (v.encode() for v in m["edits"][path])
    assert raw.count(new) == 1
    raw = raw.replace(new,old,1)
    assert blob_id(raw) == P10_7A_ORIGINALS[path]
    return raw


def test_p10_7a_differential_and_native_partition(record_testsuite_property):
    rows = tree_rows()
    m = p10_7a_manifest()
    prior = p10_7a_predecessor_rows(rows)
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_7a1_predecessor_rows(rows)) == m["expected"][2] == 3124
    assert m["originals"] == P10_7A_ORIGINALS and m["authority"] == "HOLD"
    current = {p:h for p,_,h in rows}
    for path in m["after"]:
        assert blob_id(p10_7a_prior(path)) == {p:h for p,_,h in prior}[path]
        with pytest.raises(AssertionError):
            p10_7a_predecessor_rows([[p,mode,"0"*40 if p == path else h] for p,mode,h in rows])
    for path in m["prefixes"]:
        p10_7a_parent_doc(path, rows)
    for path, digest in m["files"].items():
        if path == c09_1a_manifest()["native"]:
            assert blob_id(c09_1a_prior_native(rows)) == digest
        else:
            assert blob_id((ROOT/path).read_bytes()) == digest == current[path]
    plan = json.loads((ROOT/m["plan"]).read_bytes())
    assert plan["source_commit"] == m["accepted"]["source_commit_sha"] == "42031e98301772441ffce9d97b35847e4bc4bfc4"
    assert plan["source_tree"] == git_tree(prior)
    assert m["accepted"]["github_run_id"] == "52234004833"
    assert m["accepted"]["bundle_sha256"] == "38dd59c8fd30cb6f38f9d63df82ad7ca4ca5ede6010ef867e4a5f68126cbc119"
    nodes = []
    for group in plan["groups"].values():
        assert group["count"] == len(group["nodeids"])
        assert hashlib.sha256(("\n".join(sorted(group["nodeids"]))+"\n").encode()).hexdigest() == group["nodeids_sha256"]
        nodes.extend(group["nodeids"])
    assert len(nodes) == len(set(nodes)) == 84
    assert {n.split("::")[0] for n in nodes} == set(plan["source_pins"])
    assert all(current[p] == h for p,h in plan["source_pins"].items())
    old, new = (m["archives"][key] for key in ("49107492998", "52233969957"))
    assert len(old) == 14 and len(new) == 20 and set(old) < set(new)
    for k in old:
        assert old[k][3] + (41 if k == "structure-2" else 0) == new[k][3]
        counts = old[k][4].copy()
        if k == "structure-2":
            counts["skipped"] += 41
            counts["testcase_elements"] += 41
        assert counts == new[k][4]
        assert m["identity_comparison"][k]["shared"] == old[k][3]
        assert m["identity_comparison"][k]["changed"] == 0
    totals = {k:sum(v[4][k] for v in new.values()) for k in ("testcase_elements","failures","errors","skipped")}
    assert totals == dict(testcase_elements=9801, failures=1111, errors=27, skipped=187)
    assert m["prior"]["controls"]["C09"] == "BLOCKED" and not m["prior"]["closure"]
    record_testsuite_property("p10_7a_differential_and_native_partition", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "generic":totals, "shared":5934, "changed":0, "native_pending":84, "public_pending":41,
        "controls":m["prior"]["controls"], "authority":"HOLD","closure":False},sort_keys=True))


def p10_7a1_prior(path):
    raw = p10_7d_prior(path)
    if path != P10_7A1_SCOPE:
        return raw
    m = p10_7a1_manifest()
    assert blob_id(raw) == m["after"][path]
    old,new = (v.encode() for v in m["edit"])
    assert raw.count(new) == 1
    raw = raw.replace(new, old, 1)
    assert blob_id(raw) == P10_7A1_ORIGINALS[path]
    return raw


def p10_7a1_check_dedicated(tracked, paths, additions):
    """Bind the live file, then independently recover the initial fixture."""
    assert len(paths) == 1
    path, = paths
    assert path in additions
    reviewed = p10_2h1_manifest()["after"] | p10_2k_manifest()["after"] | p10_7a_manifest()["after"] | c09_4_manifest()["after"]
    assert tracked[path] == reviewed[path] == blob_id((ROOT/path).read_bytes()), path
    assert blob_id(p10_2h1_prior(path)) == additions[path], path


def test_p10_7a1_dedicated_fixture_lineage(record_testsuite_property):
    rows = tree_rows()
    m = p10_7a1_manifest()
    prior = p10_7a1_predecessor_rows(rows)
    current = {p:h for p,_,h in rows}
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_7b_predecessor_rows(rows)) == m["expected"][2] == 3126
    assert m["originals"] == P10_7A1_ORIGINALS
    assert m["failed"]["github_run_id"] == "52237583171"
    assert m["failed"]["source_commit_sha"] == "4393aaa25c52a8aa64d1d3b630aacd7e12affe83"
    assert git_tree(prior) == "19b0bbcfad4460301b69a7320f066631fb088832"
    assert blob_id(p10_7a1_prior(P10_7A1_SCOPE)) == P10_7A1_ORIGINALS[P10_7A1_SCOPE]
    assert blob_id((ROOT/P10_7A1_REPORT).read_bytes()) == current[P10_7A1_REPORT] == m["report"]
    for path in m["prefixes"]:
        p10_7a1_parent_doc(path,rows)
    for cohort in (P8_2B1_PYTHON_ADDITIONS, P8_2C_PYTHON_ADDITIONS):
        path, = [p for p in cohort if p.startswith("tests/")]
        p10_7a1_check_dedicated(current, {path}, cohort)
        for wrong in ("0"*40, cohort[path]):
            with pytest.raises(AssertionError):
                p10_7a1_check_dedicated({path:wrong}, {path}, cohort)
        with pytest.raises(AssertionError):
            p10_7a1_check_dedicated(current, {path}, {path:"0"*40})
    fixture = "tests/structural_organization/test_p8_2b_live_optional_public_service.py"
    with pytest.raises(AssertionError):
        p10_7a1_check_dedicated({fixture:p10_2k_manifest()["after"][fixture]}, {fixture}, P8_2B1_PYTHON_ADDITIONS)
    assert len(m["native"]) == 11 and sum(v["tests"] for v in m["native"].values()) == 145
    assert m["authority"] == "HOLD"
    record_testsuite_property("p10_7a1_dedicated_fixture_lineage",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "native_run":52237514531,"executions":145,"distinct":125,"negative_controls":7,
        "authority":"HOLD","closure":False},sort_keys=True))


def test_p10_7b_paired_repair_contract(record_testsuite_property):
    rows = tree_rows()
    m = p10_7b_manifest()
    prior = p10_7b_predecessor_rows(rows)
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_7c_predecessor_rows(rows)) == m["expected"][2] == 3130
    assert git_tree(prior) == m["base_tree"] == "48c50202e369aed4b950c1972d4670f3823346d4"
    assert m["originals"] == P10_7B_ORIGINALS and m["authority"] == "HOLD"
    current = {p:h for p,_,h in rows}
    for path in m["prefixes"]:
        p10_7b_parent_doc(path,rows)
    for path, digest in m["files"].items():
        raw = p10_7e_prior_workflow() if path == P10_7E_WORKFLOW else (ROOT/path).read_bytes()
        assert blob_id(raw) == {p:h for p,_,h in p10_7e_predecessor_rows(rows)}[path] == digest
    assert set(m["files"]) == P10_7B_ADDITIONS - {P10_7B_MANIFEST}
    assert len(m["pins"]) == 6 and len(m["modules"]) == 8
    for p,(before,after) in m["pins"].items():
        assert before != after and hashlib.sha256(p10_7d_prior(p)).hexdigest() == before
    assert len(m["failures"]) == len(set(m["failures"])) == 7
    assert len(m["identities"]) == len(set(m["identities"])) == 152
    assert set(m["failures"]) < set(m["identities"]) and m["guard"] not in m["identities"]
    assert {k.split("::")[0] for k in m["identities"]} == set(m["modules"])
    record_testsuite_property("p10_7b_paired_repair_contract",json.dumps({
        "source":p10_7d_manifest()["campaign"],"current_tree":git_tree(p10_7d_predecessor_rows(rows)),
        "baseline":m["base_commit"],"candidate_test_count":153,"prior_failures":7,
        "applied_to_production":False,"authority":"HOLD","closure":False},sort_keys=True))


def p10_7c_signature(tag, message, trace):
    if tag in ("pass", "skipped"):
        return tag
    first = message.splitlines()[0]
    if first.endswith("AssertionError:         return candidates"):
        return "candidate-anchor"
    if first == "AssertionError:         for edge in self.graph.edges:":
        return "edge-anchor"
    if first.startswith("AssertionError: audit_engine/") or first.startswith("AssertionError: assert '"):
        for actual, expected in (("3f11771d","338045c1"), ("7a78668b","76b32561"), ("8c20fdca","0590dd76")):
            if actual in trace and expected in trace:
                return "pin-" + expected
    if "== 2567" in first:
        return "entry-count"
    for prefix, label in (
        ("AssertionError: reconcile workflow census", "workflow-count"),
        ("AttributeError: module 'graph_engine.algorithms.bounded_traversal' has no attribute 'IndexedRows'", "IndexedRows"),
        ("AssertionError: assert (TraversalResult(", "result"),
        ("TypeError: list indices", "index-type"),
        ("AssertionError: actual computational frame", "frame"),
        ("AssertionError: assert [(None,", "occurrence"),
        ("subprocess.CalledProcessError", "subprocess"),
        ("AssertionError: assert (None == 'IndexError')", "index-refusal"),
        ("AttributeError: 'list' object has no attribute 'tokens'", "tokens"),
        ("Failed: DID NOT RAISE TypeError", "type-refusal"),
    ):
        if first.startswith(prefix):
            return label
    raise AssertionError(first)


def p10_7c_read_archive(raw, run, batch):
    import io, zipfile, xml.etree.ElementTree as ET
    evidence = p10_7a_manifest()["archives"][run][batch]
    assert hashlib.sha256(raw).hexdigest() == evidence[1]
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        report = archive.read("batch_report.json")
        assert hashlib.sha256(report).hexdigest() == evidence[2]
        info = json.loads(report)
        assert info["github_run_id"] == run and info["batch"] == batch
        cases = ET.fromstring(archive.read("results.xml"))
    modules = {}
    seen = set()
    for case in cases.iter("testcase"):
        path, name = case.attrib["file"], case.attrib["name"]
        assert case.attrib["classname"] == path[:-3].replace("/", ".")
        assert (path, name) not in seen
        seen.add((path, name))
        events = [e for e in case if e.tag in ("error","failure","skipped")]
        assert len(events) <= 1
        tag, label = "pass", "pass"
        if events:
            event, = events
            tag = event.tag
            label = p10_7c_signature(tag, event.get("message",""), event.text or "")
        modules.setdefault(path, []).append([name, tag, label])
    assert len(seen) == evidence[3] and set(modules) == set(info["selected_blob_sha1"])
    return {p:[info["selected_blob_sha1"][p], sorted(cases)] for p,cases in modules.items()}


def p10_7c_check(batches, source):
    from collections import Counter
    expected = p10_7a_manifest()["identity_comparison"]
    assert set(batches) == {"structure-1", "structure-2"}
    extra = {"test_p8_2b_live_optional_public_service.py":20, "test_p8_2c_live_snap_public_service.py":21}
    seen, counts, labels, adverse = set(), Counter(), Counter(), set()
    for group, modules in batches.items():
        shared = {}
        for path, (digest, cases) in modules.items():
            assert path not in seen and source[path] == digest and cases
            seen.add(path)
            names = set()
            dedicated = extra.get(Path(path).name)
            if dedicated:
                assert group == "structure-2" and len(cases) == dedicated
            for name, tag, label in cases:
                assert name not in names and name
                names.add(name)
                counts[tag] += 1
                labels[label] += 1
                if tag in ("pass","skipped"):
                    assert tag == label
                else:
                    adverse.add(path)
                    assert tag in ("failure","error") and label not in ("pass","skipped")
                if dedicated:
                    assert tag == "skipped"
                else:
                    shared[path,path[:-3].replace("/", "."),name] = tag
        assert len(shared) == expected[group]["shared"]
        assert hashlib.sha256(json.dumps(sorted(shared.items())).encode()).hexdigest() == expected[group]["outcomes"]
    assert len(seen) == 31 and len(adverse) == 23
    assert counts == {"failure":1098,"error":27,"pass":256,"skipped":93}
    assert labels == {"candidate-anchor":446,"edge-anchor":332,"pin-338045c1":167,
        "pin-76b32561":43,"pin-0590dd76":3,"IndexedRows":95,"occurrence":9,"entry-count":8,
        "result":7,"index-type":6,"frame":4,"workflow-count":1,"subprocess":1,"tokens":1,
        "type-refusal":1,"index-refusal":1,"pass":256,"skipped":93}
    return counts


def test_p10_7c_structural_reconciliation(record_testsuite_property):
    import copy
    rows = tree_rows()
    m = p10_7c_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_7d_predecessor_rows(rows)) == m["expected"][2] == 3132
    assert m["originals"] == P10_7C_ORIGINALS and m["authority"] == "HOLD"
    assert m["accepted"]["source_commit_sha"] == "d2aed99a42d93a1f4d6e5ee49f370489e1e6e658"
    assert blob_id((ROOT/P10_7C_REPORT).read_bytes()) == {p:h for p,_,h in rows}[P10_7C_REPORT] == m["report"]
    for path in m["prefixes"]:
        p10_7c_parent_doc(path,rows)
    source = {p:h for p,_,h in p10_7a_predecessor_rows(rows)}
    counts = p10_7c_check(m["batches"], source)
    for change in ("drop","duplicate","rename","outcome","signature","source"):
        bad = copy.deepcopy(m["batches"])
        module = next(iter(bad["structure-1"].values()))
        cases = module[1]
        if change == "drop":
            cases.pop()
        elif change == "duplicate":
            cases.append(cases[0])
        elif change == "rename":
            cases[0][0] += "_changed"
        elif change == "outcome":
            cases[0][1:] = ["error" if cases[0][1] == "failure" else "failure","entry-count"]
        elif change == "signature":
            cases[0][2] = "unknown"
        else:
            module[0] = "0"*40
        with pytest.raises(AssertionError):
            p10_7c_check(bad, source)
    record_testsuite_property("p10_7c_structural_reconciliation", json.dumps({
        "historical_run":52233969957, "counts":counts, "shared":1433, "new_skips":41,
        "rejection_controls":6, "authority":"HOLD", "closure":False}, sort_keys=True))


def p10_7d_prior(path):
    import base64, zlib
    raw = p10_7d1_prior(path)
    if path not in P10_7D_SOURCES:
        return raw
    m = p10_7d_manifest()
    assert blob_id(raw) == m["after"][path]
    original = zlib.decompress(base64.b64decode(m["before"][path], validate=True))
    assert blob_id(original) == P10_7D_ORIGINALS[path]
    return original


def p10_7d_sources():
    return {path:p10_7d_prior(path) for path in P10_7D_SOURCES}


def test_p10_7d_paired_adoption(record_testsuite_property):
    rows = tree_rows()
    m = p10_7d_manifest()
    previous = p10_7d_predecessor_rows(rows)
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_7d1_predecessor_rows(rows)) == m["expected"][2] == 3134
    assert git_tree(previous) == "b8fd37e6769324459ee109c8fe6fa830bf8e384d"
    assert m["originals"] == P10_7D_ORIGINALS and m["authority"] == "HOLD"
    current = {p:h for p,_,h in rows}
    assert blob_id((ROOT/P10_7D_REPORT).read_bytes()) == current[P10_7D_REPORT] == m["report"]
    for path in m["prefixes"]:
        p10_7d_parent_doc(path,rows)
    plan = p10_7b_manifest()
    assert m["accepted"]["source_commit_sha"] == m["campaign"] == "14cff68b83eff4eed432ccaa483bdb4b37869c8a"
    assert m["accepted"]["github_run_id"] == "52268516960" and m["paired_run"] == 52267052212
    before, after = m["baseline"], m["candidate"]
    assert sorted(before) == plan["identities"] and len(before) == 152
    assert {k for k,v in before.items() if v == "failure"} == set(plan["failures"])
    assert set(before.values()) == {"pass","failure"}
    assert set(after) == set(before) | {plan["guard"]} and set(after.values()) == {"pass"}
    assert set(m["before"]) == set(m["after"]) == set(P10_7D_SOURCES)
    for path, old in p10_7d_sources().items():
        raw = p10_7d1_prior(path)
        assert blob_id(raw) == {p:h for p,_,h in p10_7d1_predecessor_rows(rows)}[path] == m["after"][path]
        if path in plan["pins"]:
            assert [hashlib.sha256(b).hexdigest() for b in (old,raw)] == plan["pins"][path]
        else:
            assert path.endswith("/test_oi10_p7_1a_constructor_census.py")
            old = old.replace(b'    sources = {path:(gate.P9_2A_ORIGINALS[path],raw)}', b'    sources = {path:(gate.P9_2A_ORIGINALS[path],raw)}\n    # Restore the five paired Python sources only for the historical population.\n    for name in gate.p10_7b_manifest()["pins"]:\n        if name.endswith(".py"):\n            prior = gate.p10_7d_prior(name)\n            sources[name] = (gate.blob_id(prior), prior)')
            assert old.replace(b"gate.P10_4A_ORIGINALS)):", b"gate.P10_4A_ORIGINALS, gate.P10_7D_ORIGINALS)):") == raw
    assert set(plan["pins"]) < set(P10_7D_SOURCES)
    record_testsuite_property("p10_7d_paired_adoption",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "applied_to_production":True,"recovered":7,"candidate_passes":153,"paired_run":m["paired_run"],
        "authority":"HOLD","closure":False},sort_keys=True))


def test_p10_7d_historical_sources(record_testsuite_property):
    import ast, base64, zlib
    recovered = {}
    for oid, data in p10_7d_manifest()["historical"].items():
        raw = zlib.decompress(base64.b64decode(data, validate=True))
        assert blob_id(raw) == oid
        compile(raw, oid, "exec")
        recovered[oid] = raw.decode()
    reference = recovered["76b32561681fbc2d65ede06e3d9a3fab984bda7c"]
    indexed = recovered["338045c173af1ec9cf50734ba344e3fbe4d4ca4a"]
    kernel = recovered["0590dd76d33970d8e2e9618ee6a4073265c830a8"]
    assert len(recovered) == 3
    edge = ("        for edge in self.graph.edges:\n"
            "            outgoing.setdefault(edge.source_id, []).append(edge)\n"
            "            incoming.setdefault(edge.target_id, []).append(edge)")
    ret = "        return candidates\n"
    assert reference.count(edge) == indexed.count(ret) == 1
    assert indexed.count(edge) == 0
    assert any(isinstance(n,ast.ClassDef) and n.name == "IndexedRows" for n in ast.parse(kernel).body)
    compile(indexed.replace(ret,"        return _f2k6b_finish(candidates)\n"),"historical-P","exec")
    edited = reference.replace(edge, "        for occurrence, edge in enumerate(self.graph.edges):\n"
        "            outgoing.setdefault(edge.source_id, _f2k5d_neutral.IndexedRows()).append_indexed(edge, occurrence)\n"
        "            incoming.setdefault(edge.target_id, _f2k5d_neutral.IndexedRows()).append_indexed(edge, occurrence)")
    compile(edited,"historical-edge","exec")
    record_testsuite_property("p10_7d_historical_sources",json.dumps({
        "verified_blobs":3,"compiled_edits":2,"historical_cases_reclassified":0,"closure":False},sort_keys=True))


def p10_7d1_prior(path):
    raw = (ROOT/path).read_bytes()
    if path == P9_2A_OI10:
        raw = c09_4_restore(path,raw)
    if path not in (P10_7A1_SCOPE, P9_2A_OI10):
        return raw
    m = p10_7d1_manifest()
    assert blob_id(raw) == m["after"][path]
    for old, new in reversed(m["edits"][path]):
        assert raw.count(new.encode()) == 1
        raw = raw.replace(new.encode(), old.encode(), 1)
    assert blob_id(raw) == P10_7D1_ORIGINALS[path]
    return raw


def test_p10_7d1_historical_repair(record_testsuite_property):
    import test_oi09_r4_3b_regression_scope as scope
    import test_oi10_p7_1a_constructor_census as census
    from unittest.mock import patch
    import sys
    gate = sys.modules[__name__]
    rows = tree_rows()
    m = p10_7d1_manifest()
    prior = p10_7d1_predecessor_rows(rows)
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_7e_predecessor_rows(rows)) == m["expected"][2] == 3136
    assert m["originals"] == P10_7D1_ORIGINALS and m["authority"] == "HOLD"
    assert m["failed"]["github_run_id"] == "52275584449"
    assert m["failed"]["source_commit_sha"] == "c4fac8a68df088625110bf5409e8a05fe0aa4f3b"
    tracked = {p:h for p,_,h in rows}
    assert blob_id((ROOT/P10_7D1_REPORT).read_bytes()) == tracked[P10_7D1_REPORT] == m["report"]
    for path in m["prefixes"]:
        p10_7d1_parent_doc(path,rows)
    assert set(m["after"]) == set(m["edits"]) == {P10_7A1_SCOPE,P9_2A_OI10}
    for path in m["after"]:
        assert blob_id(p10_7d1_prior(path)) == {p:h for p,_,h in prior}[path]
    raw = (ROOT/"docs/audit-engine/regression-campaign/p6-paired-plan.json").read_bytes()
    assert blob_id(raw) == "efa9b429f2791da4e2f7bd99ef8142cfb794db07"
    plan = json.loads(raw)
    paths = [p for batch in plan["deferred_batches"].values() for p in batch]
    assert len(paths) == len(set(paths)) == 363
    scope.verify_p6_retention_sources(plan, paths, tracked, gate)
    original = plan["sources"]["candidate"]["modules"]
    changed = {p for p in paths if tracked[p] != original[p]}
    assert len(changed) == 6
    for path in changed:
        for bad in (original[path], "0"*40):
            with pytest.raises(AssertionError):
                scope.verify_p6_retention_sources(plan, paths, {**tracked,path:bad}, gate)
    other = next(p for p in paths if p not in changed)
    with pytest.raises(AssertionError):
        scope.verify_p6_retention_sources(plan, paths, {**tracked,other:"0"*40}, gate)
    incident, old = census.P7_1C_5_SCOPE[11][:2]
    def shallow(root, cmd, ref):
        assert root == ROOT and cmd == "rev-parse" and ref == "HEAD:" + incident
        return tracked[incident].encode()
    with patch.object(census, "git", shallow):
        assert blob_id(census.p10_7d_incident_source(incident, old)) == old
        with pytest.raises(AssertionError):
            census.p10_7d_incident_source(incident, tracked[incident])
    with patch.object(census, "git", return_value=old.encode()), pytest.raises(AssertionError):
        census.p10_7d_incident_source(incident, old)
    record_testsuite_property("p10_7d1_historical_repair", json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "failed_run":52275584449,"modules":363,"successors":6,"rejections":15,
        "shallow_replay":True,"authority":"HOLD","closure":False},sort_keys=True))


def p10_7e_prior_workflow():
    m = p10_7e_manifest()
    raw = p10_7f_prior_workflow()
    assert blob_id(raw) == m["workflow"]
    prior = raw[:m["prefix_bytes"]]
    assert blob_id(prior) == P10_7E_ORIGINALS[P10_7E_WORKFLOW]
    return prior


def test_p10_7e_traversal_replay_plan(record_testsuite_property):
    from collections import Counter
    rows = tree_rows()
    m = p10_7e_manifest()
    previous = p10_7e_predecessor_rows(rows)
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_7f_predecessor_rows(rows)) == m["expected"][2] == 3138
    assert git_tree(previous) == "77171510942195c5bd8f497b45f68aa3a1151442"
    assert m["originals"] == P10_7E_ORIGINALS and m["authority"] == "HOLD"
    assert m["accepted"]["github_run_id"] == "52278702049"
    assert m["accepted"]["source_commit_sha"] == "38220ea3b474fe2ad0b976839152e636d89ad049"
    tracked = {p:h for p,_,h in rows}
    assert blob_id((ROOT/P10_7E_REPORT).read_bytes()) == tracked[P10_7E_REPORT] == m["report"]
    for path in m["prefixes"]:
        p10_7e_parent_doc(path,rows)
    p10_7e_prior_workflow()
    assert hashlib.sha256((ROOT/P10_7C_MANIFEST).read_bytes()).hexdigest() == m["ledger_sha256"]
    data = {p:v for batch in p10_7c_manifest()["batches"].values() for p,v in batch.items()}
    path = "tests/structural_organization/test_f2k6c4_historical_disposition.py"
    tree = ast.parse((ROOT/path).read_bytes())
    node, = [n for n in tree.body if isinstance(n,ast.Assign) and
             any(isinstance(t,ast.Name) and t.id == "DISPOSITIONS" for t in n.targets)]
    inventory = ast.literal_eval(node.value)
    assert len(inventory) == len({row[0] for row in inventory}) == 14
    counts, symptoms = Counter(), Counter()
    jobs = yaml.safe_load(p10_7f_prior_workflow())["jobs"]
    matrix = jobs["historical"]["strategy"]["matrix"]["include"]
    assert len(matrix) == 2 and {r["profile"]:r["revision"] for r in matrix} == {
        p:a["commit"] for p,a in m["arms"].items()}
    assert set(m["arms"]) == {"G3.0.46","G3.0.54"}
    for profile, expected, oid in (("G3.0.46",510,F2K5E_TESTED_TREE),("G3.0.54",753,F2K6B2D2D_TESTED_TREE)):
        arm = m["arms"][profile]
        assert arm["modules"] == {p:h for p,h,c,t,_ in inventory if t == profile}
        assert arm["tree"] == oid and arm["count"] == expected
        ids = []
        for p,h,c,t,_ in inventory:
            if t != profile:
                continue
            assert tracked[p] == data[p][0] == h and len(data[p][1]) == c
            for name, result, label in data[p][1]:
                ids.append((p[:-3].replace("/","."),name))
                counts[result] += 1
                symptoms[label] += 1
        assert len(ids) == len(set(ids)) == expected
        assert hashlib.sha256(json.dumps(sorted(ids)).encode()).hexdigest() == arm["identities"]
    assert counts == {"failure":1090,"error":25,"pass":148}
    assert (symptoms["edge-anchor"],symptoms["candidate-anchor"],symptoms["IndexedRows"]) == (332,446,95)
    record_testsuite_property("p10_7e_traversal_replay_plan",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "original_cases":1263,"later_outcomes":counts,"uncovered_adverse":10,
        "replay_credit":0,"closure":False},sort_keys=True))


def test_p10_7e_occurrence_correspondence(record_testsuite_property):
    import base64, itertools, zlib
    from graph_engine.algorithms import bounded_traversal as kernel
    oid = "0590dd76d33970d8e2e9618ee6a4073265c830a8"
    source = zlib.decompress(base64.b64decode(p10_7d_manifest()["historical"][oid],validate=True))
    assert blob_id(source) == oid
    # Load only the two measured row definitions into an isolated namespace.
    nodes = [n for n in ast.parse(source).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))
             and n.name in ("IndexedRows","token_at")]
    assert [n.name for n in nodes] == ["IndexedRows","token_at"]
    old = {}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),oid,"exec"),old)
    population = 0
    values = (object(),object(),object())
    for size in range(5):
        for sequence in itertools.product(range(3), repeat=size):
            for reverse in (False,True):
                before, builder = old["IndexedRows"](), kernel.PairBuilder()
                key = lambda value: int(value is values[1])
                for i, index in enumerate(sequence):
                    before.append_indexed(values[index],i)
                    builder.append_indexed(values[index],i)
                before.sort(key=key,reverse=reverse)
                builder.sort(key=key,reverse=reverse)
                after = builder.finish()
                builder.append_indexed(object(),size)
                expected = sorted(range(size),key=lambda i:key(values[sequence[i]]),reverse=reverse)
                assert len(after) == len(before) == size
                for j,i in enumerate(expected):
                    assert after[j] is before[j] is values[sequence[i]]
                    assert old["token_at"](before,j) == kernel.token_at(after,j) == i
                    assert kernel.token_at(after[:],j) is None
                with pytest.raises(IndexError):
                    kernel.token_at(after,size)
                with pytest.raises(IndexError):
                    old["token_at"](before,size)
                population += 1
    assert population == 242
    record_testsuite_property("p10_7e_occurrence_correspondence",json.dumps({
        "ordered_sequences":population,"max_length":4,"snapshot_isolation":True,
        "whole_engine_equivalence":False},sort_keys=True))


def p10_7f_prior_workflow():
    m = p10_7f_manifest()
    raw = p10_7g_prior_workflow()
    assert blob_id(raw) == m["workflow"]
    previous = raw[:m["prefix_bytes"]]
    assert blob_id(previous) == P10_7F_ORIGINALS[P10_7F_WORKFLOW]
    return previous


def test_p10_7f_structural_evidence(record_testsuite_property):
    from collections import Counter
    rows = tree_rows()
    m = p10_7f_manifest()
    prior = p10_7f_predecessor_rows(rows)
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_7g_predecessor_rows(rows)) == m["expected"][2] == 3140
    assert git_tree(prior) == "2d4beffe980811236a55b453546dd1e78dac76cd"
    assert m["originals"] == P10_7F_ORIGINALS and m["authority"] == "HOLD"
    assert m["accepted"]["github_run_id"] == "52283037012"
    assert m["accepted"]["source_commit_sha"] == "b4da96cd8d98df5daa90ef26fc337e1923af66e7"
    assert blob_id((ROOT/P10_7F_REPORT).read_bytes()) == {p:h for p,_,h in rows}[P10_7F_REPORT] == m["report"]
    for path in m["prefixes"]:
        p10_7f_parent_doc(path,rows)
    p10_7f_prior_workflow()
    plan = p10_7e_manifest()
    assert plan["ledger_sha256"] == m["ledger_sha256"]
    data = {p:v for batch in p10_7c_manifest()["batches"].values() for p,v in batch.items()}
    seen = set()
    for profile, arm in plan["arms"].items():
        receipt = m["evidence"][profile[-2:]]["receipt"]
        assert receipt["run"] == "52282900816" and receipt["profile"] == profile
        assert receipt["campaign"] == m["accepted"]["source_commit_sha"]
        assert all(receipt[k] == arm[k] for k in ("commit","tree","identities"))
        assert receipt["passed"] == arm["count"] and receipt["original_run"] == arm["run"]
        assert receipt["current_equivalence"] is False and receipt["closure"] is False
        assert seen.isdisjoint(arm["modules"])
        seen.update(arm["modules"])
    adverse = {p for p,(_,cases) in data.items() if any(t in ("failure","error") for _,t,_ in cases)}
    assert len(seen) == 14 and seen < adverse
    pending = adverse - seen
    assert len(pending) == 9
    jobs = yaml.safe_load(p10_7g_prior_workflow())["jobs"]
    matrix = jobs["residual"]["strategy"]["matrix"]["include"]
    assert len(matrix) == 2 and {r["profile"]:r["revision"] for r in matrix} == {
        p:a["commit"] for p,a in m["arms"].items()}
    assert set(m["arms"]) == {"G3.0.5","G3.0.46"}
    migrated = set()
    for profile, arm in m["arms"].items():
        ids = []
        for path, digest in arm["modules"].items():
            assert path in pending and path not in seen
            seen.add(path)
            if data[path][0] != digest:
                assert digest == P10_2H1_ORIGINALS[path] == blob_id(p10_2h1_prior(path))
                assert data[path][0] == p10_2h1_manifest()["after"][path]
                migrated.add(path)
            ids.extend((path[:-3].replace("/","."),name) for name,_,_ in data[path][1])
        assert len(set(ids)) == len(ids) == arm["count"] == (3 if profile == "G3.0.5" else 100)
        assert hashlib.sha256(json.dumps(sorted(ids)).encode()).hexdigest() == arm["identities"]
    assert m["later_modules"] == {p:data[p][0] for p in pending}
    assert len(migrated) == 2 and seen == adverse
    counts = Counter(label for path in pending for _,tag,label in data[path][1] if tag in ("failure","error"))
    assert counts == {"entry-count":8,"workflow-count":1,"pin-76b32561":1}
    record_testsuite_property("p10_7f_structural_evidence",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "historical_passes":1263,"adverse_replayed":1115,"pending":counts,"pending_cases":103,
        "current_equivalence":False,"closure":False},sort_keys=True))


def test_p10_7f_shared_history(record_testsuite_property):
    cache = p10_2m_cached
    cache.cache_clear()
    rows = tree_rows()
    try:
        baseline = p10_0_predecessor_rows(rows)
        state = cache.cache_info()
        retained, logical = cache.usage()
        assert 0 < retained < logical and retained <= P10_7F_ROW_BUDGET == 131072
        assert p10_0_predecessor_rows(rows) == baseline
        assert cache.cache_info().misses == state.misses and cache.cache_info().hits == state.misses
        # Exercise additional near-identical trees beyond the unshared row limit.
        for i in range(8):
            sample = [list(row) for row in rows]
            sample[i][2] = f"{i:040x}"
            assert git_tree(sample) == p10_2m_uncached(sample)
        stress, total = cache.usage()
        assert stress <= P10_7F_ROW_BUDGET < total
        assert cache.cache_info().currsize == state.currsize + 8
        # Force row-budget eviction independently of the snapshot count.
        small = p10_7f_tree_cache(8, 3)
        a,b,c,d = [(name,"100644","0"*40) for name in "abcd"]
        for key in ((a,b),(b,c),(a,b),(c,d)):
            assert small(key) == p10_2m_uncached(key)
        assert small.usage() == (2,2) and small.cache_info().currsize == 1
        assert small.cache_info().hits == 1
        with pytest.raises(AssertionError):
            small((a,a))
        assert small.usage() == (2,2)
        assert small((a,b,c,d)) == p10_2m_uncached((a,b,c,d))
        assert small.usage() == (2,2)
        small.cache_clear()
        assert small.usage() == (0,0)
        record_testsuite_property("p10_7f_shared_history",json.dumps({
            "retained_rows":retained,"logical_rows":logical,"cold_misses":state.misses,
            "repeat_hits":cache.cache_info().hits,"row_budget":P10_7F_ROW_BUDGET},sort_keys=True))
    finally:
        cache.cache_clear()


def p10_7g_prior_workflow():
    m = p10_7g_manifest()
    raw = p10_7h_prior_workflow()
    assert blob_id(raw) == m["workflow"]
    previous = raw[:m["prefix_bytes"]]
    assert blob_id(previous) == P10_7G_ORIGINALS[P10_7G_WORKFLOW]
    return previous


def p10_7g_account(m):
    from collections import Counter
    ledger = {p:v for batch in p10_7c_manifest()["batches"].values() for p,v in batch.items()}
    seen = set()
    outcomes = Counter()
    artifacts = m["evidence"]
    assert len(artifacts) == len({v["artifact"] for v in artifacts.values()}) == 8
    for stage, plan in (("e",p10_7e_manifest()),("f",p10_7f_manifest())):
        for profile, arm in plan["arms"].items():
            rec = artifacts[stage+profile.split(".")[-1]]["receipt"]
            assert rec["campaign"] == m["accepted"]["source_commit_sha"]
            assert rec["profile"] == profile and rec["run"] == "52301360268"
            assert rec["original_run"] == arm["run"] and rec["attempt"] == "1"
            assert all(rec[k] == arm[k] for k in ("commit","tree","identities"))
            assert rec["current_equivalence"] is False and rec["closure"] is False
            assert type(rec["passed"]) is int and rec["passed"] == arm["count"]
            identifiers = []
            for p in arm["modules"]:
                assert p not in seen
                seen.add(p)
                for name,tag,_ in ledger[p][1]:
                    identifiers.append((p[:-3].replace("/","."),name))
                    outcomes[tag] += 1
            assert len(identifiers) == len(set(identifiers)) == rec["passed"]
            assert hashlib.sha256(json.dumps(sorted(identifiers)).encode()).hexdigest() == rec["identities"]
    assert seen == {p for p,(_,cases) in ledger.items() if any(t in ("failure","error") for _,t,_ in cases)}
    assert len(seen) == 23 and outcomes == {"pass":241,"failure":1098,"error":27}
    # Preserve the wide results. Match identities independently of the replay status.
    failures = {(p[:-3].replace("/","."),n) for p in seen for n,t,_ in ledger[p][1] if t=="failure"}
    errors = {(p[:-3].replace("/","."),n) for p in seen for n,t,_ in ledger[p][1] if t=="error"}
    audit = {tuple(k.split("::",2)[1:]) for k,t in p10_7d_manifest()["baseline"].items() if t=="failure"}
    assert len(audit) == 7
    failures.update(audit)
    skips = set()
    assert len(m["supplement"]) == 125 and sum(v for _,_,_,v in m["supplement"]) == 145
    for cls,name,status,executions in m["supplement"]:
        assert status in ("failure","skipped") and type(executions) is int and executions in (1,2)
        (failures if status=="failure" else skips).add((cls,name))
    assert len(skips) == 119
    assert {k:len(v) for k,v in m["groups"].items()} == {
        "native_history":52,"inapplicable":6,"snap_review":3,"windows":2,"publication":5}
    for group in m["groups"].values():
        skips.update((c,n) for c,n,_ in group)
    assert not (skips & failures or errors & failures or errors & skips)
    for tag,ids,count in (("skipped",skips,187),("failure",failures,1111),("error",errors,27)):
        assert len(ids) == m["wide"][tag]["count"] == count
        assert hashlib.sha256(json.dumps(sorted(ids)).encode()).hexdigest() == m["wide"][tag]["digest"]
    assert m["wide"]["pass"]["count"] == 8476
    return outcomes


def test_p10_7g_structural_closure(record_testsuite_property):
    from copy import deepcopy
    rows = tree_rows()
    m = p10_7g_manifest()
    prior = p10_7g_predecessor_rows(rows)
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_7h_predecessor_rows(rows)) == m["expected"][2] == 3142
    assert git_tree(prior) == "4bb5c07b5628f0241a7d286da5404e2309c0d6dc"
    assert m["originals"] == P10_7G_ORIGINALS and m["authority"] == "HOLD"
    assert m["accepted"]["github_run_id"] == "52301464661"
    assert m["accepted"]["source_commit_sha"] == "8ab654c86a011a310bc8f41aeeb60ee301a41119"
    tracked = {p:h for p,_,h in rows}
    assert blob_id((ROOT/P10_7G_REPORT).read_bytes()) == tracked[P10_7G_REPORT] == m["report"]
    for path in m["prefixes"]:
        p10_7g_parent_doc(path,rows)
    p10_7g_prior_workflow()
    paths = {c.replace(".","/")+".py" for group in ("windows","publication") for c,_,_ in m["groups"][group]}
    assert m["environment_modules"] == {p:tracked[p] for p in paths}
    outcomes = p10_7g_account(m)
    for field, value in (("campaign",""),("identities",""),("passed",True),
                         ("current_equivalence",True),("closure",True),("tree","")):
        bad = deepcopy(m)
        bad["evidence"]["f46"]["receipt"][field] = value
        with pytest.raises(AssertionError):
            p10_7g_account(bad)
    bad = deepcopy(m)
    bad["groups"]["windows"][0] = bad["groups"]["windows"][1]
    with pytest.raises(AssertionError):
        p10_7g_account(bad)
    record_testsuite_property("p10_7g_structural_closure",json.dumps({
        "source":git(ROOT,"rev-parse","HEAD").decode().strip(),"current_tree":git_tree(rows),
        "historical_reproducibility":True,"wide_structural_outcomes":outcomes,"replays":1366,
        "negative_controls":7,"current_equivalence":False,"C09":"BLOCKED","closure":False},sort_keys=True))


def test_p10_7g_page_equivalence(record_testsuite_property):
    import random
    rng = random.Random(652)
    count = 0
    for budget in (1,9,65,191,512):
        cache = p10_7f_tree_cache(13,budget)
        for _ in range(120):
            key = tuple((f"p/{k}","100644",f"{k%4:040x}") for k in range(rng.randint(0,20),rng.randint(21,144)))
            assert cache(key) == p10_2m_uncached(key) == cache(key)
            assert cache.usage()[0] <= budget and cache.cache_info().currsize <= 13
            count += 1
        cache.cache_clear()
        assert cache.usage() == (0,0)
    # Changing row order must change the cache key even for equal Git trees.
    original = [(str(i),"100644","a"*40) for i in range(129)]
    pages = p10_7f_pages(original)
    assert list(map(len,pages)) == [64,64,1]
    assert p10_7f_pages(original[::-1]) != pages
    assert git_tree(original) == git_tree(original[::-1]) == p10_2m_uncached(original)
    record_testsuite_property("p10_7g_page_equivalence",json.dumps({
        "comparisons":count,"budgets":5,"row_limit":P10_7F_ROW_BUDGET,"timing_gate":False},sort_keys=True))


def p10_7h_prior_workflow():
    m = p10_7h_manifest()
    raw = (ROOT/P10_7H_WORKFLOW).read_bytes()
    assert blob_id(raw) == m["workflow"]
    previous = raw[:m["prefix_bytes"]]
    assert blob_id(previous) == P10_7H_ORIGINALS[P10_7H_WORKFLOW]
    return previous


def p10_7h_environment(m):
    groups = p10_7g_manifest()["groups"]
    artifacts = m["evidence"]
    assert len(artifacts) == len({v["artifact"] for v in artifacts.values()}) == 8
    for group, count in (("windows",2),("publication",5)):
        rec = artifacts[group]["receipt"]
        names = sorted((c,n) for c,n,_ in groups[group])
        assert len(names) == len(set(names)) == count
        assert rec["group"] == group and rec["closure"] is False
        assert rec["run"] == "52306031384" and rec["attempt"] == "1"
        assert rec["source"] == m["accepted"]["source_commit_sha"]
        assert rec["tree"] == "5b93436d4194210057b4cc86d65b653b67959a89"
        assert type(rec["passed"]) is int and rec["passed"] == count
        assert rec["identities"] == hashlib.sha256(json.dumps(names).encode()).hexdigest()
    for key in ("e46","e54","f46","f5"):
        rec = artifacts[key]["receipt"]
        old = p10_7g_manifest()["evidence"][key]["receipt"]
        assert rec["campaign"] == m["accepted"]["source_commit_sha"]
        assert rec["run"] == "52306031384" and rec["attempt"] == "1"
        assert rec["current_equivalence"] is False and rec["closure"] is False
        assert all(rec[k] == old[k] for k in ("commit","tree","profile","identities","passed","original_run"))
    assert len(set((c,n) for c,n,_ in groups["snap_review"])) == 3


def test_p10_7h_qualification(record_testsuite_property):
    from copy import deepcopy
    import yaml
    rows = tree_rows()
    m = p10_7h_manifest()
    prior = p10_7h_predecessor_rows(rows)
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_8_predecessor_rows(rows)) == m["expected"][2] == 3144
    assert git_tree(prior) == "5b93436d4194210057b4cc86d65b653b67959a89"
    assert m["originals"] == P10_7H_ORIGINALS and m["authority"] == "HOLD"
    assert m["accepted"]["github_run_id"] == "52305978310"
    assert m["accepted"]["source_commit_sha"] == "df202900bfa4e76e1a6055f6d8c1587d35b1519d"
    tracked = {p:h for p,_,h in rows}
    assert blob_id((ROOT/P10_7H_REPORT).read_bytes()) == tracked[P10_7H_REPORT] == m["report"]
    for path in m["prefixes"]:
        p10_7h_parent_doc(path,rows)
    old = yaml.safe_load(p10_7h_prior_workflow())["jobs"]
    jobs = yaml.safe_load((ROOT/P10_7H_WORKFLOW).read_text())["jobs"]
    worker = jobs.pop("snap")
    assert jobs == old and worker["runs-on"] == "ubuntu-24.04"
    command = next(step["run"] for step in worker["steps"] if step.get("name") == "Check three worker behaviors")
    compile(command.split("<<'PY'\n",1)[1].split("\nPY\n",1)[0],"snap","exec")
    p10_7h_environment(m)
    for field,value in (("source",""),("identities",""),("passed",True),
                        ("closure",0),("tree",""),("group","publication"),("run","")):
        bad = deepcopy(m)
        bad["evidence"]["windows"]["receipt"][field] = value
        with pytest.raises(AssertionError):
            p10_7h_environment(bad)
    record_testsuite_property("p10_7h_qualification",json.dumps({
        "current_tree":git_tree(rows),"environment_passed":7,"historical_replays":1366,
        "negative_controls":7,"worker_checks_pending_external_review":3,
        "original_snap_pass_credit":0,"C09":"BLOCKED","closure":False},sort_keys=True))


def p10_8_review(m):
    source = "ba8269d78a0ae65f65800d8d5aa27e635af78a6b"
    tree = "d71477adeb6f9868564e0773fcf8a5e0c40ebe7c"
    run = "52312990272"
    assert m["authority"] == "HOLD" and m["controls"] == p10_7_manifest()["controls"]
    assert m["controls"]["C09"] == "BLOCKED"
    decision = m["decision"]
    assert decision["investigation"] == "CONCLUDE_BOUNDED"
    assert decision["production"] is decision["current_equivalence"] is False
    assert decision["open_items"] == ["OI-10","OI-12"]
    assert decision["carry"] == [f"Q{i:02}" for i in range(1,11)] + [f"R{i}" for i in range(1,14)]
    assert m["accepted"]["source_commit_sha"] == source and m["accepted"]["github_run_id"] == "52313085831"
    manual = m["manual"]
    assert [manual[k] for k in ("targeted","engine","properties")] == [3835,60,3057]
    assert manual["gate"]["current_tree"] == tree and manual["gate"]["closure"] is False
    evidence = m["evidence"]
    old = p10_7h_manifest()["evidence"]
    assert set(evidence) == set(old) | {"snap"} and len({x["artifact"] for x in evidence.values()}) == 9
    for name in ("windows","publication","e46","e54","f46","f5"):
        field = "source" if name in ("windows","publication") else "campaign"
        expected = dict(old[name]["receipt"],run=run,**{field:source})
        if field == "source":
            expected["tree"] = tree
        rec = evidence[name]["receipt"]
        for k in ("tree","run","attempt",field,"identities","passed","closure"):
            assert type(rec[k]) is type(expected[k]) and rec[k] == expected[k]
        if field == "campaign":
            assert rec["current_equivalence"] is False
            assert all(rec[k] == expected[k] for k in ("profile","commit","original_run"))
        else:
            assert rec["group"] == name
    snap = evidence["snap"]
    receipt = snap["receipt"]
    assert receipt["source"] == source and receipt["tree"] == tree
    assert receipt["run"] == run and receipt["attempt"] == "1" and receipt["closure"] is False
    assert receipt["successors"] == ["gb011","e83","e85"]
    for credit in (receipt["original_pass_credit"],decision["original_snap_pass_credit"]):
        assert type(credit) is int and credit == 0
    smoke, service, conf = (snap[k] for k in receipt["successors"])
    assert [v["id"] for v in smoke["nodes"]] == ["alpha","beta"]
    assert [e["relation"] for e in smoke["edges"]] == ["SUPPORTS","REFERENCES","REFLEXIVE"]
    assert [e["metadata"]["line"] for e in smoke["edges"]] == [1,2,3]
    assert len(set(smoke["mapping"]["semantic_edge_occurrence_to_backend"].values())) == 3
    assert service["discovered"] == ["B","C"]
    assert service["mode"] == conf["backend_native_query_mode"] == "snap_isolated_worker_tneanet_edge_ids"
    assert service["adjacency"]["native_adjacency_lookups"] == 3
    assert service["adjacency"]["native_edge_occurrences_read"] == 4
    worker = conf["native_worker"]
    assert worker["container_image"] == worker["container_image_id"] == receipt["image"]
    assert worker["container_policy"]["network"] == "none"
    assert worker["container_policy"]["repository_mount"] is False
    assert worker["container_policy"]["root_filesystem"] == "read_only"
    assert conf["source_revision"] == source and conf["workflow_run_id"] == run
    assert conf["backend"] == "snap" and conf["status"] == "passed"
    projection = conf["projection_round_trip"]
    assert projection["exact"] is True and (projection["node_count"],projection["edge_occurrence_count"]) == (5,8)
    cases = conf["conformance_cases"]
    assert len(cases) == conf["case_count"] == 7
    assert {x["name"] for x in cases} == {"outgoing_all","incoming_all","bidirectional_all",
        "relation_filter","depth_bound","visited_node_bound","step_bound"}
    assert all(x["reference_parity"] is x["repeat_deterministic"] is True for x in cases)
    metrics = conf["backend_execution"]
    assert metrics["queries_attempted"] == metrics["queries_succeeded"] == metrics["parity_verified_queries"] == 14
    assert metrics["native_adjacency_lookups"] == 34 and metrics["native_edge_occurrences_read"] == 96
    for value in (metrics["parity_failures"],metrics["queries_failed"],conf["network_calls"],conf["provider_calls"]):
        assert type(value) is int and value == 0


def test_p10_8_decision(record_testsuite_property):
    from copy import deepcopy
    rows = tree_rows()
    m = p10_8_manifest()
    p10_accept_check(rows)
    prior = p10_8_predecessor_rows(rows)
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(p10_accept_predecessor_rows(rows)) == m["expected"][2] == 3146
    assert git_tree(prior) == "d71477adeb6f9868564e0773fcf8a5e0c40ebe7c"
    assert m["originals"] == P10_8_ORIGINALS
    tracked = {p:h for p,_,h in rows}
    assert blob_id((ROOT/P10_8_REPORT).read_bytes()) == tracked[P10_8_REPORT] == m["report"]
    for path in m["prefixes"]:
        p10_8_parent_doc(path,rows)
    for path,digest in m["evidence"]["snap"]["inputs"].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == digest
    p10_8_review(m)
    changes = [("authority","ALLOW"),("controls.C09","PASS"),("decision.production",True),
        ("decision.current_equivalence",True),("decision.carry",[]),("evidence.windows.receipt.tree",""),
        ("evidence.e54.receipt.current_equivalence",True),("evidence.snap.receipt.original_pass_credit",False),
        ("evidence.snap.receipt.image",""),("evidence.snap.e83.discovered",["C","B"]),
        ("evidence.snap.e85.backend_execution.parity_failures",False),
        ("evidence.snap.e85.backend_execution.parity_verified_queries",13),
        ("evidence.snap.e85.native_worker.container_policy.network","host"),
        ("evidence.snap.e85.conformance_cases",[])]
    for path,value in changes:
        bad = deepcopy(m)
        obj = bad
        *keys,last = path.split(".")
        for key in keys:
            obj = obj[key]
        obj[last] = value
        with pytest.raises(AssertionError):
            p10_8_review(bad)
    record_testsuite_property("p10_8_decision",json.dumps(dict(m["decision"],controls=m["controls"],
        current_tree=git_tree(rows),negative_controls=len(changes),authority=m["authority"],
        worker_successors=3,original_snap_pass_credit=0),sort_keys=True))


def p10_accept_check(rows):
    from collections import Counter
    m = p10_accept_manifest()
    prior = p10_accept_predecessor_rows(rows)
    assert m["originals"] == P10_ACCEPT_ORIGINALS and m["authority"] == "HOLD"
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(c09_1_predecessor_rows(rows)) == m["expected"][2] == 3148
    for path in m["prefixes"]:
        p10_accept_parent_doc(path,rows)
    current = {p:h for p,_,h in rows}
    assert blob_id((ROOT/P10_ACCEPT_REPORT).read_bytes()) == current[P10_ACCEPT_REPORT] == m["report"]
    receipt, catalog = m["accepted"], m["catalog"]
    assert receipt["github_run_id"] == catalog["github_run_id"] == "52316101810"
    assert receipt["source_commit_sha"] == catalog["source_commit_sha"] == "f2c148627935cd75552db4ee7ef313741fba6e50"
    assert receipt["bundle_sha256"] == catalog["bundle_sha256"]
    assert catalog["status"] == "passed" and catalog["regression_status"] == "not_run"
    plan = p10_8_manifest()
    expected = dict(plan["decision"],current_tree=git_tree(prior),controls=plan["controls"],
                    negative_controls=14,authority="HOLD",worker_successors=3)
    assert json.dumps(m["decision"],sort_keys=True) == json.dumps(expected,sort_keys=True)
    modules = m["modules"]
    paths = {p:h for p,_,h in prior if p.startswith("tests/") and p.endswith(".py")
             and (Path(p).name.startswith("test_") or p.endswith("_test.py"))}
    assert len(paths) == 510 and paths == {p:x["blob"] for p,x in modules.items()}
    selected = {line.strip()[2:] for line in (ROOT/"validation/profiles/G3.0.115.yaml").read_text().splitlines()
                if line.strip().startswith("- tests/")}
    assert len(selected) == 145 and selected == {p for p,x in modules.items() if x["profile"]}
    assert selected == {p for p,x in modules.items() if x["groups"] == ["targeted"]}
    totals = Counter()
    for x in modules.values():
        totals.update(x["outcomes"])
    assert totals == {"pass":8476,"failure":1111,"error":27,"skipped":187}
    assert sum(sum(x["outcomes"].values()) for p,x in modules.items() if p not in selected) == 5980
    assert sum(x["profile"] for x in modules.values()) == catalog["targeted_tests"] == 3836
    assert len(set(map(tuple,m["added"]))) == len(m["added"]) == 15


def c09_1_digest(names):
    return hashlib.sha256(json.dumps(sorted(names)).encode()).hexdigest()


def c09_1_expected(rows):
    import base64
    import zlib
    m = c09_1_manifest()
    prior = c09_1_predecessor_rows(rows)
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(c09_1a_predecessor_rows(rows)) == m["expected"][2] == 3150
    assert git_tree(prior) == "db34ff19d30ec5206ffc830b95d95abf9cce5760"
    assert m["authority"] == "HOLD" and m["originals"] == C09_1_ORIGINALS
    tracked = {p:h for p,_,h in rows}
    assert blob_id((ROOT/C09_1_REPORT).read_bytes()) == tracked[C09_1_REPORT] == m["report"]
    for path in m["prefixes"]:
        c09_1_parent_doc(path,rows)
    accepted = p10_accept_manifest()
    modules = accepted["modules"]
    assert m["historical_run"] == accepted["prior_run"]
    assert m["accepted_run"] == accepted["accepted"]["github_run_id"]
    suffixes = json.loads(zlib.decompress(base64.b64decode(m["nodeids_zlib_base64"],validate=True)))
    assert set(suffixes) == set(modules) and len(modules) == 510
    names = [p+"::"+name for p,items in suffixes.items() for name in items]
    assert len(names) == len(set(names)) == 9801 and c09_1_digest(names) == m["historical"]
    deferred = {p for p,x in modules.items() if not x["profile"]}
    assert len(deferred) == 365
    gate = "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py"
    assert all(c == gate[:-3].replace("/",".") for c,_ in accepted["added"])
    names += [gate+"::"+n for _,n in accepted["added"]]
    names.append(gate+"::test_c09_1_collection")
    assert len(names) == len(set(names)) == 9817 and c09_1_digest(names) == m["combined"]
    outside = {n for n in names if n.split("::",1)[0] in deferred}
    assert len(outside) == 5980 and c09_1_digest(outside) == m["deferred"]
    return c09_1a_reconcile(rows,set(names),outside)


def c09_1_compare(expected,report):
    from collections import Counter
    counts = Counter(report["ids"])
    drift = dict(missing=sorted(expected-counts.keys()),extra=sorted(counts.keys()-expected),
                 duplicate=sorted(n for n,v in counts.items() if v != 1),
                 collection_issues=report["issues"],deselected=report["deselected"])
    if any(drift.values()):
        raise AssertionError({k:(len(v),v[:10]) for k,v in drift.items() if v})
    return dict(count=len(counts),identities=c09_1_digest(counts),
                order=hashlib.sha256(json.dumps(report["ids"]).encode()).hexdigest())


def c09_1_collect(paths):
    import os
    import tempfile
    # Fresh interpreter per population. Keep stdout separate from machine data.
    script = """
import json, pathlib, pytest, sys
paths = json.load(sys.stdin)
report = dict(ids=[],issues=[],deselected=[])
class Inventory:
    def pytest_collectreport(self, report):
        if not report.passed:
            self.issues.append([report.nodeid,report.outcome,str(report.longrepr)[:500]])
    def pytest_deselected(self, items):
        report['deselected'].extend(x.nodeid for x in items)
    def pytest_collection_finish(self, session):
        report['ids'] = [x.nodeid for x in session.items]
inventory = Inventory()
inventory.issues = report['issues']
status = pytest.main(['--collect-only','-q','-p','no:cacheprovider',*paths],plugins=[inventory])
pathlib.Path(sys.argv[1]).write_text(json.dumps(report),encoding='utf-8')
sys.exit(int(status))
"""
    env = {k:v for k,v in os.environ.items() if k not in ("PYTEST_ADDOPTS","PYTEST_CURRENT_TEST")}
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp)/"collection.json"
        proc = subprocess.run([sys.executable,"-B","-c",script,str(output)],cwd=ROOT,
                              input=json.dumps(sorted(paths)),env=env,text=True,
                              stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
        if proc.returncode or not output.exists():
            raise AssertionError((proc.returncode,proc.stdout[-4000:],
                                  json.loads(output.read_text())["issues"][:5] if output.exists() else []))
        return json.loads(output.read_text(encoding="utf-8"))


def test_c09_1_collection(record_testsuite_property):
    rows = tree_rows()
    combined,deferred = c09_1_expected(rows)
    c09_5_check(rows,combined,record_testsuite_property)
    modules = {n.split("::",1)[0] for n in combined}
    tracked = {p:h for p,_,h in rows}
    assert modules == {p for p in tracked if p.startswith("tests/") and p.endswith(".py")
                       and (Path(p).name.startswith("test_") or p.endswith("_test.py"))}
    def check_sources():
        for path in modules:
            assert blob_id((ROOT/path).read_bytes()) == tracked[path],path
    check_sources()
    results = {}
    missing = deferred - {c09_1a_manifest()["addition"]}
    with pytest.raises(AssertionError):
        c09_1_compare(deferred,dict(ids=sorted(missing),issues=[],deselected=[]))
    for kind,expected in (("combined",combined),("deferred",deferred)):
        paths = {n.split("::",1)[0] for n in expected}
        results[kind] = c09_1_compare(expected,c09_1_collect(paths))
        check_sources()
    for ids,issues,removed in ((["a"],[],[]),(["a","b","a"],[],[]),(["a","c"],[],[]),
                               (["a","b"],["skip"],[]),(["a","b"],[],["x"])):
        with pytest.raises(AssertionError):
            c09_1_compare({"a","b"},dict(ids=ids,issues=issues,deselected=removed))
    record_testsuite_property("c09_1_collection",json.dumps(dict(results,
        source=git(ROOT,"rev-parse","HEAD").decode().strip(),tree=git_tree(rows),
        modules=len(modules),deferred_modules=365,negative_controls=6,reviewed_addition=c09_1a_manifest()["addition"],
        deferred_execution_credit=0,closure=False,authority="HOLD"),sort_keys=True))


def c09_1a_prior_native(rows):
    import base64
    import zlib
    m = c09_1a_manifest()
    path = m["native"]
    assert blob_id((ROOT/path).read_bytes()) == {p:h for p,_,h in rows}[path]
    assert blob_id(c09_4_restore(path,(ROOT/path).read_bytes())) == m["native_blob"]
    raw = zlib.decompress(base64.b64decode(m["previous_native"],validate=True))
    assert blob_id(raw) == C09_1A_ORIGINALS[path] == {p:h for p,_,h in c09_1a_predecessor_rows(rows)}[path]
    return raw


def c09_1a_reconcile(rows,combined,deferred):
    m = c09_1a_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(c09_4_predecessor_rows(rows)) == m["expected"][2] == 3152
    assert m["originals"] == C09_1A_ORIGINALS and m["authority"] == "HOLD"
    assert m["failed"]["github_run_id"] == "52324552668"
    assert m["failed"]["source_commit_sha"] == "fa7edd76376952dd76654a64b59c1ef6ae4abe00"
    tracked = {p:h for p,_,h in rows}
    assert blob_id((ROOT/C09_1A_REPORT).read_bytes()) == tracked[C09_1A_REPORT] == m["report"]
    for path in m["prefixes"]:
        c09_1a_parent_doc(path,rows)
    c09_1a_prior_native(rows)
    c09_4_check(rows)
    paired = p10_7d_manifest()
    assert paired["candidate"].keys()-paired["baseline"].keys() == {m["paired"]}
    assert paired["candidate"][m["paired"]] == "pass"
    path,cls,case = m["paired"].split("::")
    assert cls == path[:-3].replace("/",".")+".SourceCoverageBoundaryTests"
    assert case == "test_only_exact_fully_represented_inventory_is_complete"
    assert tracked[path] == paired["after"][path] == blob_id((ROOT/path).read_bytes())
    assert p10_accept_manifest()["modules"][path]["groups"] == ["graph-1"]
    node = path+"::"+cls.split(".")[-1]+"::"+case
    assert node == m["addition"] and node not in combined
    combined = combined | {node}
    deferred = deferred | {node}
    assert len(combined) == 9818 and c09_1_digest(combined) == m["combined"]
    assert len(deferred) == 5981 and c09_1_digest(deferred) == m["deferred"]
    assert len(combined-deferred) == 3837 and deferred < combined
    return combined,deferred


def c09_4_restore(path,raw):
    m = c09_4_manifest()
    assert blob_id(raw) == m["after"][path]
    if path == m["fixture"]:
        insert = m["insert"].encode()
        assert raw.count(insert) == 1
        raw = raw.replace(insert,b"",1)
    elif path == P9_2A_OI10:
        pin = m["after"][m["fixture"]].encode()
        assert raw.count(pin) == 1
        raw = raw.replace(pin,C09_4_ORIGINALS[m["fixture"]].encode(),1)
    else:
        assert path == m["native"]
        raw = raw[:m["native_prefix"]]
    assert blob_id(raw) == C09_4_ORIGINALS[path]
    return raw


def c09_4_check(rows):
    from collections import Counter
    m = c09_4_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == 3156 and len(c09_5_predecessor_rows(rows)) == m["expected"][2] == 3154
    assert m["authority"] == "HOLD" and m["originals"] == C09_4_ORIGINALS
    prior = c09_4_predecessor_rows(rows)
    assert git_tree(prior) == m["tree"] == "06ec11a4aff48e041f5cefd10e8a1176fc10407f"
    tracked = {p:h for p,_,h in rows}
    assert blob_id((ROOT/C09_4_REPORT).read_bytes()) == tracked[C09_4_REPORT] == m["report"]
    for path in m["prefixes"]:
        c09_4_parent_doc(path,rows)
    for path,digest in m["after"].items():
        assert tracked[path] == digest
        raw = (ROOT/path).read_bytes()
        c09_4_restore(path,raw)
        with pytest.raises(AssertionError):
            c09_4_restore(path,raw+b" ")
    rule = "audit_engine/semantic_audit/ae32c/graph_rule_engine.py"
    assert tracked[rule] == p10_7d_manifest()["after"][rule] == blob_id((ROOT/rule).read_bytes())
    assert tracked[rule] in m["insert"] and rule in m["insert"]
    artifacts = m["evidence"]
    assert len(artifacts) == len({v["id"] for v in artifacts.values()}) == 34
    batches = [v for k,v in artifacts.items() if k.startswith("p106-")]
    assert len(batches) == 20 and sum(v["count"] for v in batches) == 9818
    totals = Counter()
    for v in batches:
        totals.update(v.get("outcomes",{}))
    assert totals == m["outcomes"] == {"pass":8499,"failure":1104,"error":27,"skipped":187}
    assert artifacts["p106-networkx"]["status"] == "timeout" and len(m["timeout"]) == 1
    plan = m["interactions"]
    assert plan["source"] == m["source"] and plan["tree"] == m["tree"]
    assert len(set(plan["modules"])) == len(plan["modules"]) == 10
    assert set(plan["modules"]) == set(plan["counts"]) == set(plan["identities"])
    assert sum(plan["counts"].values()) == 134


def c09_5_review(m,combined):
    assert m["authority"] == "HOLD" and m["decision"] == "BLOCKED"
    assert m["production"] is False and m["closure"] is False
    assert m["accepted"]["github_run_id"] == "52370897730" and m["run"] == "52370821439"
    assert m["accepted"]["source_commit_sha"] == m["inventory"]["source"] == "c664eb5936d5467000fe3943a9d83f981d04ec43"
    assert m["inventory"]["combined"]["identities"] == c09_1_digest(combined)
    a = m["artifacts"]
    assert len(a) == len({x["id"] for x in a.values()}) == 17
    retry = a["c092-networkx"]
    assert retry["status"] == "timeout" and retry["seconds"] >= 600
    assert [retry["case"]] == m["exceptions"]["timeout"] == c09_4_manifest()["timeout"]
    assert c09_4_manifest()["evidence"]["p106-networkx"]["status"] == "timeout"
    sample = a["c094-interactions"]
    assert sample["count"] == 134 and sample["orders"] == 2 and sample["executions"] == 402
    for name,count in (("p8-2b-igraph",20),("p8-2b-graph-tool",20),("p8-2c-snap",21)):
        status = a[name]["status"]
        assert status["source"] == m["accepted"]["source_commit_sha"]
        assert status["native_credit"] is True and status["tests"] == status["properties"] == count
    assert sum(v["count"] for k,v in a.items() if k.startswith("p107a-native-")) == 84
    assert m["unique_supplement"] == 132
    counts = dict(structural_failure=1098,structural_error=27,native_history=52,
                  inapplicable=6,snap_review=3,timeout=1,supplement_failure=6,supplement_skipped=126)
    assert set(m["exceptions"]) == set(counts)
    unseen = set(combined)
    for group,count in counts.items():
        ids = m["exceptions"][group]
        assert len(ids) == len(set(ids)) == count and set(ids) <= unseen
        assert m["partitions"][group] == dict(count=count,digest=c09_1_digest(ids))
        unseen.difference_update(ids)
    assert len(unseen) == 8499 and c09_1_digest(unseen) == m["partitions"]["wide_pass"]["digest"]
    assert m["unresolved"] == dict(structural=1125,native_history=52,networkx=1)


def c09_5_check(rows,combined,record_testsuite_property):
    from copy import deepcopy
    m = c09_5_manifest()
    assert len(rows) == EXPECTED_ENTRY_COUNT == m["expected"][2] == 3156
    assert m["originals"] == C09_5_ORIGINALS
    assert git_tree(c09_5_predecessor_rows(rows)) == m["tree"] == m["inventory"]["tree"]
    assert blob_id((ROOT/C09_5_REPORT).read_bytes()) == {p:h for p,_,h in rows}[C09_5_REPORT] == m["report"]
    for path in m["prefixes"]:
        c09_5_parent_doc(path,rows)
    c09_5_review(m,combined)
    changes = [("authority","ALLOW"),("decision","PASS"),("production",True),("closure",0),
               ("artifacts.c092-networkx.status","passed"),("artifacts.c094-interactions.executions",401),
               ("artifacts.p8-2c-snap.status.native_credit",1),("exceptions.structural_error",[]),
               ("exceptions.native_history",[]),("unique_supplement",152)]
    for path,value in changes:
        bad = deepcopy(m)
        obj = bad
        *keys,last = path.split(".")
        for key in keys:
            obj = obj[key]
        obj[last] = value
        with pytest.raises(AssertionError):
            c09_5_review(bad,combined)
    record_testsuite_property("c09_5_decision",json.dumps(dict(decision=m["decision"],authority=m["authority"],
        production=False,closure=False,negative_controls=len(changes),unresolved=m["unresolved"],
        sample_executions=402,unique_supplement=132,source_tree=git_tree(rows)),sort_keys=True))
