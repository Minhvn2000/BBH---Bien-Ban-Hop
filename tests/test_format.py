"""Kiểm thử hằng số thể thức NĐ30 và kiểm tra hợp lệ."""

import unittest

from bienban.format import (
    ALLOWED_MARGIN_BOTTOM_MM,
    ALLOWED_MARGIN_LEFT_MM,
    ALLOWED_MARGIN_RIGHT_MM,
    ALLOWED_MARGIN_TOP_MM,
    ALLOWED_FONT_SIZE_PT,
    DocFormat,
    default_format,
    mm_to_cm,
    validate_format,
)


class TestDefaultFormat(unittest.TestCase):
    def test_default_is_valid(self):
        self.assertEqual(validate_format(default_format()), [])

    def test_default_uses_times_new_roman(self):
        self.assertEqual(default_format().font_name, "Times New Roman")

    def test_default_page_is_a4(self):
        fmt = default_format()
        self.assertEqual((fmt.page_width_mm, fmt.page_height_mm), (210, 297))

    def test_default_margins_inside_allowed_ranges(self):
        fmt = default_format()
        self.assertIn(fmt.margin_top_mm, ALLOWED_MARGIN_TOP_MM)
        self.assertIn(fmt.margin_bottom_mm, ALLOWED_MARGIN_BOTTOM_MM)
        self.assertIn(fmt.margin_left_mm, ALLOWED_MARGIN_LEFT_MM)
        self.assertIn(fmt.margin_right_mm, ALLOWED_MARGIN_RIGHT_MM)

    def test_default_font_size_inside_allowed_range(self):
        self.assertIn(default_format().font_size_pt, ALLOWED_FONT_SIZE_PT)


class TestMmToCm(unittest.TestCase):
    def test_converts_millimetres_to_centimetres(self):
        self.assertAlmostEqual(mm_to_cm(20), 2.0)
        self.assertAlmostEqual(mm_to_cm(35), 3.5)


class TestValidateFormat(unittest.TestCase):
    def test_flags_wrong_font(self):
        errors = validate_format(DocFormat(font_name="Arial"))
        self.assertTrue(any("Times New Roman" in e for e in errors))

    def test_flags_margin_outside_range(self):
        errors = validate_format(default_format().with_margin(left_mm=10))
        self.assertTrue(any("trái" in e for e in errors))

    def test_flags_unknown_font_size(self):
        errors = validate_format(default_format().with_font_size(12))
        self.assertTrue(any("cỡ chữ" in e for e in errors))

    def test_flags_non_a4_page(self):
        errors = validate_format(default_format().with_page(width_mm=215.9, height_mm=279.4))
        self.assertTrue(any("A4" in e for e in errors))

    def test_returns_all_errors_not_just_first(self):
        broken = default_format().with_font_size(12).with_margin(right_mm=40)
        self.assertGreaterEqual(len(validate_format(broken)), 2)


if __name__ == "__main__":
    unittest.main()
