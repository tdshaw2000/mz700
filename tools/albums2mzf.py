"""Build a catalogue tape for the catalogue's R command from an albums file. That R loads it is unverified.

Usage: python3 -m tools.albums2mzf <file.albums> [--check] [--name NAME] [--copy-to DIRECTORY]

Checks the file against catalogue.pas's limits and prints how much space it uses. Without
--check, it also writes pascal/catalogue/build/<NAME>.mzf. See pascal/catalogue/albums.md.
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

from tools.album_file import Album, AlbumFileError, parse
from tools.catalogue_tape import Limits, Problem, check, read_limits, space_report, tape_record

DEFAULT_BUILD_DIRECTORY = Path(__file__).resolve().parents[1] / "pascal" / "catalogue" / "build"

_PROGRAM_NAME = "albums2mzf"
_ALBUMS_ENCODING = "utf-8"
_MZF_SUFFIX = ".mzf"
_TAPE_NAME_CHARACTERS = "A-Z0-9"
_SUCCESS = 0
_FAILURE = 1


class _BuildError(Exception):
    pass


def main(arguments: list[str], build_directory: Path = DEFAULT_BUILD_DIRECTORY) -> int:
    options = _parse_arguments(arguments)
    try:
        report = _run(options, build_directory)
    except _BuildError as error:
        print(error, file=sys.stderr)
        return _FAILURE
    except (OSError, ValueError) as error:
        print(f"{_PROGRAM_NAME}: {error}", file=sys.stderr)
        return _FAILURE
    for line in report:
        print(line)
    return _SUCCESS


def _parse_arguments(arguments: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog=_PROGRAM_NAME, description=__doc__.splitlines()[0])
    parser.add_argument("albums", type=Path, help="albums file")
    parser.add_argument("--check", action="store_true", help="check and report only; write no tape")
    parser.add_argument("--name", help="tape name (default: the catalogue's DEFAULTTAPENAME)")
    parser.add_argument("--copy-to", type=Path, help="also copy the .mzf into this existing directory")
    return parser.parse_args(arguments)


def _run(options: argparse.Namespace, build_directory: Path) -> list[str]:
    limits = read_limits()
    name = options.name if options.name is not None else limits.default_tape_name
    _check_tape_name(name, limits)
    if options.copy_to is not None and not options.copy_to.is_dir():
        raise ValueError(f"--copy-to directory {options.copy_to} does not exist")
    albums = _read_albums(options.albums, limits)
    report = space_report(albums, limits)
    if options.check:
        return report
    output = build_directory / (name + _MZF_SUFFIX)
    build_directory.mkdir(parents=True, exist_ok=True)
    output.write_bytes(tape_record(albums, limits, name))
    if options.copy_to is not None:
        shutil.copyfile(output, options.copy_to / output.name)
    return report + [f"wrote {output}"]


def _check_tape_name(name: str, limits: Limits) -> None:
    if not name:
        raise ValueError("the tape name is empty")
    if len(name) > limits.tape_name_length:
        raise ValueError(f"tape name {name!r} is longer than {limits.tape_name_length} characters")
    if not re.fullmatch(f"[{_TAPE_NAME_CHARACTERS}]+", name):
        raise ValueError(f"tape name {name!r} may hold only uppercase letters and digits")


def _read_albums(path: Path, limits: Limits) -> list[Album]:
    try:
        albums = parse(path.read_text(encoding=_ALBUMS_ENCODING))
    except AlbumFileError as error:
        raise _BuildError(f"{path}:{error.line}: {error.problem}") from None
    except UnicodeDecodeError as error:
        raise _BuildError(f"{path}: not UTF-8 text ({error.reason} at byte {error.start})") from None
    problems = check(albums, limits)
    if problems:
        raise _BuildError("\n".join(_describe(path, problem) for problem in problems))
    return albums


def _describe(path: Path, problem: Problem) -> str:
    if problem.line is None:
        return f"{path}: {problem.text}"
    return f"{path}:{problem.line}: album {problem.album_number} ({problem.album_name}): {problem.text}"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
