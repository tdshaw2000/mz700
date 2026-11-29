"""The catalogue's limits, the checks an albums file must pass, and the tape image its R command loads.

The limits are read from catalogue.pas's CONST block, so they follow the program. The layout
relies on the first five globals keeping their declaration order (TEXTPOOL, POOLUSED,
ALBUMSTART, ALBUMYEAR, ALBUMCOUNT): see "Tape layout" in pascal/catalogue/catalogue.md.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from tools.album_file import Album, Field
from tools.mzf import build_record

CATALOGUE_SOURCE = Path(__file__).resolve().parents[1] / "pascal" / "catalogue" / "catalogue.pas"

_CATALOGUE_TAPE_TYPE = 0xB0
_CATALOGUE_TAPE_EXEC_ADDRESS = 0x1200
_ADDRESS_SPACE_END = 0x10000
_WORD_SIZE = 2
_LENGTH_BYTE_SIZE = 1
_TRACK_COUNT_SIZE = 1
_FIRST_POOL_POSITION = 1
_FIRST_ALBUM_NUMBER = 1
_TEXT_ENCODING = "ascii"
_DIGITS = "0123456789"

_CONST_BLOCK_START = re.compile(r"^\s*CONST\s*$")
_CONST_BLOCK_END = re.compile(r"^\s*TYPE\s*$")
_INTEGER_CONSTANT = re.compile(r"^\s*([A-Z][A-Z0-9]*)=(\d+);\s*$")
_STRING_CONSTANT = re.compile(r"^\s*([A-Z][A-Z0-9]*)='([^']*)';\s*$")
_CHR_CONSTANT = re.compile(r"^\s*([A-Z][A-Z0-9]*)=CHR\((\d+)\);\s*$")

_INTEGER_LIMITS = {
    "max_albums": "MAXALBUMS",
    "max_tracks": "MAXTRACKS",
    "title_length": "TITLELENGTH",
    "pool_size": "POOLSIZE",
    "year_digits": "YEARDIGITS",
    "tape_name_length": "TAPENAMELENGTH",
}
_TEXT_LIMITS = {
    "first_printable": "FIRSTPRINTABLE",
    "last_printable": "LASTPRINTABLE",
    "default_tape_name": "DEFAULTTAPENAME",
}


@dataclass(frozen=True)
class Limits:
    max_albums: int
    max_tracks: int
    title_length: int
    pool_size: int
    year_digits: int
    first_printable: str
    last_printable: str
    tape_name_length: int
    default_tape_name: str


@dataclass(frozen=True)
class Problem:
    """One way an albums file breaks the catalogue's limits. line and album are None for the whole file."""

    line: int | None
    album_number: int | None
    album_name: str | None
    text: str


class LimitsError(ValueError):
    pass


def read_limits(source: Path = CATALOGUE_SOURCE) -> Limits:
    """Read the limits from the CONST block of the catalogue's source."""
    constants = _read_constants(source.read_text(encoding=_TEXT_ENCODING))
    values: dict[str, int | str] = {}
    for field, constant in _INTEGER_LIMITS.items():
        values[field] = _constant(constants, constant, int, source)
    for field, constant in _TEXT_LIMITS.items():
        values[field] = _constant(constants, constant, str, source)
    return Limits(**values)


def _read_constants(text: str) -> dict[str, int | str]:
    constants: dict[str, int | str] = {}
    inside = False
    for line in text.splitlines():
        if _CONST_BLOCK_START.match(line):
            inside = True
        elif _CONST_BLOCK_END.match(line):
            inside = False
        elif inside:
            constants.update(_parse_constant(line))
    return constants


def _parse_constant(line: str) -> dict[str, int | str]:
    if match := _INTEGER_CONSTANT.match(line):
        return {match[1]: int(match[2])}
    if match := _STRING_CONSTANT.match(line):
        return {match[1]: match[2]}
    if match := _CHR_CONSTANT.match(line):
        return {match[1]: chr(int(match[2]))}
    return {}


def _constant(constants: dict[str, int | str], name: str, kind: type, source: Path) -> int | str:
    if name not in constants:
        raise LimitsError(f"{source}: constant {name} not found in the CONST block")
    value = constants[name]
    if not isinstance(value, kind):
        raise LimitsError(f"{source}: constant {name} is not {'an integer' if kind is int else 'text'}")
    return value


def album_size(album: Album) -> int:
    """Bytes the album takes in the pool: its track count, plus each text field's length byte and characters."""
    texts = (album.name, album.artist, *album.tracks)
    return _TRACK_COUNT_SIZE + sum(_LENGTH_BYTE_SIZE + len(text.value) for text in texts)


def check(albums: list[Album], limits: Limits) -> list[Problem]:
    """Return every way the albums break the limits, in file order. An empty list means they all fit."""
    if not albums:
        return [Problem(None, None, None, "the file has no albums")]
    problems: list[Problem] = []
    pool_used = 0
    overflowed = False
    for number, album in enumerate(albums, _FIRST_ALBUM_NUMBER):
        if number == limits.max_albums + 1:
            problems.append(_problem(album, number, album.line, f"too many albums; the limit is {limits.max_albums}"))
        if len(album.tracks) > limits.max_tracks:
            text = f"{len(album.tracks)} tracks; the limit is {limits.max_tracks}"
            problems.append(_problem(album, number, album.line, text))
        size = album_size(album)
        free = limits.pool_size - pool_used
        if size > free and not overflowed:
            overflowed = True
            problems.append(_problem(album, number, album.line, _overflow_text(size, free, number, limits)))
        pool_used += size
        problems.extend(_field_problems(album, number, limits))
    return problems


def _problem(album: Album, number: int, line: int, text: str) -> Problem:
    return Problem(line, number, album.name.value, text)


def _overflow_text(size: int, free: int, number: int, limits: Limits) -> str:
    fitting = "no albums fit" if number == _FIRST_ALBUM_NUMBER else f"albums 1 to {number - 1} fit"
    return f"needs {size} bytes but only {free} of the {limits.pool_size}-byte pool are free; {fitting}"


def _field_problems(album: Album, number: int, limits: Limits) -> list[Problem]:
    problems = []
    year_text = _year_problem(album.year, limits)
    if year_text is not None:
        problems.append(_problem(album, number, album.year.line, year_text))
    labelled = [("NAME", album.name), ("ARTIST", album.artist)]
    labelled += [(f"TRACK {position}", track) for position, track in enumerate(album.tracks, 1)]
    for label, field in labelled:
        text = _text_problem(label, field, limits)
        if text is not None:
            problems.append(_problem(album, number, field.line, text))
    return sorted(problems, key=lambda found: found.line)


def _year_problem(year: Field, limits: Limits) -> str | None:
    if len(year.value) == limits.year_digits and all(digit in _DIGITS for digit in year.value):
        return None
    return f"YEAR {year.value!r} must be exactly {limits.year_digits} digits"


def _text_problem(label: str, field: Field, limits: Limits) -> str | None:
    if not field.value:
        return f"{label} is empty"
    if len(field.value) > limits.title_length:
        return f"{label} is {len(field.value)} characters; the limit is {limits.title_length}"
    for character in field.value:
        if not limits.first_printable <= character <= limits.last_printable:
            return (
                f"{label} has the character {character!r} (code {ord(character)}), outside the allowed range "
                f"{ord(limits.first_printable)} to {ord(limits.last_printable)}"
            )
    return None


def space_report(albums: list[Album], limits: Limits) -> list[str]:
    """Return the four report lines for albums that have passed check()."""
    last = albums[-1]
    count = len(albums)
    pool_used = sum(album_size(album) for album in albums)
    free = limits.pool_size - pool_used
    average = pool_used // count
    forecast = min(free // average, limits.max_albums - count)
    return [
        f"last album: {count} {last.name.value}, {album_size(last)} bytes",
        f"albums: {count} of {limits.max_albums}",
        f"pool: {pool_used} of {limits.pool_size} bytes used, {free} free",
        f"forecast: room for about {forecast} more albums (average {average} bytes)",
    ]


def load_address(limits: Limits) -> int:
    """ALBUMCOUNT's address: globals go down from FFFF in order, so pool, POOLUSED, starts, years, then the count."""
    album_array_size = _WORD_SIZE * limits.max_albums
    return _ADDRESS_SPACE_END - limits.pool_size - _WORD_SIZE - album_array_size - album_array_size - _WORD_SIZE


def body(albums: list[Album], limits: Limits) -> bytes:
    """The block W saves: count, years, starts, pool bytes used, then the used pool. Unused slots are zero."""
    pool = bytearray()
    starts = []
    for album in albums:
        starts.append(len(pool) + _FIRST_POOL_POSITION)
        pool += _album_bytes(album)
    years = [int(album.year.value) for album in albums]
    return (
        _word(len(albums))
        + _word_array(years, limits.max_albums)
        + _word_array(starts, limits.max_albums)
        + _word(len(pool))
        + bytes(pool)
    )


def _album_bytes(album: Album) -> bytes:
    return (
        _text_bytes(album.name)
        + _text_bytes(album.artist)
        + bytes([len(album.tracks)])
        + b"".join(_text_bytes(track) for track in album.tracks)
    )


def _text_bytes(field: Field) -> bytes:
    return bytes([len(field.value)]) + field.value.encode(_TEXT_ENCODING)


def _word_array(values: list[int], slots: int) -> bytes:
    return b"".join(_word(value) for value in values) + bytes(_WORD_SIZE * (slots - len(values)))


def _word(value: int) -> bytes:
    return value.to_bytes(_WORD_SIZE, "little")


def tape_record(albums: list[Album], limits: Limits, name: str) -> bytes:
    """The MZF record (header and body) for albums that have passed check()."""
    return build_record(
        file_type=_CATALOGUE_TAPE_TYPE,
        name=name,
        load_address=load_address(limits),
        exec_address=_CATALOGUE_TAPE_EXEC_ADDRESS,
        body=body(albums, limits),
    )
