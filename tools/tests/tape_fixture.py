"""Extract the MZF record from an mz800emu .tmz save, using the layout observed in the reference fixtures.

Observed layout: 'TapeMZ!' signature, then a block whose creator-string length byte sits at
CREATOR_LENGTH_OFFSET, followed by the creator string, the 128-byte MZF header, a 4-byte
little-endian body length, and the body.
"""

from pathlib import Path

FIXTURE_DIRECTORY = Path(__file__).parent / "fixtures"

_CREATOR_LENGTH_OFFSET = 0x10
_MZF_HEADER_SIZE = 128
_BODY_LENGTH_SIZE = 4


def read_mzf_record(fixture_name: str) -> tuple[bytes, bytes]:
    """Return (header, body) of the MZF record inside the named fixture."""
    data = (FIXTURE_DIRECTORY / fixture_name).read_bytes()
    header_start = _CREATOR_LENGTH_OFFSET + 1 + data[_CREATOR_LENGTH_OFFSET]
    body_length_start = header_start + _MZF_HEADER_SIZE
    body_start = body_length_start + _BODY_LENGTH_SIZE
    body_length = int.from_bytes(data[body_length_start:body_start], "little")
    return data[header_start:body_length_start], data[body_start:body_start + body_length]
