import unittest

from tools.album_file import AlbumFileError, parse

FULL_ALBUM = """\
NAME ABBEY ROAD
ARTIST THE BEATLES
YEAR 1969
SOURCE https://musicbrainz.org/release-group/9162580e-5df4-32de-80cc-f45a8d8a9b1d
TRACK COME TOGETHER
TRACK SOMETHING
"""

SECOND_ALBUM = """\
NAME THE DARK SIDE OF THE MOON
ARTIST PINK FLOYD
YEAR 1973
"""


class ParseAlbumTest(unittest.TestCase):
    def only_album(self, text):
        albums = parse(text)
        self.assertEqual(len(albums), 1)
        return albums[0]

    def test_one_album_with_every_key(self):
        album = self.only_album(FULL_ALBUM)
        self.assertEqual(album.name.value, "ABBEY ROAD")
        self.assertEqual(album.artist.value, "THE BEATLES")
        self.assertEqual(album.year.value, "1969")
        self.assertEqual([track.value for track in album.tracks], ["COME TOGETHER", "SOMETHING"])

    def test_field_line_numbers(self):
        album = self.only_album(FULL_ALBUM)
        self.assertEqual(album.name.line, 1)
        self.assertEqual(album.artist.line, 2)
        self.assertEqual(album.year.line, 3)
        self.assertEqual([track.line for track in album.tracks], [5, 6])

    def test_album_carries_its_name_line(self):
        albums = parse("# header\n\n" + FULL_ALBUM + "\n" + SECOND_ALBUM)
        self.assertEqual([album.line for album in albums], [3, 10])

    def test_blocks_separated_by_one_blank_line(self):
        albums = parse(FULL_ALBUM + "\n" + SECOND_ALBUM)
        self.assertEqual([album.name.value for album in albums], ["ABBEY ROAD", "THE DARK SIDE OF THE MOON"])

    def test_blocks_separated_by_several_blank_lines(self):
        albums = parse(FULL_ALBUM + "\n\n\n" + SECOND_ALBUM)
        self.assertEqual(len(albums), 2)

    def test_blocks_separated_by_a_line_of_spaces(self):
        albums = parse(FULL_ALBUM + "    \n" + SECOND_ALBUM)
        self.assertEqual(len(albums), 2)

    def test_comment_lines_between_keys_are_ignored(self):
        text = "# top\nNAME SGT PEPPER\n# was: Sgt. Pepper's Lonely Hearts Club Band\nARTIST THE BEATLES\nYEAR 1967\n"
        album = self.only_album(text)
        self.assertEqual(album.name.value, "SGT PEPPER")
        self.assertEqual(album.artist.value, "THE BEATLES")

    def test_comment_line_does_not_separate_blocks(self):
        text = "NAME A\nARTIST B\n# note\nYEAR 1970\n"
        album = self.only_album(text)
        self.assertEqual(album.year.value, "1970")

    def test_comment_lines_between_albums_are_ignored(self):
        albums = parse(FULL_ALBUM + "\n# next\n\n" + SECOND_ALBUM + "# end\n")
        self.assertEqual(len(albums), 2)

    def test_source_is_optional(self):
        album = self.only_album(SECOND_ALBUM)
        self.assertEqual(album.name.value, "THE DARK SIDE OF THE MOON")
        self.assertEqual(album.tracks, ())

    def test_source_may_come_without_tracks(self):
        album = self.only_album(SECOND_ALBUM + "SOURCE anything at all\n")
        self.assertEqual(album.tracks, ())

    def test_tracks_kept_in_order(self):
        text = SECOND_ALBUM + "TRACK SPEAK TO ME\nTRACK BREATHE\nTRACK ON THE RUN\n"
        album = self.only_album(text)
        self.assertEqual([track.value for track in album.tracks], ["SPEAK TO ME", "BREATHE", "ON THE RUN"])

    def test_several_spaces_between_key_and_value(self):
        album = self.only_album("NAME    ABBEY ROAD\nARTIST  THE BEATLES\nYEAR 1969\n")
        self.assertEqual(album.name.value, "ABBEY ROAD")
        self.assertEqual(album.artist.value, "THE BEATLES")

    def test_trailing_spaces_dropped(self):
        album = self.only_album("NAME ABBEY ROAD   \nARTIST THE BEATLES \nYEAR 1969  \n")
        self.assertEqual(album.name.value, "ABBEY ROAD")
        self.assertEqual(album.year.value, "1969")

    def test_inner_spaces_kept(self):
        album = self.only_album("NAME A  B\nARTIST C\nYEAR 1969\n")
        self.assertEqual(album.name.value, "A  B")

    def test_hash_inside_a_value_is_kept(self):
        album = self.only_album("NAME NUMBER #9\nARTIST C\nYEAR 1969\n")
        self.assertEqual(album.name.value, "NUMBER #9")

    def test_bare_track_is_an_empty_value(self):
        album = self.only_album(SECOND_ALBUM + "TRACK\n")
        self.assertEqual([track.value for track in album.tracks], [""])

    def test_bare_track_with_trailing_spaces_is_an_empty_value(self):
        album = self.only_album(SECOND_ALBUM + "TRACK   \n")
        self.assertEqual([track.value for track in album.tracks], [""])

    def test_only_comments_and_blank_lines_give_no_albums(self):
        self.assertEqual(parse("# nothing\n\n   \n# here\n"), [])


class ParseErrorTest(unittest.TestCase):
    def assert_error(self, text, line, *phrases):
        with self.assertRaises(AlbumFileError) as raised:
            parse(text)
        self.assertEqual(raised.exception.line, line)
        for phrase in phrases:
            self.assertIn(phrase, raised.exception.problem)

    def test_year_before_artist(self):
        self.assert_error("NAME A\nYEAR 1969\nARTIST B\n", 2, "YEAR", "ARTIST")

    def test_track_before_source(self):
        self.assert_error("NAME A\nARTIST B\nYEAR 1969\nTRACK C\nSOURCE D\n", 5, "SOURCE")

    def test_artist_before_name(self):
        self.assert_error("ARTIST B\nNAME A\nYEAR 1969\n", 1, "ARTIST", "NAME")

    def test_unknown_key(self):
        self.assert_error("NAME A\nARTIST B\nLABEL EMI\nYEAR 1969\n", 3, "unknown key", "LABEL")

    def test_lowercase_key_is_unknown(self):
        self.assert_error("name A\nARTIST B\nYEAR 1969\n", 1, "unknown key", "name")

    def test_key_without_space_before_value_is_unknown(self):
        self.assert_error("NAMEA\nARTIST B\nYEAR 1969\n", 1, "unknown key", "NAMEA")

    def test_duplicate_artist(self):
        self.assert_error("NAME A\nARTIST B\nARTIST C\nYEAR 1969\n", 3, "duplicate", "ARTIST")

    def test_duplicate_source(self):
        self.assert_error("NAME A\nARTIST B\nYEAR 1969\nSOURCE X\nSOURCE Y\n", 5, "duplicate", "SOURCE")

    def test_two_albums_without_a_blank_line(self):
        self.assert_error(FULL_ALBUM + SECOND_ALBUM, 7, "NAME")

    def test_missing_year_names_the_name_line(self):
        self.assert_error("# c\nNAME A\nARTIST B\nTRACK C\n", 2, "YEAR", "missing")

    def test_missing_year_at_end_of_block(self):
        self.assert_error("NAME A\nARTIST B\n\n" + SECOND_ALBUM, 1, "YEAR", "missing")

    def test_missing_artist(self):
        self.assert_error("NAME A\nYEAR 1969\n", 1, "ARTIST", "missing")

    def test_missing_name_names_the_first_line_of_the_block(self):
        self.assert_error(FULL_ALBUM + "\n# c\nARTIST B\nYEAR 1969\n", 9, "NAME", "missing")

    def test_error_in_second_album_names_its_line(self):
        self.assert_error(FULL_ALBUM + "\n" + "NAME X\nARTIST Y\nGENRE ROCK\nYEAR 1970\n", 10, "GENRE")


if __name__ == "__main__":
    unittest.main()
