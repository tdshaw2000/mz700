import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from tools.album_file import parse
from tools.albums2mzf import main
from tools.catalogue_tape import read_limits, tape_record

SUCCESS = 0
FAILURE = 1
REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
ALBUMS_DIRECTORY = REPOSITORY_ROOT / "pascal" / "catalogue" / "albums"
SAMPLE_FILE = ALBUMS_DIRECTORY / "sample.albums"
CHARSET_FILE = ALBUMS_DIRECTORY / "charset.albums"
DEFAULT_OUTPUT_NAME = "MUSICCAT.mzf"
SAMPLE_REPORT = (
    "last album: 2 THE DARK SIDE OF THE MOON, 38 bytes\n"
    "albums: 2 of 200\n"
    "pool: 86 of 14500 bytes used, 14414 free\n"
    "forecast: room for about 198 more albums (average 43 bytes)\n"
)


class Albums2MzfTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.build = self.root / "build"

    def run_main(self, *arguments):
        output, errors = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            status = main([str(argument) for argument in arguments], build_directory=self.build)
        return status, output.getvalue(), errors.getvalue()

    def write_albums(self, text, name="test.albums"):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def written_files(self):
        return sorted(self.build.iterdir()) if self.build.exists() else []

    def output_bytes(self, name=DEFAULT_OUTPUT_NAME):
        output = self.build / name
        self.assertTrue(output.exists(), f"{output} was not written")
        return output.read_bytes()

    def sample_record(self, name="MUSICCAT"):
        return tape_record(parse(SAMPLE_FILE.read_text(encoding="utf-8")), read_limits(), name)

    def test_check_prints_the_report_and_writes_nothing(self):
        status, output, errors = self.run_main(SAMPLE_FILE, "--check")
        self.assertEqual(status, SUCCESS, errors)
        self.assertEqual(output, SAMPLE_REPORT)
        self.assertEqual(self.written_files(), [])

    def test_comment_line_has_no_effect_on_the_report(self):
        text = SAMPLE_FILE.read_text(encoding="utf-8").replace(
            "ARTIST THE BEATLES", "# was: Sgt. Pepper's Lonely Hearts Club Band\nARTIST THE BEATLES"
        )
        status, output, errors = self.run_main(self.write_albums(text), "--check")
        self.assertEqual(status, SUCCESS, errors)
        self.assertEqual(output, SAMPLE_REPORT)

    def test_build_writes_the_record_under_the_default_name(self):
        status, output, errors = self.run_main(SAMPLE_FILE)
        self.assertEqual(status, SUCCESS, errors)
        self.assertEqual(self.written_files(), [self.build / DEFAULT_OUTPUT_NAME])
        self.assertEqual(self.output_bytes(), self.sample_record())

    def test_build_prints_the_report_and_the_output(self):
        status, output, errors = self.run_main(SAMPLE_FILE)
        self.assertEqual(status, SUCCESS, errors)
        self.assertIn(SAMPLE_REPORT, output)
        self.assertIn(str(self.build / DEFAULT_OUTPUT_NAME), output)

    def test_build_with_a_name(self):
        status, _, errors = self.run_main(SAMPLE_FILE, "--name", "ROCK")
        self.assertEqual(status, SUCCESS, errors)
        self.assertEqual(self.written_files(), [self.build / "ROCK.mzf"])
        self.assertEqual(self.output_bytes("ROCK.mzf"), self.sample_record("ROCK"))

    def test_eight_character_name_with_digits_accepted(self):
        status, _, errors = self.run_main(SAMPLE_FILE, "--name", "ROCK2026")
        self.assertEqual(status, SUCCESS, errors)
        self.assertEqual(self.written_files(), [self.build / "ROCK2026.mzf"])

    def assert_name_rejected(self, name, *phrases):
        status, _, errors = self.run_main(SAMPLE_FILE, "--name", name)
        self.assertEqual(status, FAILURE)
        for phrase in phrases:
            self.assertIn(phrase, errors)
        self.assertEqual(self.written_files(), [])

    def test_name_longer_than_8_rejected(self):
        self.assert_name_rejected("COLLECTION", "COLLECTION", "longer than 8 characters")

    def test_lowercase_name_rejected(self):
        self.assert_name_rejected("rock", "rock", "uppercase letters and digits")

    def test_name_with_a_space_rejected(self):
        self.assert_name_rejected("MY CAT", "MY CAT", "uppercase letters and digits")

    def test_empty_name_rejected(self):
        self.assert_name_rejected("", "empty")

    def test_copy_to_copies_the_file(self):
        destination = self.root / "emulator"
        destination.mkdir()
        status, _, errors = self.run_main(SAMPLE_FILE, "--copy-to", destination)
        self.assertEqual(status, SUCCESS, errors)
        copy = destination / DEFAULT_OUTPUT_NAME
        self.assertTrue(copy.exists())
        self.assertEqual(copy.read_bytes(), self.output_bytes())

    def test_missing_copy_to_folder_writes_nothing(self):
        destination = self.root / "missing"
        status, _, errors = self.run_main(SAMPLE_FILE, "--copy-to", destination)
        self.assertEqual(status, FAILURE)
        self.assertIn(str(destination), errors)
        self.assertEqual(self.written_files(), [])

    def test_grammar_error_names_file_and_line_and_writes_nothing(self):
        path = self.write_albums("NAME A\nYEAR 1969\nARTIST B\n")
        status, _, errors = self.run_main(path)
        self.assertEqual(status, FAILURE)
        self.assertIn(f"{path}:2: ", errors)
        self.assertEqual(self.written_files(), [])

    def test_unknown_key_names_the_key(self):
        path = self.write_albums("NAME A\nARTIST B\nLABEL EMI\nYEAR 1969\n")
        status, _, errors = self.run_main(path, "--check")
        self.assertEqual(status, FAILURE)
        self.assertIn(f"{path}:3: ", errors)
        self.assertIn("LABEL", errors)

    def test_limit_errors_name_file_line_and_album(self):
        path = self.write_albums("NAME A\nARTIST B\nYEAR 1969\n\nNAME " + "X" * 33 + "\nARTIST B\nYEAR 77\n")
        status, output, errors = self.run_main(path)
        self.assertEqual(status, FAILURE)
        self.assertIn(f"{path}:5: album 2 ({'X' * 33}): NAME", errors)
        self.assertIn(f"{path}:7: album 2 ({'X' * 33}): YEAR", errors)
        self.assertLess(errors.index(f"{path}:5:"), errors.index(f"{path}:7:"))
        self.assertEqual(output, "")
        self.assertEqual(self.written_files(), [])

    def test_lowercase_track_rejected_in_check(self):
        path = self.write_albums("NAME A\nARTIST B\nYEAR 1969\nTRACK Something\n")
        status, _, errors = self.run_main(path, "--check")
        self.assertEqual(status, FAILURE)
        self.assertIn(f"{path}:4: ", errors)
        self.assertIn("outside the allowed range", errors)

    def test_file_with_no_albums_rejected(self):
        path = self.write_albums("# nothing yet\n\n")
        status, _, errors = self.run_main(path, "--check")
        self.assertEqual(status, FAILURE)
        self.assertIn(f"{path}: ", errors)
        self.assertIn("no albums", errors)

    def test_missing_albums_file_rejected(self):
        path = self.root / "absent.albums"
        status, _, errors = self.run_main(path)
        self.assertEqual(status, FAILURE)
        self.assertIn(str(path), errors)
        self.assertEqual(self.written_files(), [])

    def test_file_that_is_not_utf8_rejected(self):
        path = self.root / "latin1.albums"
        path.write_bytes("NAME BJÖRK\nARTIST B\nYEAR 1969\n".encode("latin-1"))
        status, _, errors = self.run_main(path, "--check")
        self.assertEqual(status, FAILURE)
        self.assertIn(str(path), errors)

    def test_source_lines_are_not_stored(self):
        without_source = "".join(
            line for line in SAMPLE_FILE.read_text(encoding="utf-8").splitlines(keepends=True)
            if not line.startswith("SOURCE")
        )
        self.assertNotEqual(without_source, SAMPLE_FILE.read_text(encoding="utf-8"))
        status, _, errors = self.run_main(self.write_albums(without_source))
        self.assertEqual(status, SUCCESS, errors)
        self.assertEqual(self.output_bytes(), self.sample_record())

    def test_charset_file_builds(self):
        status, _, errors = self.run_main(CHARSET_FILE, "--name", "CHARSET")
        self.assertEqual(status, SUCCESS, errors)
        self.assertEqual(self.written_files(), [self.build / "CHARSET.mzf"])

    def test_check_overwrites_nothing(self):
        self.run_main(SAMPLE_FILE)
        before = self.output_bytes()
        path = self.write_albums("NAME OTHER\nARTIST B\nYEAR 1969\n")
        status, _, errors = self.run_main(path, "--check")
        self.assertEqual(status, SUCCESS, errors)
        self.assertEqual(self.output_bytes(), before)


if __name__ == "__main__":
    unittest.main()
