"""Kiểm thử chuyển đổi timecode dùng cho truy vết (provenance)."""

import unittest

from bienban.timecode import format_hms, format_hms_ms, parse_hms


class TestFormatHms(unittest.TestCase):
    def test_formats_whole_seconds_as_hh_mm_ss(self):
        self.assertEqual(format_hms(0), "00:00:00")
        self.assertEqual(format_hms(3723), "01:02:03")

    def test_floor_fractional_seconds(self):
        self.assertEqual(format_hms(59.99), "00:00:59")

    def test_rejects_negative_duration(self):
        with self.assertRaises(ValueError):
            format_hms(-1)


class TestFormatHmsMs(unittest.TestCase):
    def test_keeps_milliseconds(self):
        self.assertEqual(format_hms_ms(3723.5), "01:02:03.500")

    def test_rounds_to_nearest_millisecond(self):
        self.assertEqual(format_hms_ms(1.2346), "00:00:01.235")


class TestParseHms(unittest.TestCase):
    def test_parses_hh_mm_ss(self):
        self.assertEqual(parse_hms("01:02:03"), 3723.0)

    def test_parses_optional_milliseconds(self):
        self.assertEqual(parse_hms("01:02:03.500"), 3723.5)

    def test_parses_single_digit_hour(self):
        self.assertEqual(parse_hms("1:02:03"), 3723.0)

    def test_rejects_malformed_input(self):
        for bad in ("", "abc", "01:02", "01:02:03:", "-00:00:01", "01:75:00"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    parse_hms(bad)

    def test_round_trip(self):
        for seconds in (0, 59, 3600, 3723):
            with self.subTest(seconds=seconds):
                self.assertEqual(parse_hms(format_hms(seconds)), float(seconds))


if __name__ == "__main__":
    unittest.main()
