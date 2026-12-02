"""Read-only, bounded F1 compatibility census of a pinned Git tree.

Static candidates are not resolved runtime calls or evidence of safe extraction.
No target module is imported/executed; only Git object bytes and ASTs are read.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import tokenize
from collections import defaultdict, deque

SYMBOLS = ("SemanticGraph", "SemanticNode", "SemanticEdge", "TraversalDirection")
ANCHORS = {
    "audit_engine.semantic_audit.core.semantic_graph",
    "audit_engine.semantic_audit.graph.analysis.models",
    "graph_engine.model.semantic_graph",
    "graph_engine.contracts.traversal",
}
TOKEN = re.compile(r"\b(?:SemanticGraph|SemanticNode|SemanticEdge|TraversalDirection)\b")
DOTTED = re.compile(
    r"audit_engine\.semantic_audit\.(?:core\.semantic_graph|graph\.analysis(?:\.models)?)"
    r"|graph_engine\.(?:model\.semantic_graph|contracts\.traversal)"
)
DYNAMIC = re.compile(r"\b(?:import_module|__import__|getattr|setattr|__module__|__qualname__|pickle|cloudpickle|dill|find_spec|run_module|run_path)\b")
TEXT_EXTS = {
    ".py", ".pyi", ".yaml", ".yml", ".json", ".jsonl", ".toml", ".md", ".rst",
    ".txt", ".ini", ".cfg", ".conf", ".sh", ".ps1", ".bat", ".cmd", ".xml",
    ".tex", ".csv", ".tsv", ".ipynb", ".html", ".sql", ".js", ".ts", ".in",
    ".gitignore", ".gitattributes", ".gitmodules", ".dockerignore", ".env",
}
MAX_BLOB = 4 * 1024 * 1024
MAX_TOTAL = 128 * 1024 * 1024
MAX_ENTRIES = 20000


def git(root: Path, *args: str, data: bytes | None = None) -> bytes:
    return subprocess.run(
        ["git", "-C", str(root), *args], input=data, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, check=True, timeout=120,
    ).stdout


def module_name(path: str) -> str | None:
    p = PurePosixPath(path)
    if p.suffix != ".py":
        return None
    parts = list(p.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts) if parts and all(x.isidentifier() for x in parts) else None


def imports_from(text: str, path: str, *, symbols=SYMBOLS, anchors=ANCHORS) -> dict:
    """Conservative syntax-level import candidates, including conditional imports."""
    try:
        tree = ast.parse(text, filename=path)
    except (SyntaxError, ValueError, RecursionError) as exc:
        return {"ast_status": "parse_error", "ast_error": type(exc).__name__,
                "ast_error_line": getattr(exc, "lineno", None), "imports": [],
                "target_imports": [], "dynamic_calls": [], "unresolved_relative": [],
                "symbol_definitions": []}
    name = module_name(path)
    package = name if path.endswith("/__init__.py") else (name or "").rpartition(".")[0]
    imports, direct, dynamic, unresolved, definitions = [], [], [], [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append({"line": node.lineno, "module": alias.name, "alias": alias.asname})
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if node.level:
                try:
                    mod = importlib.util.resolve_name("." * node.level + mod, package)
                except (ImportError, ValueError):
                    unresolved.append(node.lineno)
                    continue
            imports.append({"line": node.lineno, "module": mod, "alias": None})
            for alias in node.names:
                imports.append({"line": node.lineno, "module": mod + "." + alias.name,
                                "alias": alias.asname})
                if alias.name in symbols or alias.name == "*" and (
                    mod in anchors or mod == "audit_engine.semantic_audit.graph.analysis"
                ):
                    direct.append({"line": node.lineno, "module": mod,
                                   "symbol": alias.name, "alias": alias.asname})
        elif isinstance(node, ast.Call):
            func = node.func
            spelling = (func.id if isinstance(func, ast.Name)
                        else func.attr if isinstance(func, ast.Attribute) else "")
            if spelling in {"import_module", "__import__", "getattr", "setattr",
                            "find_spec", "run_module", "run_path", "load", "loads"}:
                dynamic.append({"line": node.lineno, "call": spelling,
                                "literal_first_arg": bool(node.args and isinstance(node.args[0], ast.Constant)
                                                          and isinstance(node.args[0].value, str))})
        elif isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in symbols:
            definitions.append({"line": node.lineno, "name": node.name})
    return {"ast_status": "parsed", "imports": sorted(imports, key=lambda x: (x["line"], x["module"])),
            "target_imports": sorted(direct, key=lambda x: (x["line"], x["symbol"])),
            "dynamic_calls": sorted(dynamic, key=lambda x: (x["line"], x["call"])),
            "unresolved_relative": sorted(unresolved),
            "symbol_definitions": sorted(definitions, key=lambda x: (x["line"], x["name"]))}


def text_signals(text: str, *, token=TOKEN, dotted=DOTTED, extra_signals=None) -> dict:
    patterns = {"symbol_lines": token, "dotted_lines": dotted, "dynamic_lines": DYNAMIC}
    patterns.update(extra_signals or {})
    signals = {field: [] for field in patterns}
    for number, line in enumerate(text.splitlines(), 1):
        for field, regex in patterns.items():
            if regex.search(line):
                signals[field].append(number)
    return signals


def candidate_closure(rows: list[dict]) -> list[str]:
    """Reverse closure over possible tracked imports, not a resolved call graph.

    A module import can load package initializers. Ambiguous module paths and
    unresolved imports are retained as limitations, not assumed absent.
    """
    modules = defaultdict(set)
    for row in rows:
        name = module_name(row["path"])
        if name:
            modules[name].add(row["path"])
    reverse = defaultdict(set)
    seeds = set()
    for row in rows:
        p = row["path"]
        if row.get("symbol_lines") or row.get("dotted_lines") or row.get("target_imports"):
            if p.endswith(".py"):
                seeds.add(p)
        for imp in row.get("imports", []):
            parts = imp["module"].split(".")
            for end in range(1, len(parts) + 1):
                for target in modules.get(".".join(parts[:end]), ()):
                    if target != p:
                        reverse[target].add(p)
    seen = set(seeds)
    queue = deque(sorted(seeds))
    while queue:
        for dependent in sorted(reverse.get(queue.popleft(), ())):
            if dependent not in seen:
                seen.add(dependent)
                queue.append(dependent)
    return sorted(seen)


def scan(root: Path, revision: str = "HEAD", *, symbols=SYMBOLS, anchors=ANCHORS,
         token=TOKEN, dotted=DOTTED, extra_signals=None, all_regular=False,
         schema="ae46/f1-static-census/v1") -> dict:
    root = root.resolve()
    commit = git(root, "rev-parse", "--verify", revision + "^{commit}").decode("ascii").strip()
    tree = git(root, "rev-parse", commit + "^{tree}").decode("ascii").strip()
    entries = git(root, "ls-tree", "-r", "-l", "-z", "--full-tree", commit).split(b"\0")
    rows = []
    for entry in entries:
        if not entry:
            continue
        header, raw_path = entry.split(b"\t", 1)
        mode, kind, oid, size = header.decode("ascii").split()
        path = raw_path.decode("utf-8", "surrogateescape")
        rows.append({"path": path, "blob": oid, "mode": mode, "kind": kind,
                     "size": int(size) if size != "-" else None})
    if len(rows) > MAX_ENTRIES:
        raise ValueError("tree entry limit exceeded")
    # Prioritize Python, then other declared text candidates. Every excluded
    # path remains in the output with an explicit reason.
    ordered = sorted(rows, key=lambda r: (not r["path"].endswith((".py", ".pyi")), r["path"]))
    requested = {}
    total = 0
    for row in ordered:
        path, mode, size, oid = row["path"], row["mode"], row["size"], row["blob"]
        p = PurePosixPath(path)
        if row["kind"] != "blob" or mode not in {"100644", "100755"}:
            row["status"] = "excluded_nonregular"
        elif not all_regular and not (p.suffix.lower() in TEXT_EXTS or p.name.lower() in
                  {"makefile", "dockerfile", "license", "readme", ".gitignore",
                   ".gitattributes", ".gitmodules", ".dockerignore", ".env"}):
            row["status"] = "excluded_unclassified_extension"
        elif size is None or size > MAX_BLOB:
            row["status"] = "excluded_blob_budget"
        elif oid not in requested and total + size > MAX_TOTAL:
            row["status"] = "excluded_total_budget"
        else:
            row["status"] = "pending"
            if oid not in requested:
                requested[oid] = size
                total += size
    # No paths are passed to cat-file and no checked-out file is opened.
    # Git object hashes and exact byte lengths are checked independently.
    response = git(root, "cat-file", "--batch",
                   data=b"".join(x.encode("ascii") + b"\n" for x in requested))
    stream = io.BytesIO(response)
    objects = {}
    for oid, size in requested.items():
        fields = stream.readline().decode("ascii").split()
        if fields != [oid, "blob", str(size)]:
            raise ValueError("unexpected Git object response")
        raw = stream.read(size)
        if len(raw) != size or stream.read(1) != b"\n":
            raise ValueError("incomplete Git object response")
        algorithm = "sha1" if len(oid) == 40 else "sha256" if len(oid) == 64 else None
        if algorithm is None or hashlib.new(
            algorithm, b"blob " + str(size).encode("ascii") + b"\0" + raw
        ).hexdigest() != oid:
            raise ValueError("Git object identity mismatch")
        objects[oid] = raw
    if stream.read(1):
        raise ValueError("unexpected trailing Git object response")
    for row in rows:
        if row["status"] != "pending":
            continue
        raw = objects[row["blob"]]
        path = row["path"]
        if all_regular:
            # Lossless one-byte decoding for ASCII tokens in opaque blobs.
            # These are screening signals only, not decoded semantics.
            row["raw_ascii_signals"] = {k: v for k, v in text_signals(
                raw.decode("latin-1"), token=token, dotted=dotted,
                extra_signals=extra_signals).items() if v}
            if PurePosixPath(path).suffix.lower() in {".pyc", ".bin"}:
                row["status"] = "excluded_opaque_format"
                continue
        if raw.startswith(b"version https://git-lfs.github.com/spec/v1\n"):
            row["status"] = "excluded_lfs_pointer"
            continue
        try:
            if path.endswith((".py", ".pyi")):
                encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
                text = raw.decode(encoding)
            else:
                text = raw.decode("utf-8-sig")
        except (UnicodeError, SyntaxError, LookupError):
            row["status"] = "decode_error"
            continue
        if "\0" in text:
            row["status"] = "excluded_nul_content"
            continue
        row["status"] = "scanned"
        row.update(text_signals(text, token=token, dotted=dotted, extra_signals=extra_signals))
        if path.endswith((".py", ".pyi")):
            row.update(imports_from(text, path, symbols=symbols, anchors=anchors))
    rows.sort(key=lambda r: r["path"])
    statuses = defaultdict(int)
    ast_statuses = defaultdict(int)
    for row in rows:
        statuses[row["status"]] += 1
        if "ast_status" in row:
            ast_statuses[row["ast_status"]] += 1
    # Imports are used for computing the candidate closure, but compact them
    # to tracked module candidates for evidence; keep exact target imports and
    # all dynamic/relative signals. The CLI report includes full imports.
    candidates = candidate_closure(rows)
    return {"schema": schema, "commit": commit, "tree": tree,
            "limits": {"blob_bytes": MAX_BLOB, "total_bytes": MAX_TOTAL, "entries": MAX_ENTRIES},
            "read_unique_blob_bytes": total, "entry_count": len(rows),
            "statuses": dict(sorted(statuses.items())), "ast_statuses": dict(sorted(ast_statuses.items())),
            "possible_python_dependents": candidates, "rows": rows,
            "interpretation": "Static over-approximation; not caller closure, runtime evidence, or extraction authorization."}


def compact_evidence(report: dict) -> dict:
    """Retain every path/disposition and target signal without dumping source."""
    result = {k: v for k, v in report.items() if k != "rows"}
    result["rows"] = [
        {k: v for k, v in row.items() if k != "imports"}
        for row in report["rows"]
    ]
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path("."))
    parser.add_argument("--revision", default="HEAD")
    args = parser.parse_args()
    print(json.dumps(scan(args.repository, args.revision), sort_keys=True, ensure_ascii=True))


if __name__ == "__main__":
    main()
