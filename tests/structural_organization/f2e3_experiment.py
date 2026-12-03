"""Detached F2e.3 experiment; never a production codec or migration reader."""
import hashlib
import hmac
import json
import re

VERSION = "ae46-id-exp-v1"
DOMAIN = b"ae46-id-exp/v1\0"
MAX_BYTES = 16384
MAX_DEPTH = 32
MAX_ITEMS = 4096
MAX_INT = 9007199254740991
NAME = re.compile(r"[a-z][a-z0-9-]{0,63}\Z")


class Refusal(ValueError):
    pass


def namespace_check(namespace):
    if type(namespace) is not str or not NAME.fullmatch(namespace):
        raise Refusal("namespace")


def check_text(s):
    if type(s) is not str:
        raise Refusal("string")
    if len(s) > MAX_BYTES:
        raise Refusal("size")
    for ch in s:
        n = ord(ch)
        if 0xD800 <= n <= 0xDFFF or 0xFDD0 <= n <= 0xFDEF or n & 0xFFFF in (0xFFFE, 0xFFFF):
            raise Refusal("unicode")


def canonical(value):
    """Bounded traversal; count keys and values, including repeated aliases."""
    pieces = []
    size = 0
    count = 0
    active = set()

    def emit(s):
        nonlocal size
        raw = s.encode("utf-8")
        size += len(raw)
        if size > MAX_BYTES:
            raise Refusal("size")
        pieces.append(raw)

    def visit(v, depth):
        nonlocal count
        count += 1
        if count > MAX_ITEMS:
            raise Refusal("items")
        if depth > MAX_DEPTH:
            raise Refusal("depth")
        kind = type(v)
        if v is None:
            emit("null")
        elif kind is bool:
            emit("true" if v else "false")
        elif kind is int:
            if not -MAX_INT <= v <= MAX_INT:
                raise Refusal("integer")
            emit(str(v))
        elif kind is str:
            check_text(v)
            emit(json.dumps(v, ensure_ascii=False))
        elif kind in (list, dict):
            if id(v) in active:
                raise Refusal("cycle")
            if len(v) > MAX_ITEMS:
                raise Refusal("items")
            active.add(id(v))
            try:
                if kind is list:
                    emit("[")
                    for i, x in enumerate(v):
                        if i:
                            emit(",")
                        visit(x, depth + 1)
                    emit("]")
                else:
                    # Check all keys before sorting. Bound total key bytes before
                    # creating sort keys, even when values would later refuse.
                    key_size = 0
                    for k in v:
                        check_text(k)
                        key_size += len(k.encode("utf-8"))
                        if key_size > MAX_BYTES:
                            raise Refusal("size")
                    emit("{")
                    for i, k in enumerate(sorted(v, key=lambda x: x.encode("utf-16-be"))):
                        if i:
                            emit(",")
                        visit(k, depth + 1)
                        emit(":")
                        visit(v[k], depth + 1)
                    emit("}")
            finally:
                active.remove(id(v))
        else:
            raise Refusal("type")

    visit(value, 0)
    return b"".join(pieces)


def reject_number(_):
    raise Refusal("number")


def parse_integer(token):
    if token == "-0" or len(token) > 17:
        raise Refusal("integer")
    result = int(token)
    if not -MAX_INT <= result <= MAX_INT:
        raise Refusal("integer")
    return result


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Refusal("duplicate")
        result[key] = value
    return result


def decode(raw):
    """Wire provenance is separate from the decoded value; no ID from raw bytes."""
    if type(raw) is not bytes:
        raise Refusal("wire type")
    if len(raw) > MAX_BYTES:
        raise Refusal("size")
    try:
        # Bound syntactic nesting before invoking the recursive JSON parser.
        # Delimiters in strings (including escaped quotes) are not structural.
        quoted = escaped = False
        depth = 0
        for b in raw:
            if quoted:
                if escaped:
                    escaped = False
                elif b == 92:
                    escaped = True
                elif b == 34:
                    quoted = False
            elif b == 34:
                quoted = True
            elif b in (91, 123):
                depth += 1
                if depth > MAX_DEPTH + 1:
                    raise Refusal("depth")
            elif b in (93, 125):
                depth -= 1
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs,
                           parse_int=parse_integer, parse_float=reject_number,
                           parse_constant=reject_number)
    except Refusal:
        raise
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise Refusal("wire syntax") from exc
    canonical(value)
    return value


def frame(namespace, value):
    namespace_check(namespace)
    return DOMAIN + namespace.encode("ascii") + b"\0" + canonical(value)


def identify(namespace, value):
    # Establish admission before formatting the caller-supplied namespace.
    # frame validates the exact namespace type/grammar before payload encoding.
    preimage = frame(namespace, value)
    digest = hashlib.sha256(preimage).hexdigest()
    return VERSION + ":" + namespace + ":" + digest


def read_verified(raw, namespace, claimed_id):
    """Explicit experimental reader, never a fallback for legacy identifiers."""
    namespace_check(namespace)
    if type(claimed_id) is not str or not re.fullmatch(
        re.escape(VERSION + ":" + namespace + ":") + r"[0-9a-f]{64}", claimed_id
    ):
        raise Refusal("version or namespace")
    value = decode(raw)
    if not hmac.compare_digest(claimed_id, identify(namespace, value)):
        raise Refusal("binding")
    return value
