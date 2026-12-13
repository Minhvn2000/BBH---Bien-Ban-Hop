"""Kiểm thử danh sách thành phần tham dự (roster) và đối chiếu người phát biểu."""

import unittest

from bienban.roster import BOARD_MEETING_2026_12_07 as ROSTER
from bienban.roster import Member, normalize_name


class TestNormalizeName(unittest.TestCase):
    def test_removes_diacritics_and_case(self):
        self.assertEqual(normalize_name("Lưu Thị Thùy Trang"), "luu thi thuy trang")

    def test_handles_d_stroke(self):
        self.assertEqual(normalize_name("Đặng Đình Đức"), "dang dinh duc")

    def test_collapses_whitespace_and_strips(self):
        self.assertEqual(normalize_name("  Nguyễn   Hoài  Vũ "), "nguyen hoai vu")


class TestRoster(unittest.TestCase):
    def test_has_four_members(self):
        self.assertEqual(len(ROSTER.members), 4)

    def test_meeting_date(self):
        self.assertEqual(ROSTER.meeting_date, "07/12/2026")

    def test_chair_is_luu_thi_thuy_trang(self):
        chair = ROSTER.chair()
        self.assertIsNotNone(chair)
        self.assertEqual(chair.name, "Lưu Thị Thùy Trang")
        self.assertIn("Chủ tịch", chair.title)

    def test_secretary_is_pham_thi_hong_ngoc(self):
        secretary = ROSTER.secretary()
        self.assertIsNotNone(secretary)
        self.assertEqual(secretary.name, "Phạm Thị Hồng Ngọc")

    def test_titles_match_assignment(self):
        titles = {m.name: m.title for m in ROSTER.members}
        self.assertIn("Ban Kiểm soát", titles["Nguyễn Hoài Vũ"])
        self.assertIn("COO", titles["Trần Bảo Trâm"])

    def test_find_is_diacritic_insensitive(self):
        found = ROSTER.find("tran bao tram")
        self.assertIsNotNone(found)
        self.assertEqual(found.name, "Trần Bảo Trâm")


class TestSpeakerResolution(unittest.TestCase):
    def test_resolves_exact_name(self):
        member = ROSTER.resolve_speaker("Nguyễn Hoài Vũ")
        self.assertEqual(member.name, "Nguyễn Hoài Vũ")

    def test_resolves_folded_name(self):
        member = ROSTER.resolve_speaker("pham thi hong ngoc")
        self.assertEqual(member.name, "Phạm Thị Hồng Ngọc")

    def test_returns_none_for_unknown_speaker(self):
        self.assertIsNone(ROSTER.resolve_speaker("speaker_03"))

    def test_unmatched_speakers_lists_unknown_only(self):
        self.assertEqual(
            ROSTER.unmatched_speakers(["Lưu Thị Thùy Trang", "speaker_01", "Khách mời"]),
            ["speaker_01", "Khách mời"],
        )

    def test_member_is_frozen(self):
        member = Member("A", "B", "member")
        with self.assertRaises(AttributeError):
            member.name = "C"


if __name__ == "__main__":
    unittest.main()
