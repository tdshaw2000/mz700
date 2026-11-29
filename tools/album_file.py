"""Parse a catalogue albums file into albums.

Each album is a block of key lines, in this order: NAME, ARTIST, YEAR, an optional SOURCE,
then any number of TRACK lines. Blocks are separated by lines that are empty or only spaces.
A line starting with '#' is a comment. This module checks the grammar only; the catalogue's
limits are checked by tools.catalogue_tape.
"""

import re
from dataclasses import dataclass

_NAME = "NAME"
_ARTIST = "ARTIST"
_YEAR = "YEAR"
_SOURCE = "SOURCE"
_TRACK = "TRACK"
_KEY_ORDER = (_NAME, _ARTIST, _YEAR, _SOURCE, _TRACK)
_REQUIRED_KEYS = (_NAME, _ARTIST, _YEAR)
_REPEATABLE_KEYS = (_TRACK,)
_COMMENT_MARK = "#"
_SPACE = " "
_KEY_LINE = re.compile(rf"^({'|'.join(_KEY_ORDER)})(?: +(.*?))? *$")
_FIRST_WORD = re.compile(r"\S*")
_FIRST_LINE_NUMBER = 1


@dataclass(frozen=True)
class Field:
    value: str
    line: int


@dataclass(frozen=True)
class Album:
    name: Field
    artist: Field
    year: Field
    tracks: tuple[Field, ...]

    @property
    def line(self) -> int:
        return self.name.line


class AlbumFileError(Exception):
    def __init__(self, line: int, problem: str):
        super().__init__(f"line {line}: {problem}")
        self.line = line
        self.problem = problem


@dataclass(frozen=True)
class _Entry:
    key: str
    field: Field


def parse(text: str) -> list[Album]:
    """Return the albums in the file's text, in file order. Raise AlbumFileError at the first grammar error."""
    return [_build_album(block) for block in _blocks(text)]


def _blocks(text: str) -> list[list[_Entry]]:
    blocks: list[list[_Entry]] = []
    current: list[_Entry] = []
    for line_number, line in enumerate(text.splitlines(), _FIRST_LINE_NUMBER):
        if line.startswith(_COMMENT_MARK):
            continue
        if line.strip(_SPACE) == "":
            if current:
                blocks.append(current)
            current = []
            continue
        current.append(_entry(line, line_number))
    if current:
        blocks.append(current)
    return blocks


def _entry(line: str, line_number: int) -> _Entry:
    match = _KEY_LINE.match(line)
    if match is None:
        raise AlbumFileError(line_number, f"unknown key {_FIRST_WORD.match(line).group()}")
    key, value = match.groups()
    return _Entry(key, Field(value or "", line_number))


def _build_album(block: list[_Entry]) -> Album:
    _check_order(block)
    fields = {entry.key: entry.field for entry in block if entry.key not in _REPEATABLE_KEYS}
    tracks = tuple(entry.field for entry in block if entry.key == _TRACK)
    return Album(name=fields[_NAME], artist=fields[_ARTIST], year=fields[_YEAR], tracks=tracks)


def _check_order(block: list[_Entry]) -> None:
    block_line = block[0].field.line
    previous_rank = -1
    for position, entry in enumerate(block):
        rank = _KEY_ORDER.index(entry.key)
        if rank == previous_rank and entry.key not in _REPEATABLE_KEYS:
            raise AlbumFileError(entry.field.line, f"duplicate {entry.key}")
        if rank < previous_rank and entry.key == _NAME:
            raise AlbumFileError(entry.field.line, f"{_NAME} starts a new album, so it needs a blank line before it")
        if rank < previous_rank:
            raise AlbumFileError(entry.field.line, f"{entry.key} must come before {_KEY_ORDER[previous_rank]}")
        later_keys = {later.key for later in block[position + 1:]}
        for skipped in _KEY_ORDER[previous_rank + 1:rank]:
            if skipped not in _REQUIRED_KEYS:
                continue
            if skipped in later_keys:
                raise AlbumFileError(entry.field.line, f"{entry.key} must come after {skipped}")
            raise AlbumFileError(block_line, f"{skipped} missing")
        previous_rank = rank
    for skipped in _KEY_ORDER[previous_rank + 1:]:
        if skipped in _REQUIRED_KEYS:
            raise AlbumFileError(block_line, f"{skipped} missing")
