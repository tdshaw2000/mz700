import unittest

from tools.hisoft_text import encode_text
from tools.tests.tape_fixture import read_mzf_record

END_OF_TEXT = b"\x00\x00"
LINE_END = b"\x0d"
MAX_LINE_LENGTH = 80
MAX_LINE_NUMBER = 32767

HELLO_SOURCE = """\
PROGRAM HELLO;
BEGIN
WRITELN('HELLO, WORLD!')
END.
"""

# The WORDS reference as 4T received it: the paster dropped the braces from {BEGIN}.
WORDS_SOURCE = """\
AND
ARRAY
BEGIN
CASE
CONST
DIV
DO
DOWNTO
ELSE
END
FORWARD
FUNCTION
GOTO
IF
IN
LABEL
MOD
NIL
NOT
OF
OR
PACKED
PROCEDURE
PROGRAM
RECORD
REPEAT
SET
THEN
TO
TYPE
UNTIL
VAR
WHILE
WITH
 X
   X
ENDX
TOP
DONE
'BEGIN'
(*BEGIN*)
BEGIN
A:=B DIV C;END
begin
"""

FOR_SOURCE = """\
FOR
END1
"""


def line_record(number, leading_spaces, text):
    return number.to_bytes(2, "little") + bytes([leading_spaces]) + text + LINE_END


class ReferenceSaveTest(unittest.TestCase):
    """Bodies must match real 4T saves byte for byte."""

    def test_hello(self):
        _, reference_body = read_mzf_record("hello_world_001.tmz")
        self.assertEqual(encode_text(HELLO_SOURCE, first_line=100, step=5), reference_body)

    def test_all_reserved_words_and_tokenising_rules(self):
        _, reference_body = read_mzf_record("words.tmz")
        self.assertEqual(encode_text(WORDS_SOURCE), reference_body)

    def test_for_and_identifier_with_digit(self):
        _, reference_body = read_mzf_record("for.tmz")
        self.assertEqual(encode_text(FOR_SOURCE), reference_body)


class EncodeTextTest(unittest.TestCase):
    def test_empty_source_is_just_end_of_text(self):
        self.assertEqual(encode_text(""), END_OF_TEXT)

    def test_default_numbering_is_ten_in_steps_of_ten(self):
        expected = line_record(10, 0, b"A") + line_record(20, 0, b"B") + END_OF_TEXT
        self.assertEqual(encode_text("A\nB\n"), expected)

    def test_windows_line_endings(self):
        self.assertEqual(encode_text("A\r\nB\r\n"), encode_text("A\nB\n"))

    def test_last_line_without_newline(self):
        self.assertEqual(encode_text("A\nB"), encode_text("A\nB\n"))

    def test_blank_line_is_kept(self):
        expected = line_record(10, 0, b"A") + line_record(20, 0, b"") + line_record(30, 0, b"B") + END_OF_TEXT
        self.assertEqual(encode_text("A\n\nB\n"), expected)

    def test_token_inside_indented_line(self):
        expected = line_record(10, 2, b"\x90;") + END_OF_TEXT
        self.assertEqual(encode_text("  END;\n"), expected)


class RejectionTest(unittest.TestCase):
    def assert_rejected_on_line(self, source, line_number):
        with self.assertRaisesRegex(ValueError, rf"^line {line_number}: "):
            encode_text(source)

    def test_rejects_tab(self):
        self.assert_rejected_on_line("A\n\tB\n", 2)

    def test_rejects_opening_brace(self):
        self.assert_rejected_on_line("{X\n", 1)

    def test_rejects_closing_brace(self):
        self.assert_rejected_on_line("A\nX}\n", 2)

    def test_rejects_non_ascii(self):
        self.assert_rejected_on_line("A\nB\nWRITELN('£')\n", 3)

    def test_accepts_line_of_maximum_length(self):
        encode_text("A" * MAX_LINE_LENGTH)

    def test_rejects_line_longer_than_editor_buffer(self):
        self.assert_rejected_on_line("A\n" + "A" * (MAX_LINE_LENGTH + 1), 2)

    def test_rejects_numbering_beyond_maximum_line_number(self):
        with self.assertRaisesRegex(ValueError, r"^line 2: "):
            encode_text("A\nB\n", first_line=MAX_LINE_NUMBER, step=1)


if __name__ == "__main__":
    unittest.main()
