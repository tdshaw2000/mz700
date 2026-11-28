import unittest

from tools.mzf import build_record
from tools.tests.tape_fixture import read_mzf_record

# MZF header layout (Sharp MZ tape format)
HEADER_SIZE = 128
TYPE_OFFSET = 0
NAME_FIELD = slice(1, 18)
SIZE_FIELD = slice(18, 20)
LOAD_ADDRESS_FIELD = slice(20, 22)
EXEC_ADDRESS_FIELD = slice(22, 24)
COMMENT_FIELD = slice(24, 128)
NAME_TERMINATOR = b"\x0d"
MAX_NAME_LENGTH = 16
MAX_BODY_SIZE = 0xFFFF

HISOFT_TEXT_TYPE = 0xB0
HISOFT_TEXT_LOAD_ADDRESS = 0x62B0
HISOFT_TEXT_EXEC_ADDRESS = 0x1200
SAMPLE_BODY = b"\x01\x02\x03"


def build_sample(name="HELLO", body=SAMPLE_BODY):
    return build_record(
        file_type=HISOFT_TEXT_TYPE,
        name=name,
        load_address=HISOFT_TEXT_LOAD_ADDRESS,
        exec_address=HISOFT_TEXT_EXEC_ADDRESS,
        body=body,
    )


class BuildRecordTest(unittest.TestCase):
    def test_header_is_followed_by_body(self):
        record = build_sample()
        self.assertEqual(len(record), HEADER_SIZE + len(SAMPLE_BODY))
        self.assertEqual(record[HEADER_SIZE:], SAMPLE_BODY)

    def test_type_byte(self):
        self.assertEqual(build_sample()[TYPE_OFFSET], HISOFT_TEXT_TYPE)

    def test_name_is_terminated_and_padded_with_carriage_returns(self):
        expected = b"HELLO" + NAME_TERMINATOR * 12
        self.assertEqual(build_sample()[NAME_FIELD], expected)

    def test_name_of_maximum_length_still_has_terminator(self):
        name = "A" * MAX_NAME_LENGTH
        self.assertEqual(build_sample(name=name)[NAME_FIELD], name.encode("ascii") + NAME_TERMINATOR)

    def test_size_and_addresses_are_little_endian(self):
        record = build_sample()
        self.assertEqual(record[SIZE_FIELD], len(SAMPLE_BODY).to_bytes(2, "little"))
        self.assertEqual(record[LOAD_ADDRESS_FIELD], HISOFT_TEXT_LOAD_ADDRESS.to_bytes(2, "little"))
        self.assertEqual(record[EXEC_ADDRESS_FIELD], HISOFT_TEXT_EXEC_ADDRESS.to_bytes(2, "little"))

    def test_comment_is_zero_filled(self):
        self.assertEqual(build_sample()[COMMENT_FIELD], bytes(COMMENT_FIELD.stop - COMMENT_FIELD.start))

    def test_rejects_name_longer_than_maximum(self):
        with self.assertRaises(ValueError):
            build_sample(name="A" * (MAX_NAME_LENGTH + 1))

    def test_rejects_non_ascii_name(self):
        with self.assertRaises(ValueError):
            build_sample(name="HÉLLO")

    def test_rejects_body_larger_than_size_field(self):
        with self.assertRaises(ValueError):
            build_sample(body=bytes(MAX_BODY_SIZE + 1))


class ReferenceSaveTest(unittest.TestCase):
    """Header fields must match a real 4T save of the same body."""

    def test_matches_hello_reference(self):
        reference_header, reference_body = read_mzf_record("hello_world_001.tmz")
        record = build_sample(name="HELLO", body=reference_body)
        header = record[:HEADER_SIZE]
        self.assertEqual(header[TYPE_OFFSET], reference_header[TYPE_OFFSET])
        reference_name = reference_header[NAME_FIELD]
        name_length = reference_name.index(NAME_TERMINATOR) + 1
        self.assertEqual(header[NAME_FIELD][:name_length], reference_name[:name_length])
        self.assertEqual(header[SIZE_FIELD], reference_header[SIZE_FIELD])
        self.assertEqual(header[LOAD_ADDRESS_FIELD], reference_header[LOAD_ADDRESS_FIELD])
        self.assertEqual(header[EXEC_ADDRESS_FIELD], reference_header[EXEC_ADDRESS_FIELD])
        self.assertEqual(record[HEADER_SIZE:], reference_body)


if __name__ == "__main__":
    unittest.main()
