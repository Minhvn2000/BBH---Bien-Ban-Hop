"""Chia audio thành đoạn có overlap để transcription không mất nội dung.

Chỉ lập kế hoạch (toán học, thuần Python). Việc cắt file thật do ffmpeg đảm
nhận ở lớp khác, để phần này test được mà không cần audio.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    """Một đoạn audio, đơn vị giây."""

    start: float
    end: float

    @property
    def duration(self) -> float:
        return self.end - self.start


def plan_chunks(total_seconds: float, chunk_seconds: float, overlap_seconds: float) -> list[Chunk]:
    """Chia ``[0, total_seconds)`` thành các đoạn dài tối đa ``chunk_seconds``.

    Hai đoạn liền nhau chồng lấn đúng ``overlap_seconds`` để không rơi chữ ở
    ranh giới. Đoạn cuối kết thúc đúng tại ``total_seconds``.
    """
    if total_seconds < 0:
        raise ValueError("total_seconds must be non-negative")
    if chunk_seconds <= 0:
        raise ValueError("chunk_seconds must be positive")
    if overlap_seconds < 0:
        raise ValueError("overlap_seconds must be non-negative")
    if overlap_seconds >= chunk_seconds:
        raise ValueError("overlap_seconds must be smaller than chunk_seconds")
    if total_seconds == 0:
        return []

    step = chunk_seconds - overlap_seconds
    chunks: list[Chunk] = []
    start = 0.0
    while start < total_seconds:
        end = min(start + chunk_seconds, total_seconds)
        chunks.append(Chunk(start=start, end=end))
        if end >= total_seconds:
            break
        start += step
    return chunks
