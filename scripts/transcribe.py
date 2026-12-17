"""Stage 2 — chuyển audio thành transcript, CHẠY HOÀN TOÀN LOCAL.

Không gửi dữ liệu ra ngoài. Model được tải về một lần rồi chạy trên CPU/GPU của máy.

Ví dụ:
    .\.venv\Scripts\python.exe scripts\transcribe.py testduan.m4a --model large-v3
    .\.venv\Scripts\python.exe scripts\transcribe.py testduan.m4a --duration 300 --start 0

Bản ghi thô (raw) không bao giờ bị ghi đè: nếu file đã tồn tại, script dừng.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Console Windows mặc định cp1252 -> ép UTF-8 để log tiếng Việt không làm sập script.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from bienban.media import ffmpeg_extract_args, probe
from bienban.timecode import format_hms_ms


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Speech-to-text local cho cuộc họp HĐQT")
    parser.add_argument("audio", help="đường dẫn file audio")
    parser.add_argument("--model", default="large-v3", help="model Whisper (mặc định: large-v3)")
    parser.add_argument("--language", default="vi", help="mã ngôn ngữ (mặc định: vi)")
    parser.add_argument("--device", default="cpu", help="cpu hoặc cuda")
    parser.add_argument("--compute-type", default="int8", help="int8, float16, int8_float16...")
    parser.add_argument("--cpu-threads", type=int, default=4, help="số luồng CPU (mặc định: 4; large-v3 với 12 luồng bị chết không báo lỗi)")
    parser.add_argument("--beam-size", type=int, default=5)
    parser.add_argument("--output-dir", default="transcripts")
    parser.add_argument("--start", type=float, default=0.0, help="giây bắt đầu (để chạy thử một đoạn)")
    parser.add_argument("--duration", type=float, default=None, help="độ dài đoạn chạy thử (giây)")
    parser.add_argument("--no-vad", action="store_true", help="tắt lọc khoảng lặng")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    source = Path(args.audio)
    if not source.exists():
        print(f"LỖI: không thấy file {source}", file=sys.stderr)
        return 2

    info = probe(source)
    print(f"Audio: {source}")
    print(
        f"  thời lượng {info.duration_seconds / 60:.1f} phút | {info.codec} | "
        f"{info.sample_rate} Hz | {info.channels} kênh | bitrate {info.bit_rate or '?'} bps"
    )
    if info.is_low_bitrate:
        print("  CẢNH BÁO: bitrate thấp (<96 kbps) — độ chính xác có thể giảm, nên kiểm tra kỹ.")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = source.stem if args.duration is None and not args.start else f"{source.stem}_{int(args.start)}s_{int(args.duration or 0)}s"
    json_path = output_dir / f"{stem}.raw.json"
    text_path = output_dir / f"{stem}.raw.txt"

    for path in (json_path, text_path):
        if path.exists():
            print(f"LỖI: {path} đã tồn tại. Bản ghi thô là bất biến — dùng tên khác.", file=sys.stderr)
            return 3

    target = str(source)
    if args.duration is not None:
        sample_wav = output_dir / f"_sample_{stem}.wav"
        print(f"Cắt đoạn thử {args.duration:g}s từ {args.start:g}s -> {sample_wav}")
        subprocess.run(
            ffmpeg_extract_args(str(source), str(sample_wav), start=args.start, duration=args.duration),
            check=True,
        )
        target = str(sample_wav)

    from faster_whisper import WhisperModel

    print(f"Nạp model {args.model} ({args.device}/{args.compute_type})...")
    model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type, cpu_threads=args.cpu_threads)

    print("Bắt đầu nhận dạng...")
    started = time.perf_counter()
    segments_iter, transcription_info = model.transcribe(
        target,
        language=args.language,
        beam_size=args.beam_size,
        vad_filter=not args.no_vad,
        vad_parameters={"min_silence_duration_ms": 500},
        condition_on_previous_text=False,
    )

    offset = args.start
    records = []
    text_lines = []
    last_report = 0.0
    for index, segment in enumerate(segments_iter, start=1):
        start = segment.start + offset
        end = segment.end + offset
        text = segment.text.strip()
        if not text:
            continue
        records.append({"id": index, "start": round(start, 3), "end": round(end, 3), "text": text, "speaker": None})
        text_lines.append(f"[{format_hms_ms(start)}] {text}")

        if end - last_report >= 120:
            elapsed = time.perf_counter() - started
            print(f"  ... {format_hms_ms(end)} / {format_hms_ms(offset + (args.duration or info.duration_seconds))}"
                  f"  ({elapsed:.0f}s trôi qua)")
            last_report = end

    elapsed = time.perf_counter() - started
    payload = {
        "source": str(source),
        "model": args.model,
        "language": transcription_info.language,
        "language_probability": round(transcription_info.language_probability, 4),
        "duration_seconds": info.duration_seconds,
        "segment_count": len(records),
        "elapsed_seconds": round(elapsed, 1),
        "segments": records,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    text_path.write_text("\n".join(text_lines) + "\n", encoding="utf-8")

    print(f"Xong sau {elapsed / 60:.1f} phút. {len(records)} đoạn.")
    print(f"  -> {json_path}")
    print(f"  -> {text_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
