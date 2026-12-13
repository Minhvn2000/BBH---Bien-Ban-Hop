"""Stage 4 CLI: nội dung JSON -> file DOCX biên bản.

    .\.venv\Scripts\python.exe scripts\build_docx.py output\bien_ban.json -o output\Bien_ban_hop_HDQT_2026-12-07.docx
    .\.venv\Scripts\python.exe scripts\build_docx.py --print-template
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from bienban.docx_writer import build_meeting_document, save_document
from bienban.format import default_format, validate_format
from bienban.roster import BOARD_MEETING_2026_12_07 as ROSTER
from bienban.serialization import meeting_document_from_dict
from bienban.validation import validate_meeting_document

TEMPLATE = {
    "company_name": "",
    "unit_name": "HỘI ĐỒNG QUẢN TRỊ",
    "doc_number": "",
    "location": "",
    "meeting_date": "07/12/2026",
    "start_time": "",
    "chair": {"name": "Lưu Thị Thùy Trang", "title": "Chủ tịch Hội đồng quản trị", "role_note": "Chủ trì"},
    "secretary": {"name": "Phạm Thị Hồng Ngọc", "title": "Thư ký cuộc họp", "role_note": "Thư ký"},
    "attendees": [],
    "sections": [],
    "conclusions": [],
    "tasks": [],
    "needs_verification": [],
}

MARKER_RE = re.compile(r"\[CẦN XÁC MINH:[^\]]*\]")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Dựng DOCX biên bản từ JSON")
    parser.add_argument("input", nargs="?", help="file JSON nội dung biên bản")
    parser.add_argument("-o", "--output", default="output/bien_ban.docx")
    parser.add_argument("--print-template", action="store_true", help="in JSON mẫu rồi thoát")
    parser.add_argument(
        "--allow-incomplete",
        action="store_true",
        help="vẫn xuất file dù còn lỗi kiểm tra (mặc định: dừng, exit 5)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.print_template:
        print(json.dumps(TEMPLATE, ensure_ascii=False, indent=2))
        return 0

    if not args.input:
        print("LỖI: cần đường dẫn file JSON (hoặc --print-template)", file=sys.stderr)
        return 2

    source = Path(args.input)
    if not source.exists():
        print(f"LỖI: không thấy {source}", file=sys.stderr)
        return 2

    errors = validate_format(default_format())
    if errors:
        print("LỖI thể thức mặc định:", *errors, sep="\n  ", file=sys.stderr)
        return 4

    data = json.loads(source.read_text(encoding="utf-8"))
    meeting = meeting_document_from_dict(data)

    problems = validate_meeting_document(meeting, ROSTER)
    if problems:
        print(f"Có {len(problems)} vấn đề cần xử lý trước khi ban hành:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        if not args.allow_incomplete:
            print("Dừng. Dùng --allow-incomplete nếu muốn xuất bản nháp.", file=sys.stderr)
            return 5

    document = build_meeting_document(meeting)
    target = save_document(document, args.output)

    text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                text += "\n" + cell.text
    markers = sorted(set(MARKER_RE.findall(text)))

    print(f"Đã ghi: {target}")
    if markers:
        print(f"Còn {len(markers)} thông tin cần xác minh trước khi ban hành:")
        for marker in markers:
            print(f"  - {marker}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
