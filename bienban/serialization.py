"""Chuyển đổi MeetingDocument sang/from JSON thuần, để nội dung tách khỏi code."""

from __future__ import annotations

from typing import Any

from .schema import AbsentMember, Attendee, ConclusionItem, MeetingDocument, Section, TaskRow, VoteRecord


def _attendee_from_dict(data: dict[str, Any] | None) -> Attendee | None:
    if not data:
        return None
    return Attendee(
        name=data.get("name", ""),
        title=data.get("title", ""),
        role_note=data.get("role_note", ""),
        attendance_mode=data.get("attendance_mode", ""),
    )


def _attendee_to_dict(attendee: Attendee | None) -> dict[str, Any] | None:
    if attendee is None:
        return None
    return {
        "name": attendee.name,
        "title": attendee.title,
        "role_note": attendee.role_note,
        "attendance_mode": attendee.attendance_mode,
    }


def _absent_from_dict(item: dict[str, Any]) -> AbsentMember:
    return AbsentMember(
        name=item.get("name", ""),
        title=item.get("title", ""),
        reason=item.get("reason", ""),
        authorized_to=item.get("authorized_to", ""),
        authorization_note=item.get("authorization_note", ""),
    )


def _vote_from_dict(item: dict[str, Any]) -> VoteRecord:
    return VoteRecord(
        title=item.get("title", ""),
        members_for=tuple(item.get("members_for", ())),
        members_against=tuple(item.get("members_against", ())),
        members_abstain=tuple(item.get("members_abstain", ())),
        passed=item.get("passed"),
        approved_count=item.get("approved_count"),
        rejected_count=item.get("rejected_count"),
        abstain_count=item.get("abstain_count"),
        approval_ratio=item.get("approval_ratio", ""),
        evidence=tuple(item.get("evidence", ())),
        note=item.get("note", ""),
    )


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
    absent_members = tuple(_absent_from_dict(item) for item in data.get("absent_members", ()))
    votes = tuple(_vote_from_dict(item) for item in data.get("votes", ()))

    return MeetingDocument(
        company_name=data.get("company_name", ""),
        unit_name=data.get("unit_name", "HỘI ĐỒNG QUẢN TRỊ"),
        doc_number=data.get("doc_number", ""),
        location=data.get("location", ""),
        meeting_date=data.get("meeting_date", ""),
        start_time=data.get("start_time", ""),
        end_time=data.get("end_time", ""),
        chair=_attendee_from_dict(data.get("chair")),
        secretary=_attendee_from_dict(data.get("secretary")),
        attendees=attendees,
        sections=sections,
        conclusions=conclusions,
        tasks=tasks,
        needs_verification=tuple(data.get("needs_verification", ())),
        total_members=data.get("total_members"),
        meeting_call=data.get("meeting_call", ""),
        second_call_deadline=data.get("second_call_deadline", ""),
        attendance_mode=data.get("attendance_mode", ""),
        absent_members=absent_members,
        votes=votes,
        retention_location=data.get("retention_location", ""),
        bilingual_note=data.get("bilingual_note", ""),
        signature_refusal_note=data.get("signature_refusal_note", ""),
        status=data.get("status", "draft"),
        reviewer=data.get("reviewer", ""),
        reviewed_at=data.get("reviewed_at", ""),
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
        "end_time": document.end_time,
        "chair": _attendee_to_dict(document.chair),
        "secretary": _attendee_to_dict(document.secretary),
        "attendees": [
            {
                "name": a.name,
                "title": a.title,
                "role_note": a.role_note,
                "attendance_mode": a.attendance_mode,
            }
            for a in document.attendees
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
        "total_members": document.total_members,
        "meeting_call": document.meeting_call,
        "second_call_deadline": document.second_call_deadline,
        "attendance_mode": document.attendance_mode,
        "absent_members": [
            {
                "name": a.name,
                "title": a.title,
                "reason": a.reason,
                "authorized_to": a.authorized_to,
                "authorization_note": a.authorization_note,
            }
            for a in document.absent_members
        ],
        "votes": [
            {
                "title": v.title,
                "members_for": list(v.members_for),
                "members_against": list(v.members_against),
                "members_abstain": list(v.members_abstain),
                "passed": v.passed,
                "approved_count": v.approved_count,
                "rejected_count": v.rejected_count,
                "abstain_count": v.abstain_count,
                "approval_ratio": v.approval_ratio,
                "evidence": list(v.evidence),
                "note": v.note,
            }
            for v in document.votes
        ],
        "retention_location": document.retention_location,
        "bilingual_note": document.bilingual_note,
        "signature_refusal_note": document.signature_refusal_note,
        "status": document.status,
        "reviewer": document.reviewer,
        "reviewed_at": document.reviewed_at,
    }
