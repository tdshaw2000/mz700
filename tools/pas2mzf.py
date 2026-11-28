"""Convert a Pascal source file to an MZF tape file that Hisoft Pascal 4T's editor loads with G,,NAME.

Usage: python3 -m tools.pas2mzf <source.pas> [--copy-to DIRECTORY]

Writes <source directory>/build/<NAME>.mzf, where NAME is the source file's stem in uppercase.
"""

import argparse
import shutil
import sys
from pathlib import Path

from tools.hisoft_text import encode_text
from tools.mzf import build_record

_HISOFT_TEXT_TYPE = 0xB0
_HISOFT_TEXT_LOAD_ADDRESS = 0x62B0
_HISOFT_TEXT_EXEC_ADDRESS = 0x1200
_BUILD_DIRECTORY_NAME = "build"
_MZF_SUFFIX = ".mzf"
_PROGRAM_NAME = "pas2mzf"
_SUCCESS = 0
_FAILURE = 1


def main(arguments: list[str]) -> int:
    options = _parse_arguments(arguments)
    try:
        output = _convert(options.source, options.copy_to)
    except (OSError, ValueError) as error:
        print(f"{_PROGRAM_NAME}: {error}", file=sys.stderr)
        return _FAILURE
    print(output)
    return _SUCCESS


def _parse_arguments(arguments: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog=_PROGRAM_NAME, description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path, help="Pascal source file")
    parser.add_argument("--copy-to", type=Path, help="also copy the .mzf into this existing directory")
    return parser.parse_args(arguments)


def _convert(source: Path, copy_to: Path | None) -> Path:
    if copy_to is not None and not copy_to.is_dir():
        raise ValueError(f"--copy-to directory {copy_to} does not exist")
    record = _build_tape_record(source)
    output = source.parent / _BUILD_DIRECTORY_NAME / (source.stem.upper() + _MZF_SUFFIX)
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(record)
    if copy_to is not None:
        shutil.copyfile(output, copy_to / output.name)
    return output


def _build_tape_record(source: Path) -> bytes:
    try:
        body = encode_text(source.read_text(encoding="ascii", errors="replace"))
    except ValueError as error:
        raise ValueError(f"{source.name}: {error}") from None
    return build_record(
        file_type=_HISOFT_TEXT_TYPE,
        name=source.stem.upper(),
        load_address=_HISOFT_TEXT_LOAD_ADDRESS,
        exec_address=_HISOFT_TEXT_EXEC_ADDRESS,
        body=body,
    )


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
