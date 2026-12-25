import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


class HealthApiTests(unittest.TestCase):
    def test_health_reports_no_ai_when_ollama_missing(self) -> None:
        with patch("app.main.check_ollama", return_value=(False, [])), patch(
            "app.main.shutil.which", side_effect=lambda name: "C:/tools/ffmpeg.exe" if name == "ffmpeg" else None
        ):
            client = TestClient(app)
            res = client.get("/api/health")

        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertTrue(body["ok"])
        self.assertTrue(body["ffmpeg"])
        self.assertFalse(body["ollama"])
        self.assertTrue(body["mode_no_ai"])
        self.assertEqual(body["ollama_models"], [])


class TranscribeJobApiTests(unittest.TestCase):
    def test_transcribe_rejects_second_job_while_running(self) -> None:
        client = TestClient(app)
        with patch("app.main.job_manager.start_transcribe", side_effect=RuntimeError("Đang có phiên nhận dạng chạy.")):
            res = client.post(
                "/api/transcribe",
                files={"file": ("meeting.m4a", io.BytesIO(b"fake-audio"), "audio/mp4")},
                data={"model": "large-v3"},
            )
        self.assertEqual(res.status_code, 409)
        self.assertIn("Đang có phiên nhận dạng chạy", res.json()["detail"])

    def test_transcribe_sanitizes_windows_illegal_filename_chars(self) -> None:
        client = TestClient(app)
        with tempfile.TemporaryDirectory() as td:
            uploads = Path(td)
            with patch("app.main.UPLOADS_DIR", uploads), patch(
                "app.main.job_manager.start_transcribe", return_value="job1"
            ) as start:
                res = client.post(
                    "/api/transcribe",
                    files={"file": ('bad?name:"x".m4a', io.BytesIO(b"fake-audio"), "audio/mp4")},
                    data={"model": "large-v3"},
                )
        self.assertEqual(res.status_code, 200)
        saved_path = start.call_args.args[0]
        self.assertNotIn("?", saved_path.name)
        self.assertNotIn(":", saved_path.name)
        self.assertNotIn('"', saved_path.name)

    def test_job_status_returns_done_and_raw_path(self) -> None:
        client = TestClient(app)
        fake = {"status": "done", "log_tail": "ok", "raw_json": "transcripts/meeting.raw.json", "error": None}
        with patch("app.main.job_manager.get_status", return_value=fake):
            res = client.get("/api/jobs/abc123")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["status"], "done")
        self.assertEqual(body["raw_json"], "transcripts/meeting.raw.json")


class SummarizeApiTests(unittest.TestCase):
    def test_summarize_returns_503_when_no_ollama(self) -> None:
        client = TestClient(app)
        with patch("app.main.check_ollama", return_value=(False, [])):
            res = client.post("/api/summarize", json={"model": "qwen2.5:7b", "transcript_text": "hello"})
        self.assertEqual(res.status_code, 503)
        self.assertIn("Ollama", res.json()["detail"])

    def test_summarize_accepts_json_wrapped_in_markdown_fence(self) -> None:
        client = TestClient(app)
        fenced = '```json\n{"meeting_title": "Họp HĐQT", "participants": [], "needs_review": ["x"]}\n```'
        with patch("app.main.check_ollama", return_value=(True, ["qwen2.5:7b-instruct"])), patch(
            "app.main.ollama_client.generate", return_value=fenced
        ):
            res = client.post(
                "/api/summarize",
                json={"model": "qwen2.5:7b-instruct", "transcript_text": "[00:00:00.0-00:00:01.0] Không xác định: xin chào"},
            )
        self.assertEqual(res.status_code, 200)
        draft = res.json()["draft"]
        self.assertEqual(draft["meeting_title"], "Họp HĐQT")
        self.assertNotIn("parse_error", draft)

    def test_summarize_invalid_json_returns_clear_parse_error(self) -> None:
        client = TestClient(app)
        with patch("app.main.check_ollama", return_value=(True, ["qwen2.5:7b-instruct"])), patch(
            "app.main.ollama_client.generate", return_value="Xin lỗi, tôi không thể trả lời."
        ):
            res = client.post("/api/summarize", json={"model": "qwen2.5:7b-instruct", "transcript_text": "x"})
        self.assertEqual(res.status_code, 200)
        draft = res.json()["draft"]
        self.assertEqual(draft["raw_text"], "Xin lỗi, tôi không thể trả lời.")
        self.assertIn("JSON", draft["parse_error"])
        self.assertIn("Diễn biến thảo luận", draft["parse_error"])


class IndexUiTests(unittest.TestCase):
    def test_index_serves_html(self) -> None:
        client = TestClient(app)
        res = client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("Biên Bản Họp (BBH)", res.text)

    def test_index_uses_model_dropdown_and_clear_ai_draft_label(self) -> None:
        client = TestClient(app)
        res = client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn('<select id="ollamaModel"></select>', res.text)
        self.assertIn("AI điền nháp biểu mẫu", res.text)
        self.assertNotIn("AI tóm tắt nháp", res.text)


class ExportDocxApiTests(unittest.TestCase):
    def test_export_docx_creates_draft_file(self) -> None:
        client = TestClient(app)
        payload = {
            "company_name": "Công ty ABC",
            "meeting_date": "07/12/2026",
            "doc_number": "01/BB-HDQT",
            "location": "Hà Nội",
            "chair": {"name": "Chủ trì", "title": "CT"},
            "secretary": {"name": "Thư ký", "title": "TK"},
            "attendees": [{"name": "Chủ trì"}, {"name": "Thư ký"}],
            "sections": [{"heading": "Thảo luận", "paragraphs": ["Nội dung"]}],
            "conclusions": [],
            "tasks": [],
            "needs_verification": ["Cần xác minh X"],
        }
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            with patch("app.main.OUTPUT_DIR", out):
                res = client.post("/api/export-docx", json={"filename": "bien_ban", "document": payload})
            self.assertEqual(res.status_code, 200)
            body = res.json()
            self.assertTrue(body["saved"].endswith("_draft.docx"))
            self.assertTrue((out / "bien_ban_draft.docx").exists())
            self.assertIsInstance(body["warnings"], list)

    def test_export_docx_contains_draft_label_in_content(self) -> None:
        client = TestClient(app)
        payload = {
            "company_name": "Công ty ABC",
            "meeting_date": "07/12/2026",
            "doc_number": "01/BB-HDQT",
            "location": "Hà Nội",
            "chair": {"name": "Chủ trì", "title": "CT"},
            "secretary": {"name": "Thư ký", "title": "TK"},
            "attendees": [{"name": "Chủ trì"}],
            "sections": [{"heading": "Thảo luận", "paragraphs": ["Nội dung"]}],
            "conclusions": [],
            "tasks": [],
            "needs_verification": [],
        }
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            with patch("app.main.OUTPUT_DIR", out):
                res = client.post("/api/export-docx", json={"filename": "bb", "document": payload})
            self.assertEqual(res.status_code, 200)
            from docx import Document
            doc = Document(out / "bb_draft.docx")
            texts = [p.text.upper() for p in doc.paragraphs]
            self.assertTrue(any("BẢN NHÁP" in t or "BAN NHAP" in t for t in texts))

    def test_export_forces_draft_status(self) -> None:
        client = TestClient(app)
        payload = {
            "company_name": "A",
            "meeting_date": "01/01/2026",
            "doc_number": "01",
            "location": "HN",
            "chair": {"name": "A"},
            "secretary": {"name": "B"},
            "attendees": [{"name": "A"}],
            "sections": [{"heading": "H", "paragraphs": ["x"]}],
            "conclusions": [],
            "tasks": [],
            "needs_verification": [],
            "status": "final",
            "reviewer": "X",
            "reviewed_at": "today",
        }
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            with patch("app.main.OUTPUT_DIR", out):
                res = client.post("/api/export-docx", json={"filename": "bb", "document": payload})
            self.assertEqual(res.status_code, 200)
            from docx import Document
            doc = Document(out / "bb_draft.docx")
            texts = [p.text.upper() for p in doc.paragraphs]
            self.assertTrue(any("BẢN NHÁP" in t or "BAN NHAP" in t for t in texts))
            self.assertFalse(any("BẢN CHÍNH THỨC" in t for t in texts))

    def test_export_docx_sanitizes_filename(self) -> None:
        client = TestClient(app)
        payload = {"company_name": "A", "meeting_date": "01/01/2026"}
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            with patch("app.main.OUTPUT_DIR", out):
                res = client.post("/api/export-docx", json={"filename": "../../evil", "document": payload})
            self.assertEqual(res.status_code, 200)
            saved = Path(res.json()["saved"])
            self.assertEqual(saved.name, "evil_draft.docx")
            self.assertTrue((out / "evil_draft.docx").exists())


class TranscriptApiTests(unittest.TestCase):
    def test_save_reviewed_writes_separate_file_and_keeps_raw(self) -> None:
        client = TestClient(app)
        with tempfile.TemporaryDirectory() as td:
            transcripts = Path(td)
            raw = transcripts / "meeting.raw.json"
            raw.write_text(json.dumps({"segments": [{"start": 0.0, "end": 1.0, "text": "xin chao", "speaker": None}]}), encoding="utf-8")
            with patch("app.main.TRANSCRIPTS_DIR", transcripts):
                res = client.post(
                    "/api/transcript/reviewed",
                    json={"source_raw": "meeting.raw.json", "segments": [{"start": 0.0, "end": 1.0, "text": "sua", "speaker": "A"}]},
                )
            self.assertEqual(res.status_code, 200)
            saved = transcripts / "meeting.reviewed.json"
            self.assertTrue(saved.exists())
            self.assertEqual(json.loads(raw.read_text(encoding="utf-8"))["segments"][0]["text"], "xin chao")
            self.assertEqual(json.loads(saved.read_text(encoding="utf-8"))["segments"][0]["text"], "sua")

    def test_transcript_path_outside_transcripts_rejected(self) -> None:
        client = TestClient(app)
        with tempfile.TemporaryDirectory() as td:
            with patch("app.main.TRANSCRIPTS_DIR", Path(td)):
                res = client.get("/api/transcript", params={"path": "../secrets.raw.json"})
        self.assertEqual(res.status_code, 400)


if __name__ == "__main__":
    unittest.main()
