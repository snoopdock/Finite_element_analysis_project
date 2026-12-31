"""Validate a pending occurrence against its independent positional witness."""


class OccurrenceTokenError(ValueError):
    pass


def require_occurrence(value, expected):
    if type(expected) is not int or expected < 0:
        raise ValueError("invalid occurrence oracle")
    if value is None:
        raise OccurrenceTokenError("missing")
    if type(value) is not int:
        raise OccurrenceTokenError("non-integer")
    if value != expected:
        raise OccurrenceTokenError("wrong position")
    return value
