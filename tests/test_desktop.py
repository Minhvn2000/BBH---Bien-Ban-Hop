import contextlib
import io
import socket
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from app import desktop


def _write_static(root: Path, names: tuple[str, ...] = ("index.html", "app.js", "style.css")) -> None:
    root.mkdir(parents=True, exist_ok=True)
    for name in names:
        (root / name).write_text("x", encoding="utf-8")


def _fake_selftest_importer(
    vad_dir: Path,
    *,
    fail_module: str | None = None,
    docx_fail: bool = False,
):
    def importer(name: str) -> object:
        if name == fail_module:
            raise ImportError(f"fake failure: {name}")
        if name == "faster_whisper.utils":
            return SimpleNamespace(get_assets_path=lambda: str(vad_dir))
        if name == "docx":
            def _document() -> object:
                if docx_fail:
                    raise RuntimeError("default template missing")
                return object()

            return SimpleNamespace(Document=_document)
        return object()

    return importer


def _prepare_selftest_dirs(td: str, *, vad: bool = True) -> tuple[Path, Path, Path]:
    static = Path(td) / "static"
    _write_static(static)
    vad_dir = Path(td) / "faster_whisper" / "assets"
    vad_dir.mkdir(parents=True)
    if vad:
        (vad_dir / desktop.VAD_ASSET_NAME).write_bytes(b"fake-vad")
    data = Path(td) / "data"
    return static, vad_dir, data


class TestFindAvailablePort(unittest.TestCase):
    def test_falls_back_when_preferred_port_is_busy(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as busy:
            busy.bind(("127.0.0.1", 0))
            busy.listen(1)
            busy_port = busy.getsockname()[1]
            chosen = desktop.find_available_port(busy_port)
        self.assertNotEqual(chosen, busy_port)
        self.assertGreater(chosen, 0)

    def test_rejects_port_out_of_range(self) -> None:
        with self.assertRaises(ValueError):
            desktop.find_available_port(70000)


class TestRunServer(unittest.TestCase):
    def test_binds_localhost_on_selected_port_without_browser(self) -> None:
        with patch("app.desktop.uvicorn.run") as run, patch(
            "app.desktop.find_available_port", return_value=9123
        ) as find, patch("app.desktop._start_browser_thread") as start, contextlib.redirect_stdout(
            io.StringIO()
        ):
            rc = desktop.run_server(port=8765, open_browser=False)
        self.assertEqual(rc, 0)
        find.assert_called_once_with(8765, "127.0.0.1")
        run.assert_called_once()
        self.assertEqual(run.call_args.kwargs["host"], "127.0.0.1")
        self.assertEqual(run.call_args.kwargs["port"], 9123)
        start.assert_not_called()

    def test_schedules_browser_on_chosen_url(self) -> None:
        with patch("app.desktop.uvicorn.run"), patch(
            "app.desktop.find_available_port", return_value=9123
        ), patch("app.desktop._start_browser_thread") as start, contextlib.redirect_stdout(io.StringIO()):
            rc = desktop.run_server(port=8765, open_browser=True)
        self.assertEqual(rc, 0)
        start.assert_called_once_with("http://127.0.0.1:9123")

    def test_opens_browser_after_health_endpoint_responds(self) -> None:
        response = MagicMock()
        response.status = 200
        response.__enter__.return_value = response
        with patch("app.desktop.urllib.request.urlopen", return_value=response) as urlopen, patch(
            "app.desktop.webbrowser.open"
        ) as browser_open:
            desktop._open_browser_when_ready("http://127.0.0.1:8765", timeout=1.0)
        self.assertIn("/api/health", urlopen.call_args.args[0])
        browser_open.assert_called_once_with("http://127.0.0.1:8765")

    def test_port_selection_error_returns_1_instead_of_crashing(self) -> None:
        stderr = io.StringIO()
        with patch("app.desktop.find_available_port", side_effect=OSError("không bind được")), patch(
            "app.desktop.uvicorn.run"
        ) as run, contextlib.redirect_stderr(stderr):
            rc = desktop.run_server(port=8765, open_browser=False)
        self.assertEqual(rc, 1)
        self.assertIn("không tìm được cổng local", stderr.getvalue())
        run.assert_not_called()

    def test_uvicorn_startup_failure_system_exit_returns_1(self) -> None:
        stderr = io.StringIO()
        with patch("app.desktop.find_available_port", return_value=9123), patch(
            "app.desktop.uvicorn.run", side_effect=SystemExit(1)
        ), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(stderr):
            rc = desktop.run_server(port=8765, open_browser=False)
        self.assertEqual(rc, 1)
        self.assertIn("khởi động thất bại", stderr.getvalue())

    def test_uvicorn_system_exit_zero_returns_0(self) -> None:
        with patch("app.desktop.find_available_port", return_value=9123), patch(
            "app.desktop.uvicorn.run", side_effect=SystemExit(0)
        ), contextlib.redirect_stdout(io.StringIO()):
            rc = desktop.run_server(port=8765, open_browser=False)
        self.assertEqual(rc, 0)


class TestMainDispatch(unittest.TestCase):
    def test_defaults_to_port_8765_and_opens_browser(self) -> None:
        with patch("app.desktop.run_server", return_value=0) as run_server:
            rc = desktop.main([])
        self.assertEqual(rc, 0)
        run_server.assert_called_once_with(port=8765, open_browser=True)

    def test_no_browser_and_port_reach_server(self) -> None:
        with patch("app.desktop.run_server", return_value=3) as run_server:
            rc = desktop.main(["--no-browser", "--port", "9000"])
        self.assertEqual(rc, 3)
        run_server.assert_called_once_with(port=9000, open_browser=False)

    def test_selftest_flag_calls_selftest_instead_of_server(self) -> None:
        with patch("app.desktop.run_selftest", return_value=0) as selftest, patch(
            "app.desktop.run_server"
        ) as run_server:
            rc = desktop.main(["--selftest"])
        self.assertEqual(rc, 0)
        selftest.assert_called_once_with()
        run_server.assert_not_called()

    def test_transcribe_flag_dispatches_remaining_args_to_stt_cli(self) -> None:
        with patch("scripts.transcribe.main", return_value=7) as transcribe_main, patch(
            "app.desktop.run_server"
        ) as run_server:
            rc = desktop.main(["--transcribe", "a.m4a", "--model", "tiny"])
        self.assertEqual(rc, 7)
        transcribe_main.assert_called_once_with(["a.m4a", "--model", "tiny"])
        run_server.assert_not_called()

    def test_invalid_port_exits_with_argparse_error(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as caught:
                desktop.main(["--port", "70000"])
        self.assertEqual(caught.exception.code, 2)


class TestSelfTest(unittest.TestCase):
    def test_ok_checks_imports_assets_static_docx_and_writable_data_dir(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            static, vad_dir, data = _prepare_selftest_dirs(td)
            imported: list[str] = []
            base_importer = _fake_selftest_importer(vad_dir)

            def importer(name: str) -> object:
                imported.append(name)
                return base_importer(name)

            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                rc = desktop.run_selftest(
                    static_dir=static,
                    data_dir=data,
                    importer=importer,
                    which=lambda name: f"C:/tools/{name}.exe",
                )

            self.assertEqual(rc, 0)
            self.assertIn("OK", output.getvalue())
            self.assertNotIn("CẢNH BÁO", output.getvalue())
            for expected in ("faster_whisper", "faster_whisper.utils", "onnxruntime", "docx", "app.main"):
                self.assertIn(expected, imported)
            self.assertTrue(data.is_dir())
            self.assertEqual(list(data.iterdir()), [])

    def test_missing_static_file_fails_with_file_name(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            static = Path(td) / "static"
            _write_static(static, ("index.html", "style.css"))
            vad_dir = Path(td) / "faster_whisper" / "assets"
            vad_dir.mkdir(parents=True)
            (vad_dir / desktop.VAD_ASSET_NAME).write_bytes(b"fake-vad")
            data = Path(td) / "data"
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                rc = desktop.run_selftest(
                    static_dir=static,
                    data_dir=data,
                    importer=_fake_selftest_importer(vad_dir),
                    which=lambda name: name,
                )
            self.assertEqual(rc, 1)
            self.assertIn("app.js", output.getvalue())

    def test_import_failure_fails_with_module_name(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            static, vad_dir, data = _prepare_selftest_dirs(td)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                rc = desktop.run_selftest(
                    static_dir=static,
                    data_dir=data,
                    importer=_fake_selftest_importer(vad_dir, fail_module="faster_whisper"),
                    which=lambda name: name,
                )
            self.assertEqual(rc, 1)
            self.assertIn("faster_whisper", output.getvalue())

    def test_missing_vad_asset_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            static, vad_dir, data = _prepare_selftest_dirs(td, vad=False)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                rc = desktop.run_selftest(
                    static_dir=static,
                    data_dir=data,
                    importer=_fake_selftest_importer(vad_dir),
                    which=lambda name: name,
                )
            self.assertEqual(rc, 1)
            self.assertIn("Thiếu asset VAD", output.getvalue())
            self.assertIn(desktop.VAD_ASSET_NAME, output.getvalue())

    def test_docx_default_template_failure_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            static, vad_dir, data = _prepare_selftest_dirs(td)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                rc = desktop.run_selftest(
                    static_dir=static,
                    data_dir=data,
                    importer=_fake_selftest_importer(vad_dir, docx_fail=True),
                    which=lambda name: name,
                )
            self.assertEqual(rc, 1)
            self.assertIn("mẫu mặc định", output.getvalue())

    def test_missing_ffmpeg_tools_warns_but_still_returns_ok(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            static, vad_dir, data = _prepare_selftest_dirs(td)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                rc = desktop.run_selftest(
                    static_dir=static,
                    data_dir=data,
                    importer=_fake_selftest_importer(vad_dir),
                    which=lambda name: None,
                )
            self.assertEqual(rc, 0)
            text = output.getvalue()
            self.assertIn("BBH selftest: OK", text)
            self.assertIn("CẢNH BÁO", text)
            self.assertIn("ffmpeg", text)
            self.assertIn("ffprobe", text)


if __name__ == "__main__":
    unittest.main()
