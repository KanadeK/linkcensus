import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from linkcensus.audit import FetchResult, _fetch, audit_entries
from linkcensus.model import Entry


class AuditTests(unittest.TestCase):
    def test_real_http_fetch_follows_a_redirect_within_the_bound(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                self.send_response(200)
                self.end_headers()

            def do_HEAD(self) -> None:  # noqa: N802
                if self.path == "/redirect":
                    self.send_response(302)
                    self.send_header("Location", "/ok")
                    self.end_headers()
                    return
                if self.path == "/missing":
                    self.send_response(404)
                    self.end_headers()
                    return
                self.send_response(200)
                self.end_headers()

            def log_message(self, format: str, *args: object) -> None:
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = _fetch(f"http://127.0.0.1:{server.server_port}/redirect", 2)
        finally:
            server.shutdown()
            thread.join()
            server.server_close()

        self.assertEqual(result.http_status, 200)
        self.assertEqual(result.redirects, 1)

    def test_real_http_fetch_preserves_an_http_error_status(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_HEAD(self) -> None:  # noqa: N802
                self.send_response(404)
                self.end_headers()

            def log_message(self, format: str, *args: object) -> None:
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = _fetch(f"http://127.0.0.1:{server.server_port}/missing", 2)
        finally:
            server.shutdown()
            thread.join()
            server.server_close()

        self.assertEqual(result.http_status, 404)
        self.assertEqual(result.redirects, 0)

    def test_audit_is_opt_in_and_returns_success_and_network_failure_details(self) -> None:
        entries = [
            Entry("links.txt", 1, "Good", "", "https://good.example"),
            Entry("links.txt", 2, "Bad", "", "https://bad.example"),
            Entry("links.txt", 3, "Broken", "", "not a URL"),
        ]
        calls: list[str] = []

        def fake_fetcher(url: str, timeout: float) -> FetchResult:
            calls.append(url)
            if url == "https://bad.example/":
                raise TimeoutError("timed out")
            return FetchResult(200, url, 0)

        results = audit_entries(entries, timeout=2.5, workers=2, fetcher=fake_fetcher)

        self.assertEqual(sorted(calls), ["https://bad.example/", "https://good.example/"])
        self.assertEqual(results[0], {"status": "ok", "http_status": 200, "final_url": "https://good.example/", "redirects": 0, "error": None})
        self.assertEqual(results[1]["status"], "network_error")
        self.assertEqual(results[1]["error"], "timed out")
        self.assertNotIn(2, results)

    def test_audit_rejects_unbounded_options(self) -> None:
        with self.assertRaisesRegex(ValueError, "workers"):
            audit_entries([], timeout=1, workers=0)
        with self.assertRaisesRegex(ValueError, "timeout"):
            audit_entries([], timeout=0, workers=1)
