"""Smoke test bản BBH đã đóng gói (one-folder).

Chỉ dùng thư viện chuẩn + ``app.paths`` (không gọi mạng ngoài 127.0.0.1):
- kiểm tra dispatch ``--transcribe`` khi thiếu file (exit 2, không tải model);
- mở server local, kiểm ``/api/health``, giao diện và JS tĩnh;
- xuất thử một DOCX nháp, xác nhận file có nhãn BẢN NHÁP và dọn sạch output thử.

Chạy: ``python packaging/smoke_bundle.py dist/BBH/BBH.exe``
"""

from __future__ import annotations

import json
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.paths import user_data_root  # noqa: E402

SMOKE_DOCUMENT = {
    "company_name": "Công ty thử nghiệm",
    "meeting_date": "01/01/2026",
    "doc_number": "01/SMOKE",
    "location": "Phòng họp thử nghiệm",
    "chair": {"name": "Chủ trì thử nghiệm", "title": "Chủ tịch"},
    "secretary": {"name": "Thư ký thử nghiệm", "title": "Thư ký"},
    "attendees": [{"name": "Chủ trì thử nghiệm"}, {"name": "Thư ký thử nghiệm"}],
    "sections": [{"heading": "Nội dung thử nghiệm", "paragraphs": ["Đoạn kiểm tra xuất DOCX nháp."]}],
    "conclusions": [],
    "tasks": [],
    "needs_verification": ["Đây là dữ liệu smoke test, không phải biên bản thật."],
}


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _request_json(url: str, payload: dict[str, object] | None = None, timeout: float = 30.0) -> tuple[int, dict[str, object]]:
    data = None
    headers: dict[str, str] = {}
    method = "GET"
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
        method = "POST"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return int(response.status), json.loads(response.read().decode("utf-8"))


def _request_text(url: str, timeout: float = 10.0) -> tuple[int, str]:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return int(response.status), response.read().decode("utf-8")


def _wait_for_health(base_url: str, proc: subprocess.Popen[bytes], timeout: float = 45.0) -> dict[str, object]:
    deadline = time.monotonic() + timeout
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"server thoát sớm với mã {proc.returncode}")
        try:
            status, body = _request_json(f"{base_url}/api/health", timeout=3.0)
            if status == 200:
                return body
        except Exception as exc:  # server chưa kịp lắng nghe
            last_error = exc
        time.sleep(0.3)
    raise RuntimeError(f"hết thời gian chờ /api/health: {last_error}")


def _stop_process(proc: subprocess.Popen[bytes]) -> None:
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=10)


def _check_transcribe_dispatch(exe: Path, tmp_dir: Path) -> None:
    missing_audio = tmp_dir / "khong_ton_tai.wav"
    result = subprocess.run(
        [str(exe), "--transcribe", str(missing_audio), "--output-dir", str(tmp_dir / "out")],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    combined = f"{result.stdout}\n{result.stderr}".lower()
    if result.returncode != 2 or "không thấy file" not in combined:
        raise RuntimeError(
            f"--transcribe thiếu file phải trả mã 2 và báo 'không thấy file'; "
            f"nhận mã {result.returncode}: {combined[-500:]}"
        )


def _extract_docx_text(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml").decode("utf-8")
    return "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", xml))


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    exe = Path(args[0] if args else ROOT / "dist" / "BBH" / "BBH.exe").resolve()
    if not exe.is_file():
        print(f"BBH smoke: FAILED — không thấy {exe}", file=sys.stderr)
        return 2

    data_dir = user_data_root()
    filename = f"smoke_{uuid.uuid4().hex[:8]}"
    output_path = data_dir / "output" / f"{filename}_draft.docx"
    failed = False

    try:
        with tempfile.TemporaryDirectory(prefix="bbh-smoke-") as td:
            tmp_dir = Path(td)
            _check_transcribe_dispatch(exe, tmp_dir)
            print("transcribe_dispatch: OK")

            port = _free_port()
            base_url = f"http://127.0.0.1:{port}"
            log_path = tmp_dir / "server.log"
            proc: subprocess.Popen[bytes] | None = None
            try:
                with log_path.open("wb") as log_file:
                    proc = subprocess.Popen(
                        [str(exe), "--no-browser", "--port", str(port)],
                        stdout=log_file,
                        stderr=subprocess.STDOUT,
                    )
                    health = _wait_for_health(base_url, proc)
                    if not health.get("ok"):
                        raise RuntimeError(f"/api/health không ok: {health}")

                    status, index = _request_text(f"{base_url}/")
                    if status != 200 or "Biên Bản Họp (BBH)" not in index:
                        raise RuntimeError("trang chủ không đúng nội dung BBH")
                    status, js = _request_text(f"{base_url}/static/app.js")
                    if status != 200 or len(js) < 100:
                        raise RuntimeError("không tải được /static/app.js")

                    status, export_body = _request_json(
                        f"{base_url}/api/export-docx",
                        payload={"filename": filename, "document": SMOKE_DOCUMENT},
                    )
                    if status != 200 or not str(export_body.get("saved", "")).endswith("_draft.docx"):
                        raise RuntimeError(f"export DOCX thất bại: {status} {export_body}")
                    if not output_path.is_file():
                        raise RuntimeError(f"không thấy file DOCX nháp: {output_path}")
                    text = _extract_docx_text(output_path).upper()
                    if "BẢN NHÁP" not in text or "BẢN CHÍNH THỨC" in text:
                        raise RuntimeError("DOCX xuất ra thiếu nhãn BẢN NHÁP hoặc có nhãn chính thức")

                    print("server_health: OK")
                    print("static_ui: OK")
                    print("export_docx: OK (draft label verified)")
            except Exception as exc:
                failed = True
                print(f"BBH smoke: FAILED — {exc}", file=sys.stderr)
            finally:
                if proc is not None:
                    _stop_process(proc)

            if failed and log_path.exists():
                tail = log_path.read_text(encoding="utf-8", errors="replace")[-2000:]
                if tail.strip():
                    print("--- server log (tail) ---", file=sys.stderr)
                    print(tail, file=sys.stderr)
    except Exception as exc:
        failed = True
        print(f"BBH smoke: FAILED — {exc}", file=sys.stderr)
    finally:
        try:
            output_path.unlink(missing_ok=True)
        except OSError as exc:
            print(f"BBH smoke: cảnh báo dọn output thử: {exc}", file=sys.stderr)

    if failed:
        return 1
    print("BBH smoke: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
