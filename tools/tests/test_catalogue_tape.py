import dataclasses
import tempfile
import unittest
from pathlib import Path

from tools.album_file import parse
from tools.catalogue_tape import (
    Limits,
    LimitsError,
    body,
    check,
    load_address,
    read_limits,
    space_report,
    tape_record,
)
from tools.tests.tape_fixture import read_mzf_record

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_FILE = REPOSITORY_ROOT / "pascal" / "catalogue" / "albums" / "sample.albums"
REFERENCE_SAVE = "cat_test_002.tmz"
REFERENCE_TAPE_NAME = "MUSICCAT"

TODAY = Limits(
    max_albums=200,
    max_tracks=40,
    title_length=32,
    pool_size=14500,
    year_digits=4,
    first_printable=" ",
    last_printable="_",
    tape_name_length=8,
    default_tape_name="MUSICCAT",
)
TODAY_LOAD_ADDRESS = 0xC438

# MZF header fields
TYPE_OFFSET = 0
SIZE_FIELD = slice(18, 20)
LOAD_ADDRESS_FIELD = slice(20, 22)
EXEC_ADDRESS_FIELD = slice(22, 24)
COMMENT_FIELD = slice(24, 128)
HEADER_SIZE = 128

# Catalogue tape body layout, counted from ALBUMCOUNT (catalogue.md, "Tape layout")
WORD = 2
COUNT_FIELD = slice(0, 2)
YEARS_OFFSET = 2
STARTS_OFFSET = 402
POOL_USED_FIELD = slice(802, 804)
POOL_OFFSET = 804

LONGEST_VALUE = "X" * 32
TOO_LONG_VALUE = "X" * 33


def album_text(name="A", artist="B", year="1970", tracks=()):
    lines = [f"NAME {name}", f"ARTIST {artist}", f"YEAR {year}"] + [f"TRACK {track}" for track in tracks]
    return "\n".join(lines) + "\n"


def albums_of(*blocks):
    return parse("\n".join(blocks))


def repeated(count, **album):
    return albums_of(*[album_text(**album)] * count)


def word(value):
    return value.to_bytes(WORD, "little")


class ReadLimitsTest(unittest.TestCase):
    def write_source(self, const_lines):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        source = Path(directory.name) / "catalogue.pas"
        source.write_text("PROGRAM CATALOGUE;\nCONST\n" + "".join(f"  {line}\n" for line in const_lines) + "TYPE\n")
        return source

    ALL_CONSTANTS = [
        "MAXALBUMS=150;",
        "MAXTRACKS=30;",
        "TITLELENGTH=24;",
        "POOLSIZE=9000;",
        "YEARDIGITS=4;",
        "FIRSTPRINTABLE=CHR(33);",
        "LASTPRINTABLE='Z';",
        "TAPENAMELENGTH=8;",
        "DEFAULTTAPENAME='ALBUMS';",
    ]

    def test_reads_all_nine_from_the_real_catalogue(self):
        self.assertEqual(read_limits(), TODAY)

    def test_reads_integer_string_and_chr_forms(self):
        limits = read_limits(self.write_source(self.ALL_CONSTANTS))
        self.assertEqual(limits.max_albums, 150)
        self.assertEqual(limits.pool_size, 9000)
        self.assertEqual(limits.first_printable, "!")
        self.assertEqual(limits.last_printable, "Z")
        self.assertEqual(limits.default_tape_name, "ALBUMS")

    def test_reads_a_quoted_space(self):
        lines = [line for line in self.ALL_CONSTANTS if not line.startswith("FIRSTPRINTABLE")]
        limits = read_limits(self.write_source(lines + ["FIRSTPRINTABLE=' ';"]))
        self.assertEqual(limits.first_printable, " ")

    def test_missing_constant_is_named(self):
        lines = [line for line in self.ALL_CONSTANTS if not line.startswith("POOLSIZE")]
        with self.assertRaises(LimitsError) as raised:
            read_limits(self.write_source(lines))
        self.assertIn("POOLSIZE", str(raised.exception))

    def test_constant_outside_the_const_block_is_not_read(self):
        lines = [line for line in self.ALL_CONSTANTS if not line.startswith("MAXTRACKS")]
        source = self.write_source(lines)
        source.write_text(source.read_text() + "  MAXTRACKS=30;\n")
        with self.assertRaises(LimitsError) as raised:
            read_limits(source)
        self.assertIn("MAXTRACKS", str(raised.exception))

    def test_unreadable_file_is_named(self):
        missing = Path(tempfile.gettempdir()) / "no-such-folder-for-albums" / "catalogue.pas"
        with self.assertRaises(OSError) as raised:
            read_limits(missing)
        self.assertIn(str(missing), str(raised.exception))


class CheckTest(unittest.TestCase):
    def assert_one_problem(self, albums, line, album_number, *phrases, limits=TODAY):
        problems = check(albums, limits)
        self.assertEqual(len(problems), 1, problems)
        [problem] = problems
        self.assertEqual(problem.line, line)
        self.assertEqual(problem.album_number, album_number)
        for phrase in phrases:
            self.assertIn(phrase, problem.text)
        return problem

    def test_valid_albums_have_no_problems(self):
        self.assertEqual(check(albums_of(album_text(tracks=["C", "D"]), album_text()), TODAY), [])

    def test_value_of_32_characters_accepted(self):
        albums = albums_of(album_text(name=LONGEST_VALUE, artist=LONGEST_VALUE, tracks=[LONGEST_VALUE]))
        self.assertEqual(check(albums, TODAY), [])

    def test_name_of_33_characters_rejected(self):
        problem = self.assert_one_problem(albums_of(album_text(name=TOO_LONG_VALUE)), 1, 1, "NAME", "32")
        self.assertEqual(problem.album_name, TOO_LONG_VALUE)

    def test_artist_of_33_characters_rejected(self):
        self.assert_one_problem(albums_of(album_text(artist=TOO_LONG_VALUE)), 2, 1, "ARTIST", "32")

    def test_track_of_33_characters_rejected_at_its_line(self):
        albums = albums_of(album_text(tracks=["C", TOO_LONG_VALUE]))
        self.assert_one_problem(albums, 5, 1, "TRACK 2", "32")

    def test_empty_track_rejected_at_its_line(self):
        albums = parse(album_text(tracks=["C"]) + "TRACK\n")
        self.assert_one_problem(albums, 5, 1, "TRACK 2", "empty")

    def test_space_and_underscore_accepted(self):
        self.assertEqual(check(albums_of(album_text(name="A B_C", tracks=["!\"#$%&'()*+,-./:;<=>?@[\\]^"])), TODAY), [])

    def test_lowercase_rejected(self):
        self.assert_one_problem(albums_of(album_text(tracks=["Something"])), 4, 1, "TRACK 1", "outside the allowed range")

    def test_backquote_rejected(self):
        self.assert_one_problem(albums_of(album_text(name="A`B")), 1, 1, "NAME", "outside the allowed range")

    def test_tilde_rejected(self):
        self.assert_one_problem(albums_of(album_text(artist="A~B")), 2, 1, "ARTIST", "outside the allowed range")

    def test_accented_letter_rejected(self):
        self.assert_one_problem(albums_of(album_text(artist="BJÖRK")), 2, 1, "ARTIST", "outside the allowed range")

    def test_tab_rejected(self):
        self.assert_one_problem(albums_of(album_text(name="A\tB")), 1, 1, "NAME", "outside the allowed range")

    def test_range_follows_the_limits(self):
        narrow = dataclasses.replace(TODAY, first_printable="A")
        self.assert_one_problem(albums_of(album_text(name="A B")), 1, 1, "NAME", "outside", limits=narrow)

    def test_no_tracks_accepted(self):
        self.assertEqual(check(albums_of(album_text(tracks=())), TODAY), [])

    def test_40_tracks_accepted(self):
        self.assertEqual(check(albums_of(album_text(tracks=["T"] * 40)), TODAY), [])

    def test_41_tracks_rejected_at_the_name_line(self):
        albums = albums_of(album_text(), album_text(name="BIG", tracks=["T"] * 41))
        problem = self.assert_one_problem(albums, 5, 2, "41", "40")
        self.assertEqual(problem.album_name, "BIG")

    def test_four_digit_year_accepted(self):
        self.assertEqual(check(albums_of(album_text(year="0001")), TODAY), [])

    def test_short_year_rejected_at_its_line(self):
        self.assert_one_problem(albums_of(album_text(year="77")), 3, 1, "YEAR", "4 digits")

    def test_long_year_rejected(self):
        self.assert_one_problem(albums_of(album_text(year="19690")), 3, 1, "YEAR")

    def test_year_with_a_letter_rejected(self):
        self.assert_one_problem(albums_of(album_text(year="19A9")), 3, 1, "YEAR")

    def test_year_with_non_ascii_digits_rejected(self):
        self.assert_one_problem(albums_of(album_text(year="١٩٦٩")), 3, 1, "YEAR")

    def test_no_albums_rejected(self):
        problems = check([], TODAY)
        self.assertEqual(len(problems), 1)
        self.assertIsNone(problems[0].line)
        self.assertIsNone(problems[0].album_number)
        self.assertIn("no albums", problems[0].text)

    def test_200_albums_accepted(self):
        self.assertEqual(check(repeated(200), TODAY), [])

    def test_201_albums_rejected_at_album_201(self):
        albums = repeated(201)
        self.assertEqual(albums[0].line, 1)
        self.assert_one_problem(albums, albums[200].line, 201, "200")

    def test_202_albums_reported_once(self):
        problems = check(repeated(202), TODAY)
        self.assertEqual([problem.album_number for problem in problems], [201])

    def test_exactly_full_pool_accepted(self):
        albums = repeated(50, name=LONGEST_VALUE, artist=LONGEST_VALUE, tracks=[LONGEST_VALUE] * 6 + ["T" * 24])
        self.assertEqual(check(albums, TODAY), [])

    def test_overflow_names_the_first_album_that_does_not_fit(self):
        albums = repeated(64, name=LONGEST_VALUE, artist=LONGEST_VALUE, tracks=[LONGEST_VALUE] * 5)
        problem = self.assert_one_problem(albums, albums[62].line, 63, "232", "116", "albums 1 to 62 fit")
        self.assertEqual(problem.album_name, LONGEST_VALUE)

    def test_overflow_counts_albums_that_fail_other_checks(self):
        small_pool = dataclasses.replace(TODAY, pool_size=9)
        albums = albums_of(album_text(name="a"), album_text())
        problems = check(albums, small_pool)
        self.assertEqual([problem.album_number for problem in problems], [1, 2])
        self.assertIn("needs 5", problems[1].text)
        self.assertIn("4", problems[1].text)
        self.assertIn("albums 1 to 1 fit", problems[1].text)

    def test_overflow_at_the_first_album(self):
        tiny_pool = dataclasses.replace(TODAY, pool_size=4)
        self.assert_one_problem(albums_of(album_text()), 1, 1, "no albums fit", limits=tiny_pool)

    def test_problems_collected_in_file_order(self):
        albums = albums_of(
            album_text(name=TOO_LONG_VALUE, year="77"),
            album_text(),
            album_text(artist="lower", tracks=["T"] * 41),
        )
        problems = check(albums, TODAY)
        self.assertEqual([(problem.album_number, problem.line) for problem in problems], [(1, 1), (1, 3), (3, 9), (3, 10)])


class SpaceReportTest(unittest.TestCase):
    def report_lines(self, albums):
        report = space_report(albums, TODAY)
        self.assertEqual(len(report), 4, report)
        return report

    def test_report_for_the_sample(self):
        albums = parse(SAMPLE_FILE.read_text(encoding="utf-8"))
        self.assertEqual(
            space_report(albums, TODAY),
            [
                "last album: 2 THE DARK SIDE OF THE MOON, 38 bytes",
                "albums: 2 of 200",
                "pool: 86 of 14500 bytes used, 14414 free",
                "forecast: room for about 198 more albums (average 43 bytes)",
            ],
        )

    def test_forecast_limited_by_the_pool(self):
        albums = repeated(50, name=LONGEST_VALUE, artist=LONGEST_VALUE, tracks=[LONGEST_VALUE] * 6 + ["T" * 14])
        report = self.report_lines(albums)
        self.assertEqual(report[2], "pool: 14000 of 14500 bytes used, 500 free")
        self.assertEqual(report[3], "forecast: room for about 1 more albums (average 280 bytes)")

    def test_exactly_full_reports_nothing_free(self):
        albums = repeated(50, name=LONGEST_VALUE, artist=LONGEST_VALUE, tracks=[LONGEST_VALUE] * 6 + ["T" * 24])
        report = self.report_lines(albums)
        self.assertEqual(report[2], "pool: 14500 of 14500 bytes used, 0 free")
        self.assertEqual(report[3], "forecast: room for about 0 more albums (average 290 bytes)")

    def test_forecast_capped_by_the_album_limit(self):
        report = self.report_lines(repeated(199))
        self.assertEqual(report[3], "forecast: room for about 1 more albums (average 5 bytes)")


class LoadAddressTest(unittest.TestCase):
    def test_todays_limits_give_c438(self):
        self.assertEqual(load_address(read_limits()), TODAY_LOAD_ADDRESS)

    def test_follows_pool_size_and_album_limit(self):
        limits = dataclasses.replace(TODAY, pool_size=14000, max_albums=100)
        self.assertEqual(load_address(limits), TODAY_LOAD_ADDRESS + 500 + 400)


class PoolLayoutTest(unittest.TestCase):
    def setUp(self):
        self.albums = parse(SAMPLE_FILE.read_text(encoding="utf-8"))
        self.body = body(self.albums, TODAY)

    def test_sample_starts(self):
        self.assertEqual(self.body[STARTS_OFFSET:STARTS_OFFSET + 2 * WORD], word(1) + word(49))

    def test_pool_begins_with_the_first_name(self):
        self.assertEqual(self.body[POOL_OFFSET:POOL_OFFSET + 11], b"\x0aABBEY ROAD")

    def test_album_layout(self):
        expected = (
            b"\x0aABBEY ROAD\x0bTHE BEATLES\x02\x0dCOME TOGETHER\x09SOMETHING"
            b"\x19THE DARK SIDE OF THE MOON\x0aPINK FLOYD\x00"
        )
        self.assertEqual(self.body[POOL_OFFSET:], expected)

    def test_years_and_count(self):
        self.assertEqual(self.body[COUNT_FIELD], word(2))
        self.assertEqual(self.body[YEARS_OFFSET:YEARS_OFFSET + 2 * WORD], word(1969) + word(1973))
        self.assertEqual(self.body[POOL_USED_FIELD], word(86))


class MatchesReferenceSaveTest(unittest.TestCase):
    def setUp(self):
        self.limits = read_limits()
        albums = parse(SAMPLE_FILE.read_text(encoding="utf-8"))
        self.count = len(albums)
        self.record = tape_record(albums, self.limits, REFERENCE_TAPE_NAME)
        self.header, self.body = self.record[:HEADER_SIZE], self.record[HEADER_SIZE:]
        self.reference_header, self.reference_body = read_mzf_record(REFERENCE_SAVE)

    def used(self, data, offset):
        return data[offset:offset + self.count * WORD]

    def unused(self, data, offset):
        return data[offset + self.count * WORD:offset + self.limits.max_albums * WORD]

    def test_body_matches_except_unused_slots(self):
        self.assertEqual(len(self.body), len(self.reference_body))
        self.assertEqual(self.body[COUNT_FIELD], self.reference_body[COUNT_FIELD])
        self.assertEqual(self.used(self.body, YEARS_OFFSET), self.used(self.reference_body, YEARS_OFFSET))
        self.assertEqual(self.used(self.body, STARTS_OFFSET), self.used(self.reference_body, STARTS_OFFSET))
        self.assertEqual(self.body[POOL_USED_FIELD.start:], self.reference_body[POOL_USED_FIELD.start:])

    def test_unused_slots_are_zero(self):
        self.assertEqual(len(self.body), len(self.reference_body))
        self.assertEqual(self.unused(self.body, YEARS_OFFSET), bytes((self.limits.max_albums - self.count) * WORD))
        self.assertEqual(self.unused(self.body, STARTS_OFFSET), bytes((self.limits.max_albums - self.count) * WORD))

    def test_header_matches_except_the_name(self):
        self.assertEqual(len(self.header), HEADER_SIZE)
        self.assertEqual(self.header[TYPE_OFFSET], self.reference_header[TYPE_OFFSET])
        self.assertEqual(self.header[SIZE_FIELD], self.reference_header[SIZE_FIELD])
        self.assertEqual(self.header[LOAD_ADDRESS_FIELD], self.reference_header[LOAD_ADDRESS_FIELD])
        self.assertEqual(self.header[EXEC_ADDRESS_FIELD], self.reference_header[EXEC_ADDRESS_FIELD])

    def test_comment_area_is_zero(self):
        self.assertEqual(self.header[COMMENT_FIELD], bytes(COMMENT_FIELD.stop - COMMENT_FIELD.start))

    def test_header_names_the_tape(self):
        self.assertTrue(self.header[1:18].startswith(REFERENCE_TAPE_NAME.encode("ascii")))


if __name__ == "__main__":
    unittest.main()
