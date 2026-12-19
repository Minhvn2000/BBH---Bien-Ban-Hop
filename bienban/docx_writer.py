"""Stage 4: dựng file DOCX biên bản theo thể thức Nghị định 30/2020/NĐ-CP.

Chỉ dùng python-docx (local). Không bịa thông tin: chỗ trống được thay bằng
``[CẦN XÁC MINH: ...]`` để người phụ trách điền trước khi ban hành.
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from .format import DocFormat, default_format, mm_to_cm
from .schema import Attendee, MeetingDocument, TaskRow

TITLE = "BIÊN BẢN CUỘC HỌP"
VERIFY = "[CẦN XÁC MINH: {}]"

TASK_HEADERS = ("STT", "Nhiệm vụ", "Người phụ trách", "Thời hạn", "Căn cứ")


def marked(value: str | None, label: str) -> str:
    """Giá trị đã có thì dùng, chưa có thì đánh dấu để xác minh."""
    text = (value or "").strip()
    return text if text else VERIFY.format(label)


def _apply_style(doc: Document, fmt: DocFormat) -> None:
    style = doc.styles["Normal"]
    style.font.name = fmt.font_name
    style.font.size = Pt(fmt.font_size_pt)

    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    for attribute in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attribute), fmt.font_name)

    paragraph_format = style.paragraph_format
    paragraph_format.line_spacing = 1.5
    paragraph_format.space_before = Pt(0)
    paragraph_format.space_after = Pt(0)


def _apply_page(section, fmt: DocFormat) -> None:
    section.page_width = Cm(mm_to_cm(fmt.page_width_mm))
    section.page_height = Cm(mm_to_cm(fmt.page_height_mm))
    section.top_margin = Cm(mm_to_cm(fmt.margin_top_mm))
    section.bottom_margin = Cm(mm_to_cm(fmt.margin_bottom_mm))
    section.left_margin = Cm(mm_to_cm(fmt.margin_left_mm))
    section.right_margin = Cm(mm_to_cm(fmt.margin_right_mm))


def _paragraph(doc, text: str, *, bold=False, align=None, size=None, space_before=0, space_after=0):
    paragraph = doc.add_paragraph()
    if align is not None:
        paragraph.alignment = align
    paragraph.paragraph_format.space_before = Pt(space_before)
    paragraph.paragraph_format.space_after = Pt(space_after)
    run = paragraph.add_run(text)
    run.bold = bold
    if size is not None:
        run.font.size = Pt(size)
    return paragraph


def _formatted_date(raw: str) -> str:
    """'07/12/2026' -> 'ngày 07 tháng 12 năm 2026' (giữ nguyên nếu khác định dạng)."""
    parts = raw.split("/")
    if len(parts) == 3 and all(part.strip().isdigit() for part in parts):
        day, month, year = (part.strip() for part in parts)
        return f"ngày {day} tháng {month} năm {year}"
    return raw


def _add_header(doc, data: MeetingDocument, fmt: DocFormat) -> None:
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    left, right = table.rows[0].cells

    company = marked(data.company_name, "tên cơ quan, tổ chức")
    left_paragraph = left.paragraphs[0]
    left_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = left_paragraph.add_run(company)
    run.bold = True
    run.font.size = Pt(fmt.font_size_pt - 1)
    unit_paragraph = left.add_paragraph()
    unit_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    unit_run = unit_paragraph.add_run(marked(data.unit_name, "tên đơn vị ban hành"))
    unit_run.bold = True

    number_paragraph = left.add_paragraph()
    number_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    number_paragraph.add_run("Số: " + marked(data.doc_number, "số, ký hiệu văn bản"))

    right_paragraph = right.paragraphs[0]
    right_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    motto = right_paragraph.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM")
    motto.bold = True
    right.add_paragraph().alignment = WD_ALIGN_PARAGRAPH.CENTER
    slogan = right.paragraphs[-1].add_run("Độc lập - Tự do - Hạnh phúc")
    slogan.bold = True
    right.add_paragraph().alignment = WD_ALIGN_PARAGRAPH.CENTER
    right.paragraphs[-1].add_run("────────────")

    place_date = right.add_paragraph()
    place_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    location = data.location.strip()
    date_text = _formatted_date(data.meeting_date.strip())
    place_date.add_run(f"{location + ', ' if location else ''}{date_text}")


def _add_title(doc) -> None:
    _paragraph(doc, TITLE, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, space_before=12, space_after=6)


def _add_status_label(doc, data: MeetingDocument) -> None:
    status = (data.status or "draft").strip().lower()
    if status == "draft":
        _paragraph(
            doc,
            "BẢN NHÁP - KHÔNG DÙNG CHÍNH THỨC",
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            size=12,
            space_before=0,
            space_after=6,
        )
    elif status == "reviewed":
        reviewer = data.reviewer.strip() or "[CẦN XÁC MINH: người rà soát]"
        reviewed_at = data.reviewed_at.strip() or "[CẦN XÁC MINH: thời điểm rà soát]"
        _paragraph(
            doc,
            f"ĐÃ RÀ SOÁT, CHỜ PHÊ DUYỆT — Người rà soát: {reviewer} — Thời điểm: {reviewed_at}",
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            size=11,
            space_before=0,
            space_after=6,
        )
    elif status == "final":
        reviewer = data.reviewer.strip() or "[CẦN XÁC MINH: người phê duyệt]"
        reviewed_at = data.reviewed_at.strip() or "[CẦN XÁC MINH: ngày phê duyệt]"
        _paragraph(
            doc,
            f"BẢN CHÍNH THỨC — Người phê duyệt: {reviewer} — Ngày: {reviewed_at}",
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            size=11,
            space_before=0,
            space_after=6,
        )


def _add_meta(doc, data: MeetingDocument) -> None:
    time_line = "Thời gian: "
    if data.start_time.strip():
        time_line += data.start_time.strip()
        if data.end_time.strip():
            time_line += f" - {data.end_time.strip()}"
        time_line += " "
    time_line += _formatted_date(data.meeting_date.strip()) if data.meeting_date.strip() else VERIFY.format("thời gian họp")
    _paragraph(doc, time_line, align=WD_ALIGN_PARAGRAPH.CENTER)
    place = marked(data.location, "địa điểm họp")
    _paragraph(doc, f"Địa điểm: {place}", align=WD_ALIGN_PARAGRAPH.CENTER)
    if data.meeting_call.strip():
        _paragraph(doc, f"Lần triệu tập: {data.meeting_call.strip()}", align=WD_ALIGN_PARAGRAPH.CENTER)
    if data.total_members is not None:
        _paragraph(doc, f"Tổng số thành viên HĐQT: {data.total_members}", align=WD_ALIGN_PARAGRAPH.CENTER)
    if data.attendance_mode.strip():
        _paragraph(doc, f"Hình thức/cách thức tham dự: {data.attendance_mode.strip()}", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
    else:
        _paragraph(doc, "", space_after=0)


def _attendee_line(attendee: Attendee, index: int) -> str:
    parts = [f"{index}. {attendee.name}"]
    if attendee.title:
        parts.append(f"- {attendee.title}")
    if attendee.role_note:
        parts.append(f"({attendee.role_note})")
    return " ".join(parts)


def _add_attendees(doc, data: MeetingDocument) -> None:
    _paragraph(doc, "I. THÀNH PHẦN THAM DỰ", bold=True, space_before=6, space_after=3)
    if data.chair is not None:
        _paragraph(doc, f"Chủ trì: {_attendee_line(data.chair, 1)[3:]}")
    if data.secretary is not None:
        _paragraph(doc, f"Thư ký: {_attendee_line(data.secretary, 1)[3:]}")
    for index, attendee in enumerate(data.attendees, start=1):
        line = _attendee_line(attendee, index)
        if attendee.attendance_mode.strip():
            line += f" [Cách thức: {attendee.attendance_mode.strip()}]"
        _paragraph(doc, line)
    if data.absent_members:
        _paragraph(doc, "Thành viên vắng mặt:", bold=True, space_before=3)
        for index, member in enumerate(data.absent_members, start=1):
            parts = [f"{index}. {member.name or VERIFY.format('tên thành viên vắng')}"]
            if member.title:
                parts.append(f"- {member.title}")
            reason = member.reason.strip() or VERIFY.format("lý do vắng mặt")
            parts.append(f"(Lý do: {reason})")
            if member.authorized_to.strip():
                auth = member.authorization_note.strip() or VERIFY.format("căn cứ/chấp thuận ủy quyền")
                parts.append(f"[Ủy quyền cho: {member.authorized_to.strip()}; {auth}]")
            _paragraph(doc, " ".join(parts))


def _add_discussion(doc, data: MeetingDocument) -> None:
    _paragraph(doc, "II. NỘI DUNG CUỘC HỌP", bold=True, space_before=6, space_after=3)
    if not data.sections:
        _paragraph(doc, VERIFY.format("nội dung thảo luận"))
        return
    for index, section in enumerate(data.sections, start=1):
        _paragraph(doc, f"{index}. {section.heading}", bold=True, space_before=3)
        for paragraph in section.paragraphs:
            _paragraph(doc, paragraph)


def _add_conclusions(doc, data: MeetingDocument) -> None:
    _paragraph(doc, "III. KẾT LUẬN, QUYẾT ĐỊNH", bold=True, space_before=6, space_after=3)
    if not data.conclusions:
        _paragraph(doc, VERIFY.format("kết luận, quyết định"))
        return
    for index, item in enumerate(data.conclusions, start=1):
        suffix = f" ({item.timestamp})" if item.timestamp else ""
        _paragraph(doc, f"{index}. {item.content}{suffix}")


def _task_cell(row: TaskRow, column: int) -> str:
    if column == 1:
        return row.task
    if column == 2:
        return marked(row.assignee, "người phụ trách")
    if column == 3:
        return marked(row.deadline, "thời hạn")
    if column == 4:
        return marked(row.basis, "căn cứ thực hiện")
    return ""


def _add_tasks(doc, data: MeetingDocument) -> None:
    _paragraph(doc, "IV. PHÂN CÔNG NHIỆM VỤ", bold=True, space_before=6, space_after=3)
    if not data.tasks:
        _paragraph(doc, VERIFY.format("nhiệm vụ được phân công"))
        return

    table = doc.add_table(rows=1, cols=len(TASK_HEADERS))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for index, header in enumerate(TASK_HEADERS):
        cell = table.rows[0].cells[index]
        cell.text = header
        for run in cell.paragraphs[0].runs:
            run.bold = True
    for number, task in enumerate(data.tasks, start=1):
        cells = table.add_row().cells
        cells[0].text = str(number)
        for column in range(1, len(TASK_HEADERS)):
            cells[column].text = _task_cell(task, column)
        if task.timestamp:
            cells[-1].paragraphs[0].add_run(f" ({task.timestamp})")


def _add_votes(doc, data: MeetingDocument) -> None:
    if not data.votes:
        return
    _paragraph(doc, "V. BIỂU QUYẾT (NẾU CÓ)", bold=True, space_before=6, space_after=3)
    for index, vote in enumerate(data.votes, start=1):
        title = vote.title.strip() or VERIFY.format("nội dung biểu quyết")
        _paragraph(doc, f"{index}. {title}", bold=True, space_before=3)
        _paragraph(doc, f"- Tán thành ({len(vote.members_for)}): {', '.join(vote.members_for) if vote.members_for else VERIFY.format('danh sách thành viên tán thành')}")
        _paragraph(doc, f"- Không tán thành ({len(vote.members_against)}): {', '.join(vote.members_against) if vote.members_against else VERIFY.format('danh sách thành viên không tán thành / hoặc xác nhận không có')}")
        _paragraph(doc, f"- Không ý kiến ({len(vote.members_abstain)}): {', '.join(vote.members_abstain) if vote.members_abstain else VERIFY.format('danh sách thành viên không ý kiến / hoặc xác nhận không có')}")
        ratio = vote.approval_ratio.strip() or VERIFY.format("tỷ lệ thông qua")
        passed = "Thông qua" if vote.passed is True else ("Không thông qua" if vote.passed is False else VERIFY.format("kết quả thông qua"))
        _paragraph(doc, f"- Kết quả: {passed}; Tỷ lệ: {ratio}")
        if vote.evidence:
            _paragraph(doc, f"- Bằng chứng: {', '.join(vote.evidence)}")
        else:
            _paragraph(doc, f"- Bằng chứng: {VERIFY.format('phiếu biểu quyết/biên bản kiểm phiếu/nguồn xác nhận')}")
        if vote.note.strip():
            _paragraph(doc, f"- Ghi chú: {vote.note.strip()}")


def _add_record_notes(doc, data: MeetingDocument) -> None:
    notes = []
    if data.retention_location.strip():
        notes.append(f"Nơi lưu giữ biên bản/tài liệu: {data.retention_location.strip()}")
    if data.bilingual_note.strip():
        notes.append(f"Biên bản/song ngữ: {data.bilingual_note.strip()}")
    if data.signature_refusal_note.strip():
        notes.append(f"Ghi nhận chữ ký: {data.signature_refusal_note.strip()} (CẦN KIỂM TRA THỦ CÔNG, không tự kết luận hiệu lực)")
    if not notes:
        return
    _paragraph(doc, "GHI CHÚ LƯU TRỮ / HIỆU LỰC", bold=True, space_before=6, space_after=3)
    for note in notes:
        _paragraph(doc, f"- {note}")


def _add_verification_notes(doc, data: MeetingDocument) -> None:
    notes = [note.strip() for note in data.needs_verification if note.strip()]
    if not notes:
        return
    _paragraph(doc, "LƯU Ý KIỂM TRA TRƯỚC KHI BAN HÀNH", bold=True, space_before=9, space_after=3)
    for note in notes:
        _paragraph(doc, f"- {note}")


def _add_signatures(doc, data: MeetingDocument) -> None:
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    left, right = table.rows[0].cells

    chair_paragraph = left.paragraphs[0]
    chair_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    chair_run = chair_paragraph.add_run("CHỦ TỌA")
    chair_run.bold = True
    if data.chair is not None:
        left.add_paragraph(data.chair.name).alignment = WD_ALIGN_PARAGRAPH.CENTER
    left.add_paragraph("(Ký, ghi rõ họ tên)").alignment = WD_ALIGN_PARAGRAPH.CENTER

    secretary_paragraph = right.paragraphs[0]
    secretary_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    secretary_run = secretary_paragraph.add_run("THƯ KÝ")
    secretary_run.bold = True
    if data.secretary is not None:
        right.add_paragraph(data.secretary.name).alignment = WD_ALIGN_PARAGRAPH.CENTER
    right.add_paragraph("(Ký, ghi rõ họ tên)").alignment = WD_ALIGN_PARAGRAPH.CENTER


def build_meeting_document(data: MeetingDocument, fmt: DocFormat | None = None, status: str = "draft"):
    """Trả về ``docx.Document`` đã dựng đầy đủ nội dung."""
    doc_format = fmt or default_format()
    document = Document()

    _apply_style(document, doc_format)
    _apply_page(document.sections[0], doc_format)

    _add_header(document, data, doc_format)
    _add_title(document)
    _add_status_label(document, data)
    _add_meta(document, data)
    _add_attendees(document, data)
    _add_discussion(document, data)
    _add_conclusions(document, data)
    _add_tasks(document, data)
    _add_votes(document, data)
    _add_record_notes(document, data)
    _add_verification_notes(document, data)
    _add_signatures(document, data)
    return document


def save_document(document, path: str | Path) -> Path:
    """Ghi ra file .docx; tạo thư mục đích nếu cần."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    document.save(str(target))
    return target
