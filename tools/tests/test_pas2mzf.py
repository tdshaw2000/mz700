import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from tools.hisoft_text import encode_text
from tools.pas2mzf import main

SUCCESS = 0
FAILURE = 1
HEADER_SIZE = 128
TYPE_OFFSET = 0
NAME_FIELD = slice(1, 18)
LOAD_ADDRESS_FIELD = slice(20, 22)
EXEC_ADDRESS_FIELD = slice(22, 24)
HISOFT_TEXT_TYPE = 0xB0
HISOFT_TEXT_LOAD_ADDRESS = 0x62B0
HISOFT_TEXT_EXEC_ADDRESS = 0x1200
NAME_TERMINATOR = b"\x0d"

SOURCE = "PROGRAM HELLO;\nBEGIN\nEND.\n"


class Pas2MzfTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "hello.pas"
        self.source.write_text(SOURCE)
        self.output = self.root / "build" / "HELLO.mzf"

    def run_main(self, *arguments):
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors), contextlib.redirect_stdout(io.StringIO()):
            status = main([str(argument) for argument in arguments])
        return status, errors.getvalue()

    def test_writes_mzf_to_build_directory_beside_source(self):
        status, _ = self.run_main(self.source)
        self.assertEqual(status, SUCCESS)
        self.assertTrue(self.output.exists())

    def test_record_is_4t_text_named_after_source_in_uppercase(self):
        self.run_main(self.source)
        self.assertTrue(self.output.exists())
        record = self.output.read_bytes()
        self.assertEqual(record[TYPE_OFFSET], HISOFT_TEXT_TYPE)
        self.assertTrue(record[NAME_FIELD].startswith(b"HELLO" + NAME_TERMINATOR))
        self.assertEqual(record[LOAD_ADDRESS_FIELD], HISOFT_TEXT_LOAD_ADDRESS.to_bytes(2, "little"))
        self.assertEqual(record[EXEC_ADDRESS_FIELD], HISOFT_TEXT_EXEC_ADDRESS.to_bytes(2, "little"))
        self.assertEqual(record[HEADER_SIZE:], encode_text(SOURCE))

    def test_copy_to_puts_identical_file_in_directory(self):
        destination = self.root / "emulator"
        destination.mkdir()
        status, _ = self.run_main(self.source, "--copy-to", destination)
        self.assertEqual(status, SUCCESS)
        copy = destination / "HELLO.mzf"
        self.assertTrue(copy.exists())
        self.assertTrue(self.output.exists())
        self.assertEqual(copy.read_bytes(), self.output.read_bytes())

    def test_copy_to_missing_directory_fails_without_writing(self):
        destination = self.root / "missing"
        status, errors = self.run_main(self.source, "--copy-to", destination)
        self.assertEqual(status, FAILURE)
        self.assertIn(str(destination), errors)
        self.assertFalse(self.output.exists())

    def test_source_error_reports_file_and_line_without_writing(self):
        self.source.write_text("PROGRAM HELLO;\n{COMMENT}\n")
        status, errors = self.run_main(self.source)
        self.assertEqual(status, FAILURE)
        self.assertIn("hello.pas: line 2: ", errors)
        self.assertFalse(self.output.exists())

    def test_name_too_long_for_tape_fails(self):
        source = self.root / "averyveryverylongname.pas"
        source.write_text(SOURCE)
        status, errors = self.run_main(source)
        self.assertEqual(status, FAILURE)
        self.assertIn("AVERYVERYVERYLONGNAME", errors)

    def test_missing_source_fails(self):
        status, errors = self.run_main(self.root / "absent.pas")
        self.assertEqual(status, FAILURE)
        self.assertIn("absent.pas", errors)


if __name__ == "__main__":
    unittest.main()
