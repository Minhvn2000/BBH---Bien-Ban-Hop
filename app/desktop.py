"""Điểm vào chạy app BBH trên desktop (dev và bản đóng gói).

- Mở server local tại 127.0.0.1, tự chọn cổng trống nếu cổng ưu tiên bận.
- ``--selftest``: kiểm tra nhanh import/static/quyền ghi dữ liệu rồi thoát.
- ``--transcribe ...``: chuyển tiếp sang CLI STT (dùng cho tiến trình con).
"""

from __future__ import annotations

import argparse
import importlib
import os
import shutil
import socket
import sys
import threading
import time
import urllib.request
import webbrowser
from collections.abc import Callable, Sequence
from pathlib import Path

import uvicorn

from app import paths

HOST = "127.0.0.1"
DEFAULT_PORT = 8765
REQUIRED_IMPORTS = (
    "fastapi",
    "uvicorn",
    "faster_whisper",
    "faster_whisper.utils",
    "onnxruntime",
    "docx",
    "app.main",
    "scripts.transcribe",
)
STATIC_FILES = ("index.html", "app.js", "style.css")
VAD_ASSET_NAME = "silero_vad_v6.onnx"
FFMPEG_TOOLS = ("ffmpeg", "ffprobe")


def _configure_stdio() -> None:
    """Ép UTF-8 để log tiếng Việt không làm sập cửa sổ console Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _parse_port(value: str) -> int:
    try:
        port = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Cổng phải là số nguyên.") from exc
    if not 0 <= port <= 65535:
        raise argparse.ArgumentTypeError("Cổng phải trong khoảng 0-65535.")
    return port


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="BBH", description="Biên Bản Họp (BBH) — ứng dụng local")
    parser.add_argument(
        "--port",
        type=_parse_port,
        default=DEFAULT_PORT,
        metavar="CỔNG",
        help="Cổng local (mặc định 8765; nếu bận sẽ tự chọn cổng trống)",
    )
    parser.add_argument("--no-browser", action="store_true", help="Không tự mở trình duyệt")
    parser.add_argument("--selftest", action="store_true", help="Kiểm tra nhanh bản cài rồi thoát")
    return parser


def find_available_port(preferred: int, host: str = HOST) -> int:
    """Trả về cổng ưu tiên nếu bind được, nếu không thì lấy cổng trống bất kỳ."""
    if not 0 <= preferred <= 65535:
        raise ValueError("Cổng phải trong khoảng 0-65535.")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        try:
            probe.bind((host, preferred))
        except OSError:
            if preferred == 0:
                raise
            probe.bind((host, 0))
        return int(probe.getsockname()[1])


def _open_browser_when_ready(url: str, timeout: float = 30.0) -> None:
    """Đợi server local trả lời rồi mở trình duyệt (tối đa ``timeout`` giây)."""
    base_url = url.rstrip("/")
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"{base_url}/api/health", timeout=1) as response:
                if response.status == 200:
                    break
        except Exception:
            time.sleep(0.2)
    webbrowser.open(base_url)


def _start_browser_thread(url: str) -> threading.Thread:
    thread = threading.Thread(target=_open_browser_when_ready, args=(url,), daemon=True)
    thread.start()
    return thread


def run_server(port: int = DEFAULT_PORT, open_browser: bool = True) -> int:
    """Chạy uvicorn local trên 127.0.0.1; trả về mã thoát."""
    from app.main import app

    try:
        selected = find_available_port(port, HOST)
    except OSError as exc:
        print(f"LỖI: không tìm được cổng local: {exc}", file=sys.stderr)
        return 1
    url = f"http://{HOST}:{selected}"
    print(f"BBH đang chạy tại {url} — giữ cửa sổ này mở. Nhấn Ctrl+C để dừng.")
    if open_browser:
        _start_browser_thread(url)
    try:
        uvicorn.run(app, host=HOST, port=selected, log_level="info")
    except KeyboardInterrupt:
        return 0
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else 1
        if code == 0:
            return 0
        print(
            f"LỖI: server local khởi động thất bại (mã {code}). "
            f"Có thể cổng {selected} vừa bị chiếm; hãy chạy lại BBH.",
            file=sys.stderr,
        )
        return 1
    except OSError as exc:
        print(f"LỖI: không chạy được server local: {exc}", file=sys.stderr)
        return 1
    return 0


def run_selftest(
    static_dir: Path | None = None,
    data_dir: Path | None = None,
    importer: Callable[[str], object] = importlib.import_module,
    which: Callable[[str], str | None] = shutil.which,
) -> int:
    """Kiểm tra import, asset runtime, DOCX mẫu, UI và quyền ghi dữ liệu."""
    static_path = static_dir or paths.static_dir()
    data_path = data_dir or paths.data_root()
    failures: list[str] = []
    modules: dict[str, object] = {}

    for module_name in REQUIRED_IMPORTS:
        try:
            modules[module_name] = importer(module_name)
        except Exception as exc:
            failures.append(f"Không import được {module_name}: {type(exc).__name__}: {exc}")

    faster_whisper_utils = modules.get("faster_whisper.utils")
    if faster_whisper_utils is not None:
        try:
            assets_dir = Path(faster_whisper_utils.get_assets_path())  # type: ignore[attr-defined]
            vad_path = assets_dir / VAD_ASSET_NAME
            if not vad_path.is_file():
                failures.append(f"Thiếu asset VAD: {vad_path}")
        except Exception as exc:
            failures.append(f"Không kiểm được asset VAD: {type(exc).__name__}: {exc}")

    docx_module = modules.get("docx")
    if docx_module is not None:
        try:
            docx_module.Document()  # type: ignore[attr-defined]
        except Exception as exc:
            failures.append(f"Không tạo được DOCX từ mẫu mặc định: {type(exc).__name__}: {exc}")

    for name in STATIC_FILES:
        if not (static_path / name).is_file():
            failures.append(f"Thiếu file giao diện: {static_path / name}")

    probe = data_path / f".selftest-{os.getpid()}.tmp"
    try:
        data_path.mkdir(parents=True, exist_ok=True)
        probe.write_text("ok", encoding="utf-8")
    except OSError as exc:
        failures.append(f"Không ghi được vào thư mục dữ liệu {data_path}: {exc}")
    finally:
        try:
            probe.unlink(missing_ok=True)
        except OSError:
            pass

    if failures:
        print("BBH selftest: FAILED")
        for failure in failures:
            print(f"- {failure}")
        return 1

    missing_tools = [tool for tool in FFMPEG_TOOLS if which(tool) is None]
    print("BBH selftest: OK")
    print(f"static_dir={static_path}")
    print(f"data_dir={data_path}")
    if missing_tools:
        print(
            "CẢNH BÁO: thiếu "
            + ", ".join(missing_tools)
            + " trong PATH — chức năng nhận dạng (STT) sẽ không chạy được cho tới khi cài đủ ffmpeg/ffprobe."
        )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    args_list = list(sys.argv[1:] if argv is None else argv)
    _configure_stdio()

    if args_list and args_list[0] == "--transcribe":
        from scripts.transcribe import main as transcribe_main

        return transcribe_main(args_list[1:])

    args = build_parser().parse_args(args_list)
    if args.selftest:
        return run_selftest()
    return run_server(port=args.port, open_browser=not args.no_browser)


if __name__ == "__main__":
    raise SystemExit(main())
