"""Kiểm thử bộ kiểm tra biên bản trước khi bàn giao."""

import unittest

from bienban.roster import BOARD_MEETING_2026_12_07 as ROSTER
from bienban.schema import AbsentMember, Attendee, ConclusionItem, MeetingDocument, Section, TaskRow, VoteRecord
from bienban.validation import validate_meeting_document


def complete_document() -> MeetingDocument:
    return MeetingDocument(
        company_name="Công ty kiểm thử",
        doc_number="01/BB-HĐQT",
        location="Hà Nội",
        meeting_date="07/12/2026",
        chair=Attendee("Lưu Thị Thùy Trang", "Chủ tịch HĐQT", "Chủ trì"),
        secretary=Attendee("Phạm Thị Hồng Ngọc", "Thư ký cuộc họp", "Thư ký"),
        attendees=(
            Attendee("Lưu Thị Thùy Trang", "Chủ tịch HĐQT"),
            Attendee("Nguyễn Hoài Vũ", "Trưởng Ban Kiểm soát"),
        ),
        sections=(Section("Nội dung", ("Một đoạn.",)),),
        conclusions=(ConclusionItem("Thông qua.", "00:10:00"),),
        tasks=(TaskRow("Việc A", "Trần Bảo Trâm", "15/12/2026", "Kết luận", "00:11:00"),),
    )


class TestCompleteDocument(unittest.TestCase):
    def test_complete_document_has_no_errors(self):
        self.assertEqual(validate_meeting_document(complete_document(), ROSTER), [])


class TestProvenance(unittest.TestCase):
    def test_conclusion_without_timestamp_is_flagged(self):
        doc = MeetingDocument(
            chair=complete_document().chair,
            secretary=complete_document().secretary,
            attendees=complete_document().attendees,
            conclusions=(ConclusionItem("Không có mốc thời gian"),),
        )
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("timestamp" in e.lower() for e in errors))

    def test_task_without_timestamp_is_flagged(self):
        doc = complete_document()
        doc = doc.with_tasks([TaskRow("Việc A", "Trần Bảo Trâm", "15/12/2026", "Kết luận", "")])
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("timestamp" in e.lower() for e in errors))

    def test_task_missing_assignee_and_deadline_is_flagged(self):
        doc = complete_document().with_tasks([TaskRow("Việc A", None, None, "Kết luận", "00:11:00")])
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("người phụ trách" in e for e in errors))
        self.assertTrue(any("thời hạn" in e for e in errors))


class TestRosterCrossCheck(unittest.TestCase):
    def test_attendee_not_in_roster_is_flagged(self):
        doc = complete_document()
        doc = MeetingDocument(**{**doc.__dict__, "attendees": doc.attendees + (Attendee("Người Lạ"),)})
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("Người Lạ" in e for e in errors))

    def test_name_only_difference_in_diacritics_is_accepted(self):
        doc = MeetingDocument(**{**complete_document().__dict__, "attendees": (Attendee("luu thi thuy trang"),)})
        self.assertEqual(validate_meeting_document(doc, ROSTER), [])


class TestDieu158EvidenceChecks(unittest.TestCase):
    def test_absent_member_missing_reason_is_flagged(self):
        doc = complete_document()
        doc = MeetingDocument(**{**doc.__dict__, "absent_members": (AbsentMember("Nguyễn Văn A"),)})
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("vắng" in e.lower() and "lý do" in e.lower() for e in errors))

    def test_vote_name_count_mismatch_is_flagged(self):
        doc = complete_document()
        doc = MeetingDocument(**{**doc.__dict__, "votes": (VoteRecord("Nội dung 1", members_for=("A", "B"), approved_count=1, evidence=("phiếu",)),)})
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("không khớp" in e.lower() for e in errors))

    def test_reviewed_status_requires_reviewer_and_no_needs_verification(self):
        doc = complete_document()
        doc = MeetingDocument(**{**doc.__dict__, "status": "reviewed", "needs_verification": ("còn thiếu",)})
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("reviewed/final" in e for e in errors))
        self.assertTrue(any("người rà soát" in e.lower() for e in errors))

    def test_signature_refusal_note_forces_manual_review_warning(self):
        doc = complete_document()
        doc = MeetingDocument(**{**doc.__dict__, "signature_refusal_note": "Chủ tọa từ chối ký"})
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("kiểm tra thủ công" in e.lower() for e in errors))


class TestStructuralChecks(unittest.TestCase):
    def test_missing_attendees_is_flagged(self):
        doc = MeetingDocument(**{**complete_document().__dict__, "attendees": ()})
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("thành phần tham dự" in e for e in errors))

    def test_missing_chair_or_secretary_is_flagged(self):
        doc = MeetingDocument(**{**complete_document().__dict__, "chair": None, "secretary": None})
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("chủ trì" in e.lower() for e in errors))
        self.assertTrue(any("thư ký" in e.lower() for e in errors))

    def test_missing_sections_is_flagged(self):
        doc = MeetingDocument(**{**complete_document().__dict__, "sections": ()})
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("nội dung" in e.lower() for e in errors))

    def test_missing_doc_number_is_flagged(self):
        doc = MeetingDocument(**{**complete_document().__dict__, "doc_number": ""})
        errors = validate_meeting_document(doc, ROSTER)
        self.assertTrue(any("số" in e.lower() and "ký hiệu" in e.lower() for e in errors))


if __name__ == "__main__":
    unittest.main()
