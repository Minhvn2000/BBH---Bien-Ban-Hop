"""Render transcript thành văn bản có timestamp, và parse ngược lại.

Đầu ra của ``render_transcript`` là định dạng đầu vào cho prompt Stage 3:

    [HH:MM:SS.mmm] Tên người nói: nội dung
"""

from __future__ import annotations

import re

from .roster import Roster
from .schema import TranscriptSegment
from .timecode import format_hms_ms, parse_hms

UNKNOWN_SPEAKER = "Không xác định"
NEEDS_VERIFICATION = "[CẦN XÁC MINH: người phát biểu]"

_LINE_RE = re.compile(r"^\[(?P<time>[0-9:.]+)\]\s*(?P<speaker>[^:]*):\s?(?P<text>.*)$")


def render_transcript(segments: list[TranscriptSegment], roster: Roster) -> str:
    """Mỗi đoạn thành một dòng, giữ nguyên thứ tự đầu vào."""
    lines = []
    for segment in segments:
        member = roster.resolve_speaker(segment.speaker)
        if member is not None:
            speaker = member.name
        elif segment.speaker:
            speaker = segment.speaker
        else:
            speaker = UNKNOWN_SPEAKER

        line = f"[{format_hms_ms(segment.start_seconds)}] {speaker}: {segment.text}"
        if member is None:
            line += f" {NEEDS_VERIFICATION}"
        lines.append(line)

    return "".join(line + "\n" for line in lines)


def parse_transcript(text: str) -> list[TranscriptSegment]:
    """Parse ngược định dạng render; báo lỗi kèm số dòng nếu sai định dạng."""
    segments: list[TranscriptSegment] = []
    for number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.rstrip()
        if not line.strip():
            continue
        match = _LINE_RE.match(line)
        if not match:
            raise ValueError(f"dòng {number}: không đúng định dạng transcript: {line!r}")
        try:
            start = parse_hms(match.group("time"))
        except ValueError as exc:
            raise ValueError(f"dòng {number}: timestamp không hợp lệ: {line!r}") from exc
        segments.append(
            TranscriptSegment(
                start_seconds=start,
                end_seconds=start,
                text=match.group("text").strip(),
                speaker=match.group("speaker").strip() or None,
            )
        )
    return segments


def split_by_window(
    segments: list[TranscriptSegment], window_seconds: float
) -> list[list[TranscriptSegment]]:
    """Chia transcript theo cửa sổ thời gian, giữ nguyên thứ tự và không mất đoạn.

    Đoạn được xếp vào cửa sổ theo ``start_seconds``. Dùng để đọc/tổng hợp theo
    từng khối thay vì nạp cả 2 giờ vào một lần.
    """
    if window_seconds <= 0:
        raise ValueError("window_seconds must be positive")
    if not segments:
        return []

    windows: dict[int, list[TranscriptSegment]] = {}
    for segment in segments:
        index = int(segment.start_seconds // window_seconds)
        windows.setdefault(index, []).append(segment)
    return [windows[index] for index in sorted(windows)]
