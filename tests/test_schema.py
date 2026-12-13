"""Kiem thuc schema giai doan: schema phai duoc tao, tra cuu va thuc hien."""

import unittest

from bienban.schema import (
    BienBanDocx,
    DecisionItem,
    ExtractedInfo,
    TaskItem,
    TranscriptSegment,
)


class TestTranscriptSegment(unittest.TestCase):
    def test_creates_segment_with_speaker(self):
        seg = TranscriptSegment(10.5, 20.25, "Xin chao", "Nhan vien A")
        self.assertEqual(seg.start_seconds, 10.5)
        self.assertEqual(seg.end_seconds, 20.25)
        self.assertEqual(seg.text, "Xin chao")
        self.assertEqual(seg.speaker, "Nhan vien A")

    def test_start_hms_and_end_hms(self):
        seg = TranscriptSegment(0, 61.5, "noi dung")
        self.assertEqual(seg.start_hms, "00:00:00.000")
        self.assertEqual(seg.end_hms, "00:01:01.500")

    def test_is_frozen(self):
        seg = TranscriptSegment(1, 2, "a")
        with self.assertRaises(AttributeError):
            seg.text = "b"


class TestDecisionItem(unittest.TestCase):
    def test_creates_decision_with_evidence(self):
        item = DecisionItem("Chap nhan du an", 125.5, "P. Giam doc", "2026-12-31")
        self.assertEqual(item.content, "Chap nhan du an")
        self.assertEqual(item.evidence_seconds, 125.5)
        self.assertEqual(item.owner, "P. Giam doc")
        self.assertEqual(item.deadline, "2026-12-31")


class TestTaskItem(unittest.TestCase):
    def test_creates_task(self):
        item = TaskItem("Gui bao cao", "Trinh", "2027-01-15", 300.0)
        self.assertEqual(item.task, "Gui bao cao")
        self.assertEqual(item.assignee, "Trinh")
        self.assertEqual(item.deadline, "2027-01-15")
        self.assertEqual(item.evidence_seconds, 300.0)


class TestExtractedInfo(unittest.TestCase):
    def test_defaults_are_empty(self):
        info = ExtractedInfo()
        self.assertEqual(info.attendees, [])
        self.assertIsNone(info.chair)
        self.assertIsNone(info.secretary)
        self.assertEqual(info.discussion_summary, "")
        self.assertEqual(info.decisions, [])
        self.assertEqual(info.tasks, [])
        self.assertEqual(info.needs_verification, [])
        self.assertEqual(info.evidence_seconds, {})

    def test_carry_all_fields(self):
        info = ExtractedInfo(
            attendees=["A", "B"],
            chair="Nguyen Van A",
            secretary="Tran Thi B",
            discussion_summary="Truyen thong thuan loi",
        )
        self.assertEqual(len(info.attendees), 2)
        self.assertEqual(info.secretary, "Tran Thi B")


class TestBienBanDocx(unittest.TestCase):
    def test_defaults_are_empty_strings_and_lists(self):
        doc = BienBanDocx()
        self.assertEqual(doc.title, "")
        self.assertEqual(doc.organization, "")
        self.assertEqual(doc.attendees, [])
        self.assertEqual(doc.decisions, [])
        self.assertEqual(doc.tasks, [])


if __name__ == "__main__":
    unittest.main()
