"""Kiểm thử chuyển đổi MeetingDocument <-> dict/JSON."""

import json
import unittest

from bienban.schema import AbsentMember, Attendee, ConclusionItem, MeetingDocument, Section, TaskRow, VoteRecord
from bienban.serialization import meeting_document_from_dict, meeting_document_to_dict


def sample() -> MeetingDocument:
    return MeetingDocument(
        company_name="Công ty kiểm thử",
        doc_number="01/BB-HĐQT",
        location="Hà Nội",
        meeting_date="07/12/2026",
        start_time="09:00",
        chair=Attendee("Lưu Thị Thùy Trang", "Chủ tịch HĐQT", "Chủ trì"),
        secretary=Attendee("Phạm Thị Hồng Ngọc", "Thư ký cuộc họp", "Thư ký"),
        attendees=(Attendee("Nguyễn Hoài Vũ", "Trưởng Ban Kiểm soát"),),
        sections=(Section("Tình hình hoạt động", ("Đoạn một.", "Đoạn hai.")),),
        conclusions=(ConclusionItem("Thông qua.", "00:10:00"),),
        tasks=(TaskRow("Chuẩn bị hồ sơ", "Trần Bảo Trâm", "15/12/2026", "Kết luận", "00:11:00"),),
        needs_verification=("chức danh của khách mời",),
    )


class TestRoundTrip(unittest.TestCase):
    def test_dict_round_trip_is_lossless(self):
        original = sample()
        restored = meeting_document_from_dict(meeting_document_to_dict(original))
        self.assertEqual(restored, original)

    def test_json_round_trip_is_lossless(self):
        original = sample()
        restored = meeting_document_from_dict(json.loads(json.dumps(meeting_document_to_dict(original))))
        self.assertEqual(restored, original)

    def test_to_dict_produces_plain_types(self):
        data = meeting_document_to_dict(sample())
        self.assertIsInstance(data["attendees"], list)
        self.assertIsInstance(data["attendees"][0], dict)
        self.assertEqual(data["chair"]["name"], "Lưu Thị Thùy Trang")

    def test_none_chair_and_secretary_survive(self):
        doc = MeetingDocument()
        restored = meeting_document_from_dict(meeting_document_to_dict(doc))
        self.assertIsNone(restored.chair)
        self.assertIsNone(restored.secretary)


class TestRoundTripNewFields(unittest.TestCase):
    def test_new_dieu_158_fields_round_trip(self):
        doc = MeetingDocument(
            company_name="Cty",
            meeting_date="07/12/2026",
            end_time="11:00",
            total_members=5,
            meeting_call="lần 1",
            second_call_deadline="",
            attendance_mode="Trực tiếp",
            absent_members=(AbsentMember("Nguyễn Văn A", "Thành viên HĐQT", "Bận công tác", "Trần B", "Có văn bản ủy quyền"),),
            votes=(VoteRecord(
                title="Thông qua kế hoạch",
                members_for=("A", "B"),
                members_against=("C",),
                members_abstain=(),
                passed=True,
                approved_count=2,
                rejected_count=1,
                abstain_count=0,
                approval_ratio="2/3",
                evidence=("phiếu biểu quyết",),
                note="",
            ),),
            retention_location="Trụ sở chính",
            bilingual_note="Bản tiếng Việt là bản chính",
            signature_refusal_note="",
            status="draft",
            reviewer="",
            reviewed_at="",
        )
        restored = meeting_document_from_dict(meeting_document_to_dict(doc))
        self.assertEqual(restored, doc)

    def test_old_json_without_new_fields_loads(self):
        doc = meeting_document_from_dict({"company_name": "Cty", "meeting_date": "01/01/2026"})
        self.assertEqual(doc.status, "draft")
        self.assertIsNone(doc.total_members)
        self.assertEqual(doc.absent_members, ())
        self.assertEqual(doc.votes, ())


class TestDefaults(unittest.TestCase):
    def test_empty_dict_gives_defaults(self):
        doc = meeting_document_from_dict({})
        self.assertEqual(doc.unit_name, "HỘI ĐỒNG QUẢN TRỊ")
        self.assertEqual(doc.attendees, ())
        self.assertEqual(doc.tasks, ())

    def test_missing_optional_fields_become_empty(self):
        doc = meeting_document_from_dict({"tasks": [{"task": "Việc A"}]})
        self.assertEqual(doc.tasks[0].task, "Việc A")
        self.assertIsNone(doc.tasks[0].assignee)

    def test_unknown_keys_are_ignored(self):
        doc = meeting_document_from_dict({"khong_biet": 1, "location": "Đà Nẵng"})
        self.assertEqual(doc.location, "Đà Nẵng")


if __name__ == "__main__":
    unittest.main()
