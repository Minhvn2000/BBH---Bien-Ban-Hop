"""Chuyển đổi MeetingDocument sang/from JSON thuần, để nội dung tách khỏi code."""

from __future__ import annotations

from typing import Any

from .schema import Attendee, ConclusionItem, MeetingDocument, Section, TaskRow


def _attendee_from_dict(data: dict[str, Any] | None) -> Attendee | None:
    if not data:
        return None
    return Attendee(
        name=data.get("name", ""),
        title=data.get("title", ""),
        role_note=data.get("role_note", ""),
    )


def _attendee_to_dict(attendee: Attendee | None) -> dict[str, Any] | None:
    if attendee is None:
        return None
    return {"name": attendee.name, "title": attendee.title, "role_note": attendee.role_note}


def meeting_document_from_dict(data: dict[str, Any]) -> MeetingDocument:
    """Tạo :class:`MeetingDocument` từ dict; khóa lạ bị bỏ qua."""
    sections = tuple(
        Section(heading=item.get("heading", ""), paragraphs=tuple(item.get("paragraphs", ())))
        for item in data.get("sections", ())
    )
    conclusions = tuple(
        ConclusionItem(content=item.get("content", ""), timestamp=item.get("timestamp", ""))
        for item in data.get("conclusions", ())
    )
    tasks = tuple(
        TaskRow(
            task=item.get("task", ""),
            assignee=item.get("assignee"),
            deadline=item.get("deadline"),
            basis=item.get("basis"),
            timestamp=item.get("timestamp", ""),
        )
        for item in data.get("tasks", ())
    )
    attendees = tuple(
        attendee
        for attendee in (_attendee_from_dict(item) for item in data.get("attendees", ()))
        if attendee is not None
    )

    return MeetingDocument(
        company_name=data.get("company_name", ""),
        unit_name=data.get("unit_name", "HỘI ĐỒNG QUẢN TRỊ"),
        doc_number=data.get("doc_number", ""),
        location=data.get("location", ""),
        meeting_date=data.get("meeting_date", ""),
        start_time=data.get("start_time", ""),
        chair=_attendee_from_dict(data.get("chair")),
        secretary=_attendee_from_dict(data.get("secretary")),
        attendees=attendees,
        sections=sections,
        conclusions=conclusions,
        tasks=tasks,
        needs_verification=tuple(data.get("needs_verification", ())),
    )


def meeting_document_to_dict(document: MeetingDocument) -> dict[str, Any]:
    """Chuyển ngược lại dict chỉ chứa kiểu dữ liệu thuần (JSON-safe)."""
    return {
        "company_name": document.company_name,
        "unit_name": document.unit_name,
        "doc_number": document.doc_number,
        "location": document.location,
        "meeting_date": document.meeting_date,
        "start_time": document.start_time,
        "chair": _attendee_to_dict(document.chair),
        "secretary": _attendee_to_dict(document.secretary),
        "attendees": [
            {"name": a.name, "title": a.title, "role_note": a.role_note} for a in document.attendees
        ],
        "sections": [{"heading": s.heading, "paragraphs": list(s.paragraphs)} for s in document.sections],
        "conclusions": [{"content": c.content, "timestamp": c.timestamp} for c in document.conclusions],
        "tasks": [
            {
                "task": t.task,
                "assignee": t.assignee,
                "deadline": t.deadline,
                "basis": t.basis,
                "timestamp": t.timestamp,
            }
            for t in document.tasks
        ],
        "needs_verification": list(document.needs_verification),
    }
