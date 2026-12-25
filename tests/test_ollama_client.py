import json
import unittest
from unittest.mock import patch
from urllib.error import URLError

from app.ollama_client import check_ollama, generate, parse_json_object


class _FakeResponse:
    def __init__(self, payload: dict[str, object]) -> None:
        self._data = json.dumps(payload).encode("utf-8")

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *args: object) -> bool:
        return False

    def read(self) -> bytes:
        return self._data


class OllamaClientTests(unittest.TestCase):
    def test_check_ollama_false_on_connection_error(self) -> None:
        with patch("app.ollama_client.urllib.request.urlopen", side_effect=URLError("nope")):
            ok, models = check_ollama("http://127.0.0.1:11434")
        self.assertFalse(ok)
        self.assertEqual(models, [])

    def test_generate_requests_json_mode_with_low_temperature(self) -> None:
        captured: dict[str, object] = {}

        def fake_urlopen(req, timeout=None):
            captured["body"] = json.loads(req.data.decode("utf-8"))
            return _FakeResponse({"response": '{"meeting_title": "Họp"}'})

        with patch("app.ollama_client.urllib.request.urlopen", side_effect=fake_urlopen):
            raw = generate("qwen2.5:7b-instruct", "prompt")

        self.assertEqual(raw, '{"meeting_title": "Họp"}')
        body = captured["body"]
        self.assertEqual(body["format"], "json")
        self.assertFalse(body["stream"])
        self.assertEqual(body["options"], {"temperature": 0.1})

    def test_generate_can_skip_json_mode(self) -> None:
        captured: dict[str, object] = {}

        def fake_urlopen(req, timeout=None):
            captured["body"] = json.loads(req.data.decode("utf-8"))
            return _FakeResponse({"response": "text"})

        with patch("app.ollama_client.urllib.request.urlopen", side_effect=fake_urlopen):
            generate("qwen2.5:7b-instruct", "prompt", json_mode=False)

        self.assertNotIn("format", captured["body"])

    def test_parse_json_object_handles_markdown_fence(self) -> None:
        raw = '```json\n{"meeting_title": "Họp HĐQT"}\n```'
        self.assertEqual(parse_json_object(raw), {"meeting_title": "Họp HĐQT"})

    def test_parse_json_object_handles_text_around_json(self) -> None:
        raw = 'Kết quả:\n{"agenda": ["Mục 1"]}\nHết.'
        self.assertEqual(parse_json_object(raw), {"agenda": ["Mục 1"]})

    def test_parse_json_object_rejects_invalid_or_non_object(self) -> None:
        self.assertIsNone(parse_json_object("không phải json"))
        self.assertIsNone(parse_json_object("[1, 2, 3]"))
        self.assertIsNone(parse_json_object(""))
        self.assertIsNone(parse_json_object("   "))


if __name__ == "__main__":
    unittest.main()
