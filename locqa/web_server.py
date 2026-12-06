"""
Lightweight web server for Qazaq Loc QA dashboard.
Provides REST API endpoints for evaluating files/words and serves the web frontend.
"""

import http.server
import json
import os
import sys
import urllib.parse
from typing import Dict, Any

from .universal_reader import UniversalReader
from .slang_analyzer import SlangAnalyzer
from .glossary import Glossary
from .parser import ARBParser


WEB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "web")


class QALocalHandler(http.server.SimpleHTTPRequestHandler):
    """Custom HTTP handler serving web app and handling evaluation API requests."""

    glossary: Optional[Glossary] = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    @classmethod
    def get_glossary(cls) -> Optional[Glossary]:
        if cls.glossary is None:
            gloss_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "glossary.csv")
            if os.path.exists(gloss_path):
                cls.glossary = Glossary()
                cls.glossary.load_csv(gloss_path)
        return cls.glossary

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == "/api/slang":
            catalog = SlangAnalyzer.get_catalog()
            self._send_json(catalog)
            return

        if parsed.path == "/api/sample":
            query = urllib.parse.parse_qs(parsed.query)
            lang = query.get("lang", ["kk"])[0]

            arb_name = "intl_uz.arb" if lang == "uz" else "intl_kk.arb"
            sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), arb_name)

            if os.path.exists(sample_path):
                with open(sample_path, "r", encoding="utf-8") as f:
                    content = f.read()
                self._send_json({"filename": arb_name, "content": content, "lang": lang})
            else:
                self._send_json({"error": "Sample file not found"}, status=404)
            return

        # Serve frontend index
        if parsed.path in ["/", "/index.html"]:
            self.path = "/index.html"
            return super().do_GET()

        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == "/api/evaluate":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8")
            try:
                data = json.loads(body)
                content = data.get("content", "")
                filename = data.get("filename", "")
                lang = data.get("lang", "kk")

                sources, targets = UniversalReader.parse_content(content, filename=filename, default_lang=lang)

                # If single file / direct text and RU source available
                if not sources and targets:
                    sources = targets

                glossary = self.get_glossary()
                report = UniversalReader.evaluate(sources, targets, lang=lang, glossary=glossary)
                self._send_json(report)
            except Exception as e:
                self._send_json({"error": str(e)}, status=500)
            return

        self.send_error(404, "Endpoint not found")

    def _send_json(self, data: Any, status: int = 200) -> None:
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(payload)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()


def run_server(port: int = 8080) -> None:
    """Runs local web server on specified port."""
    server_address = ("127.0.0.1", port)
    httpd = http.server.HTTPServer(server_address, QALocalHandler)
    print(f"[+] Qazaq Loc QA Web Dashboard running at: http://127.0.0.1:{port}/")
    print("    Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Server stopped.")


Optional = object
