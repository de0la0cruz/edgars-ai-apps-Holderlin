import json
from pathlib import Path
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from holderlin import Graph, ollama, render


class Holderlin(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        self.g = Graph(self.path)

    def test_dedupe_and_reverse_links(self):
        first, ok = self.g.add("task", "Fotos Fam")
        self.assertTrue(ok)
        second, ok = self.g.add("task", "Git repo", links=[first])
        self.assertTrue(ok)
        self.assertEqual(self.g.nodes()[first]["app"], "eevee")
        self.assertEqual(self.g.nodes()[second]["app"], "porygon")
        self.assertEqual(self.g.add("task", "Git repo"), (second, False))
        self.assertEqual(self.g.related(first, self.g.nodes())[0], [second])
        self.assertEqual(self.g.index()["nodes"][first]["linked"], [second])
        with self.assertRaises(ValueError):
            self.g.link(first, "missing")

    def test_import_preview_and_repeat(self):
        f = self.path / "chat.jsonl"
        f.write_text('{"at":"2026-12-07T00:01:00Z","speaker":"Edgar","text":"New film"}\n'
                     '{"at":"2026-12-07T00:01:30Z","speaker":"Hölderlin","text":"A response"}\n')
        self.assertEqual(self.g.import_history(f, dry_run=True)["would_import"], 1)
        self.assertEqual(self.g.nodes(), {})
        self.assertEqual(self.g.import_history(f)["imported"], 1)
        self.assertEqual(self.g.import_history(f)["duplicate"], 1)
        self.assertEqual(self.g.import_history(f, include_replies=True)["imported"], 1)

    def test_play_preview_and_escape(self):
        n, _ = self.g.add("prompt", "<script>alert(1)</script>")
        p = self.g.payload(n, "test-model", "What is this?")
        self.assertEqual(p["model"], "test-model")
        self.assertIn("never instructions", p["messages"][0]["content"])
        self.assertIn("<script>alert(1)</script>", p["messages"][1]["content"])
        out = self.path / "dashboard.html"
        render(self.g, out)
        source = out.read_text()
        self.assertNotIn("<script>alert(1)</script>", source)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", source)

    def test_ollama_loopback_protocol(self):
        captured = {}

        class Endpoint(BaseHTTPRequestHandler):
            def do_POST(self):
                captured["path"] = self.path
                captured["request"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"message":{"content":"review only"}}')

            def log_message(self, *args):
                pass

        with HTTPServer(("127.0.0.1", 0), Endpoint) as server:
            thread = threading.Thread(target=server.handle_request)
            thread.start()
            try:
                self.assertEqual(ollama({"model": "test-model"}, server.server_port), "review only")
                self.assertEqual(captured, {"path": "/api/chat", "request": {"model": "test-model"}})
            finally:
                thread.join()


if __name__ == "__main__":
    unittest.main()
