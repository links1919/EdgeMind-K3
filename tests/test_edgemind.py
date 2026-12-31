import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

from edgemind import DEFAULT_NOTES, Passage, ask, read_notes, search


class RetrievalTests(unittest.TestCase):
    def test_chinese_and_english(self):
        for question, source, line in [
            ("迁移到 nvme 前要做什么？", "storage.md", 5),
            ("首字延迟怎么测？", "inference.md", 3),
            ("量化格式", "inference.md", 5),
        ]:
            with self.subTest(question=question):
                hits = search(read_notes(DEFAULT_NOTES), question, 1)
                self.assertEqual([(p.source, p.line) for p in hits], [(source, line)])

    def test_no_evidence(self):
        for q in ("新风系统", "!!!", ""):
            self.assertEqual(search(read_notes(DEFAULT_NOTES), q), [])
        self.assertEqual(search([], "笔记"), [])

    def test_windows_and_source_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sub = root / "笔记"
            sub.mkdir()
            text = "# 标题\n\n" + "字" * 479 + "交界位置"
            (sub / "测试.txt").write_text(text, encoding="utf-8-sig")
            (root / ".hidden.md").write_text("交界位置", encoding="utf-8")
            (root / "other.csv").write_text("交界位置", encoding="utf-8")
            hits = search(read_notes(root), "交界位置")
            self.assertEqual([(p.source, p.line) for p in hits], [("笔记/测试.txt", 3)])

    def test_missing_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                list(read_notes(Path(tmp) / "missing"))


class LocalModelTests(unittest.TestCase):
    def test_no_request_without_evidence(self):
        with patch("edgemind.http.client.HTTPConnection") as connection:
            with self.assertRaises(ValueError):
                ask("问题", [], "test", 8080)
            connection.assert_not_called()

    def test_loopback_request(self):
        received = {}

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                received["path"] = self.path
                received["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({"choices": [{"message": {"content": "先备份 [1]"}}]}).encode())

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            server.timeout = 3
            thread = threading.Thread(target=server.handle_request)
            thread.start()
            try:
                hit = Passage("private.txt", 1, "先备份")
                answer = ask("如何迁移？", [hit], "qwen-local", server.server_port)
            finally:
                thread.join()
        self.assertEqual(answer, "先备份 [1]")
        self.assertEqual(received["path"], "/v1/chat/completions")
        body = received["body"]
        self.assertEqual(body["model"], "qwen-local")
        self.assertEqual(json.loads(body["messages"][1]["content"]),
                         {"问题": "如何迁移？", "资料": [{"id": 1, "text": "先备份"}]})

    def test_refuse_redirect(self):
        with patch("edgemind.http.client.HTTPConnection") as connection:
            connection.return_value.getresponse.return_value.status = 302
            with self.assertRaisesRegex(ValueError, "302"):
                ask("问题", [Passage("file.md", 1, "资料")], "test", 8080)
            connection.assert_called_once_with("127.0.0.1", 8080, timeout=120)
            connection.return_value.close.assert_called_once()
