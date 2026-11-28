"""Encode Pascal source as a Hisoft Pascal 4T editor text body, as saved to tape by the editor's P command.

Each line is stored as: line number (2 bytes, little-endian), leading-space count, text with
uppercase reserved words replaced by single-byte tokens, carriage return. The text ends with
a zero line number. Token values come from reference saves made on 4T 1.5 for the MZ-700.
"""

import re

DEFAULT_FIRST_LINE = 10
DEFAULT_STEP = 10

_RESERVED_WORD_TOKENS = {
    "PROGRAM": 0x81, "DIV": 0x82, "CONST": 0x83, "PROCEDURE": 0x84, "FUNCTION": 0x85,
    "NOT": 0x86, "OR": 0x87, "AND": 0x88, "MOD": 0x89, "VAR": 0x8A,
    "OF": 0x8B, "TO": 0x8C, "DOWNTO": 0x8D, "THEN": 0x8E, "UNTIL": 0x8F,
    "END": 0x90, "DO": 0x91, "ELSE": 0x92, "REPEAT": 0x93, "CASE": 0x94,
    "WHILE": 0x95, "FOR": 0x96, "IF": 0x97, "BEGIN": 0x98, "WITH": 0x99,
    "GOTO": 0x9A, "SET": 0x9B, "ARRAY": 0x9C, "FORWARD": 0x9D, "RECORD": 0x9E,
    "TYPE": 0x9F, "IN": 0xA0, "LABEL": 0xA1, "NIL": 0xA2, "PACKED": 0xA3,
}
_WORD_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9]*")
_LINE_NUMBER_SIZE = 2
_LINE_END = b"\x0d"
_END_OF_TEXT = bytes(_LINE_NUMBER_SIZE)
_MAX_LINE_NUMBER = 32767
_MAX_LINE_LENGTH = 80
_SPACE = " "
_FIRST_UNSUPPORTED_CHARACTER = chr(0x7F)
_UNSUPPORTED_CHARACTERS = {
    "\t": "tab (4T stores leading spaces only)",
    "{": "curly brace (use (* *) comments)",
    "}": "curly brace (use (* *) comments)",
}


def encode_text(source: str, *, first_line: int = DEFAULT_FIRST_LINE, step: int = DEFAULT_STEP) -> bytes:
    """Return the 4T text body for the source, numbering lines from first_line in steps of step."""
    body = bytearray()
    for index, line in enumerate(source.splitlines()):
        source_line_number = index + 1
        try:
            body += _encode_line(first_line + index * step, line)
        except ValueError as error:
            raise ValueError(f"line {source_line_number}: {error}") from None
    return bytes(body + _END_OF_TEXT)


def _encode_line(line_number: int, line: str) -> bytes:
    if line_number > _MAX_LINE_NUMBER:
        raise ValueError(f"line number {line_number} exceeds 4T's maximum of {_MAX_LINE_NUMBER}")
    if len(line) > _MAX_LINE_LENGTH:
        raise ValueError(f"{len(line)} characters exceeds 4T's {_MAX_LINE_LENGTH}-character line buffer")
    _check_characters(line)
    text = line.lstrip(_SPACE)
    leading_spaces = len(line) - len(text)
    return (
        line_number.to_bytes(_LINE_NUMBER_SIZE, "little")
        + bytes([leading_spaces])
        + _tokenise(text)
        + _LINE_END
    )


def _check_characters(line: str) -> None:
    for character in line:
        if character in _UNSUPPORTED_CHARACTERS:
            raise ValueError(f"unsupported {_UNSUPPORTED_CHARACTERS[character]}")
        if character >= _FIRST_UNSUPPORTED_CHARACTER:
            raise ValueError(f"unsupported non-ASCII character {character!r}")


def _tokenise(text: str) -> bytes:
    encoded = bytearray()
    position = 0
    for word in _WORD_PATTERN.finditer(text):
        encoded += text[position:word.start()].encode("ascii")
        token = _RESERVED_WORD_TOKENS.get(word.group())
        encoded += bytes([token]) if token is not None else word.group().encode("ascii")
        position = word.end()
    encoded += text[position:].encode("ascii")
    return bytes(encoded)
