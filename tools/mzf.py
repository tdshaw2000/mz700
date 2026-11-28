"""Build Sharp MZ tape records in the MZF format: a 128-byte header followed by the body."""

_NAME_FIELD_SIZE = 17
_MAX_NAME_LENGTH = _NAME_FIELD_SIZE - 1
_NAME_TERMINATOR = b"\x0d"
_COMMENT_SIZE = 104
_WORD_SIZE = 2
_MAX_BODY_SIZE = 0xFFFF


def build_record(*, file_type: int, name: str, load_address: int, exec_address: int, body: bytes) -> bytes:
    """Return the MZF record (header + body) for a tape file."""
    if len(body) > _MAX_BODY_SIZE:
        raise ValueError(f"body is {len(body)} bytes; an MZF record holds at most {_MAX_BODY_SIZE}")
    header = (
        bytes([file_type])
        + _encode_name(name)
        + _word(len(body))
        + _word(load_address)
        + _word(exec_address)
        + bytes(_COMMENT_SIZE)
    )
    return header + body


def _encode_name(name: str) -> bytes:
    if len(name) > _MAX_NAME_LENGTH:
        raise ValueError(f"tape name {name!r} is longer than {_MAX_NAME_LENGTH} characters")
    try:
        encoded = name.encode("ascii")
    except UnicodeEncodeError as error:
        raise ValueError(f"tape name {name!r} must be ASCII") from error
    return encoded.ljust(_NAME_FIELD_SIZE, _NAME_TERMINATOR)


def _word(value: int) -> bytes:
    return value.to_bytes(_WORD_SIZE, "little")
