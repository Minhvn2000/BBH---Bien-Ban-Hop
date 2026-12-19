"""Kiểm thử Stage 4: dựng DOCX biên bản đúng thể thức."""

import tempfile
import unittest
from pathlib import Path

from docx import Document
from docx.shared import Cm

from bienban.docx_writer import TASK_HEADERS, build_meeting_document, save_document
from bienban.schema import (
    Attendee,
    ConclusionItem,
    MeetingDocument,
    Section,
    TaskRow,
)


def sample_document() -> MeetingDocument:
    return MeetingDocument(
        unit_name="HỘI ĐỒNG QUẢN TRỊ",
        location="Hà Nội",
        meeting_date="07/12/2026",
        start_time="09:00",
        chair=Attendee("Lưu Thị Thùy Trang", "Chủ tịch HĐQT", "Chủ trì"),
        secretary=Attendee("Phạm Thị Hồng Ngọc", "Thư ký cuộc họp", "Thư ký"),
        attendees=[
            Attendee("Lưu Thị Thùy Trang", "Chủ tịch HĐQT", "Chủ trì"),
            Attendee("Nguyễn Hoài Vũ", "Trưởng Ban Kiểm soát"),
            Attendee("Trần Bảo Trâm", "Giám đốc Vận hành (COO)"),
            Attendee("Phạm Thị Hồng Ngọc", "Thư ký cuộc họp", "Thư ký"),
        ],
        sections=[Section("Tình hình hoạt động", ["Nội dung kiểm thử."])],
        conclusions=[ConclusionItem("Thông qua nội dung kiểm thử.", "01:02:03")],
        tasks=[TaskRow("Chuẩn bị hồ sơ", "Trần Bảo Trâm", "15/12/2026", "Kết luận cuộc họp", "01:05:00")],
    )


def all_text(doc) -> str:
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                parts.append(cell.text)
    return "\n".join(parts)


def tasks_table(doc):
    """Bảng phân công là bảng duy nhất có 5 cột."""
    for table in doc.tables:
        if len(table.columns) == len(TASK_HEADERS):
            return table
    raise AssertionError("không có bảng phân công nhiệm vụ")


class TestPageSetup(unittest.TestCase):
    def test_page_is_a4(self):
        doc = build_meeting_document(sample_document())
        section = doc.sections[0]
        self.assertAlmostEqual(section.page_width.cm, 21.0, places=1)
        self.assertAlmostEqual(section.page_height.cm, 29.7, places=1)

    def test_margins_match_decree(self):
        section = build_meeting_document(sample_document()).sections[0]
        self.assertAlmostEqual(section.top_margin.cm, 2.0, places=1)
        self.assertAlmostEqual(section.bottom_margin.cm, 2.0, places=1)
        self.assertAlmostEqual(section.left_margin.cm, 3.0, places=1)
        self.assertAlmostEqual(section.right_margin.cm, 1.5, places=1)

    def test_normal_style_uses_times_new_roman_13(self):
        doc = build_meeting_document(sample_document())
        style = doc.styles["Normal"]
        self.assertEqual(style.font.name, "Times New Roman")
        self.assertAlmostEqual(style.font.size.pt, 13.0)


class TestContent(unittest.TestCase):
    def test_has_document_title(self):
        text = all_text(build_meeting_document(sample_document()))
        self.assertIn("BIÊN BẢN CUỘC HỌP", text)
        self.assertIn("HỘI ĐỒNG QUẢN TRỊ", text)

    def test_lists_all_attendees_with_titles(self):
        text = all_text(build_meeting_document(sample_document()))
        for name in ("Lưu Thị Thùy Trang", "Nguyễn Hoài Vũ", "Trần Bảo Trâm", "Phạm Thị Hồng Ngọc"):
            self.assertIn(name, text)

    def test_renders_location_and_date(self):
        text = all_text(build_meeting_document(sample_document()))
        self.assertIn("Hà Nội", text)
        self.assertIn("ngày 07 tháng 12 năm 2026", text)

    def test_renders_sections_and_conclusions(self):
        text = all_text(build_meeting_document(sample_document()))
        self.assertIn("Tình hình hoạt động", text)
        self.assertIn("Thông qua nội dung kiểm thử", text)

    def test_keeps_timestamp_next_to_conclusion(self):
        text = all_text(build_meeting_document(sample_document()))
        self.assertIn("01:02:03", text)

    def test_has_tasks_table_with_header_and_row(self):
        doc = build_meeting_document(sample_document())
        table = tasks_table(doc)
        header = [cell.text for cell in table.rows[0].cells]
        self.assertIn("Nhiệm vụ", header)
        self.assertIn("Người phụ trách", header)
        self.assertIn("Thời hạn", header)
        self.assertEqual(len(table.rows), 2)
        self.assertIn("Chuẩn bị hồ sơ", table.rows[1].cells[1].text)

    def test_has_signature_blocks(self):
        text = all_text(build_meeting_document(sample_document()))
        self.assertIn("CHỦ TỌA", text)
        self.assertIn("THƯ KÝ", text)


class TestMissingInformation(unittest.TestCase):
    def test_missing_doc_number_is_marked_not_invented(self):
        doc = sample_document()
        text = all_text(build_meeting_document(doc))
        self.assertIn("[CẦN XÁC MINH: số, ký hiệu văn bản]", text)

    def test_missing_company_name_is_marked(self):
        text = all_text(build_meeting_document(sample_document()))
        self.assertIn("[CẦN XÁC MINH:", text)

    def test_task_without_deadline_is_marked(self):
        doc = sample_document()
        doc = doc.with_tasks([TaskRow("Việc chưa có hạn", "Trần Bảo Trâm", None, "Kết luận", "01:06:00")])
        table = tasks_table(build_meeting_document(doc))
        self.assertIn("[CẦN XÁC MINH", table.rows[1].cells[3].text)


class TestDieu158Fields(unittest.TestCase):
    def test_renders_absent_members_and_votes(self):
        doc = MeetingDocument(
            company_name="Công ty ABC",
            doc_number="01/BB",
            location="HN",
            meeting_date="07/12/2026",
            chair=Attendee("A", "CT"),
            secretary=Attendee("B", "TK"),
            attendees=[Attendee("A", "CT", attendance_mode="Trực tiếp")],
            absent_members=(__import__("bienban.schema", fromlist=["AbsentMember"]).AbsentMember("C", "TV", "Bận công tác"),),
            sections=[Section("ND", ["x"])],
            votes=(__import__("bienban.schema", fromlist=["VoteRecord"]).VoteRecord(
                title="Thông qua A",
                members_for=("A",),
                members_against=(),
                members_abstain=(),
                passed=True,
                approval_ratio="1/1",
                evidence=("Phiếu biểu quyết",),
            ),),
            retention_location="Trụ sở chính",
        )
        text = all_text(build_meeting_document(doc))
        self.assertIn("Thành viên vắng mặt", text)
        self.assertIn("C", text)
        self.assertIn("BIỂU QUYẾT", text)
        self.assertIn("Thông qua A", text)
        self.assertIn("Phiếu biểu quyết", text)
        self.assertIn("Trụ sở chính", text)

    def test_status_reviewed_label(self):
        doc = sample_document()
        from dataclasses import replace
        doc = replace(doc, status="reviewed", reviewer="Nguyễn Văn A", reviewed_at="19/12/2026")
        text = all_text(build_meeting_document(doc))
        self.assertIn("ĐÃ RÀ SOÁT", text)
        self.assertIn("Nguyễn Văn A", text)


class TestSaveDocument(unittest.TestCase):
    def test_saves_and_reopens_valid_docx(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bien_ban.docx"
            save_document(build_meeting_document(sample_document()), path)
            self.assertTrue(path.exists())
            reopened = Document(str(path))
            self.assertIn("BIÊN BẢN CUỘC HỌP", all_text(reopened))


if __name__ == "__main__":
    unittest.main()
