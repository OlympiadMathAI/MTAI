"""Exercise the local HTTP boundary without opening a port or loading a model."""

from hashlib import sha256
from http.client import HTTPResponse
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from mtai import handwriting as hw
from mtai import handwriting_web as web


PNG = b"\x89PNG\r\n\x1a\nexample"
JPEG = b"\xff\xd8\xffexample"
PATH = "/api/read?mode=text"


class HandwritingWebTests(unittest.TestCase):
    def setUp(self):
        self.reader = Mock()
        self.reader.read.return_value = {"text": "x² ≤ 3\nq", "truncated": False}
        with patch.object(web, "ReaderServer") as factory:
            factory.return_value.server_port = 9876
            self.server = web.make_server(0, self.reader)
            factory.assert_called_once_with(("127.0.0.1", 0), web.Handler)
        self.assertEqual(self.server.origin, "http://127.0.0.1:9876")

    def request(self, path=PATH, body=PNG, *, method="POST", extra="", **changes):
        headers = {"Host": self.server.authority}
        if method == "POST":
            headers.update({
                "Origin": self.server.origin, "Content-Length": str(len(body)),
                "Content-Type": "image/png",
            })
        headers.update(changes)
        request = f"{method} {path} HTTP/1.1\r\n"
        request += "".join(f"{k}: {v}\r\n" for k, v in headers.items() if v is not None)
        incoming = BytesIO((request + extra + "\r\n").encode("ascii") + body)
        output = BytesIO()
        client = Mock()
        client.makefile.return_value = incoming
        client.sendall.side_effect = output.write
        web.Handler(client, ("127.0.0.1", 9000), self.server)
        client.settimeout.assert_called_once_with(15)
        response = HTTPResponse(Mock(makefile=Mock(return_value=BytesIO(output.getvalue()))))
        response.begin()
        self.assertIsNone(response.getheader("Access-Control-Allow-Origin"))
        return response.status, response.headers, response.read()

    def test_only_explicit_assets_are_served(self):
        files = ("reader.css", "reader.js", "uzbek.js", "language.js", "document.js",
                 "layout.js", "snapshot.js", "paper.js", "regions.js", "sections.js")
        for path, name in [("/", "index.html")] + [("/" + f, f) for f in files]:
            status, headers, body = self.request(path, b"", method="GET")
            self.assertEqual(status, 200)
            self.assertEqual(body, (web.ASSETS / name).read_bytes())
            self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
            self.assertIn("camera=(self)", headers["Permissions-Policy"])
        for path in ("/../handwriting.py", "/api/read", "/index.html", "/%2e%2e/private", "/pdf.min.mjs", "/pdf.mjs?url=x"):
            self.assertEqual(self.request(path, method="GET")[0], 404)

    def test_idle_model_released_once_and_never_during_a_scan(self):
        server = object.__new__(web.ReaderServer)
        server.reader = self.reader
        server.busy = self.server.busy
        server.last_scan = 10
        with patch.object(web, "monotonic", return_value=609):
            server.service_actions()
            self.reader.unload.assert_not_called()
        with patch.object(web, "monotonic", return_value=615):
            with server.busy:
                server.service_actions()
                self.reader.unload.assert_not_called()
            server.service_actions()
            server.service_actions()
            self.reader.unload.assert_called_once_with()

    def test_only_pinned_preview_script_can_run(self):
        with patch.object(web, "KATEX") as script:
            script.read_bytes.return_value = b"untrusted"
            self.assertEqual(self.request("/math.js", method="GET")[2], b"")
            script.read_bytes.side_effect = FileNotFoundError()
            self.assertEqual(self.request("/math.js", method="GET")[2], b"")

    def test_pdf_modules_are_offline_and_pinned_at_setup_and_request_time(self):
        root = Path(self.enterContext(TemporaryDirectory())) / "pdfjs"
        self.enterContext(patch.object(hw, "PDFJS_DIR", root))
        self.enterContext(patch.object(web, "PDFJS_DIR", root))
        self.assertEqual(set(web.PDFJS), {"/pdf.mjs", "/pdf.worker.mjs"})
        fixtures = {path: name.encode() for path, (name, _) in hw.PDFJS.items()}
        pins = {path: (data.decode(), sha256(data).hexdigest()) for path, data in fixtures.items()}
        self.enterContext(patch.dict(hw.PDFJS, pins))
        fetch = self.enterContext(patch("urllib.request.urlopen"))
        for path in fixtures:
            self.assertEqual(self.request(path, method="GET")[0], 503)
        fetch.assert_not_called()
        fetch.side_effect = [BytesIO(data) for data in fixtures.values()]
        hw.setup_pdf()
        hw.setup_pdf()
        self.assertEqual([call.args[0] for call in fetch.call_args_list],
                         [hw.PDFJS_URL + name for name, _ in pins.values()])
        fetch.reset_mock()

        for path, data in fixtures.items():
            status, headers, body = self.request(path, method="GET")
            self.assertEqual((status, body), (200, data))
            self.assertEqual(headers.get_content_type(), "text/javascript")
            policy = headers["Content-Security-Policy"]
            self.assertIn("worker-src 'self';", policy)
            self.assertIn("font-src 'self' data: blob:;", policy)
            self.assertNotIn("unsafe-", policy)
            cached = root / pins[path][0]
            cached.write_bytes(b"modified script")
            status, _, body = self.request(path, method="GET")
            self.assertEqual(status, 503)
            self.assertNotIn(b"modified script", body)

        fetch.assert_not_called()
        fetch.side_effect = [BytesIO(b"bad download")]
        with self.assertRaises(hw.ModelError):
            hw.setup_pdf()
        for name, _ in pins.values():
            self.assertEqual((root / name).read_bytes(), b"modified script")

    def test_cross_origin_and_rebinding_blocked(self):
        self.assertEqual(self.request("/", method="GET", Host="example.org")[0], 403)
        for changes in ({"Origin": None}, {"Origin": "null"}, {"Origin": "http://127.0.0.1:9999"},
                        {"Host": "example.org"}, {"extra": "Host: example.org\r\n"},
                        {"extra": "Origin: https://example.org\r\n"}):
            with self.subTest(changes=changes):
                self.assertEqual(self.request(**changes)[0], 403)
        self.assertEqual(self.request(method="OPTIONS")[0], 501)
        self.reader.read.assert_not_called()

    def test_rejects_bad_uploads_before_inference(self):
        for code, changes in [
            (400, {"path": "/api/read?mode=solve"}),
            (400, {"body": b""}),
            (400, {"Content-Length": "-1"}),
            (400, {"Content-Length": str(len(PNG) + 1)}),
            (400, {"extra": "Content-Length: 1\r\n"}),
            (400, {"Transfer-Encoding": "chunked"}),
            (411, {"Content-Length": None}),
            (413, {"Content-Length": str(10 * 1024 * 1024 + 1)}),
            (413, {"Content-Length": "9" * 5000}),
            (415, {"Content-Type": "image/svg+xml"}),
            (415, {"Content-Type": "application/pdf", "body": b"%PDF-1.7"}),
            (415, {"body": JPEG}),
            (415, {"extra": "Content-Type: image/png\r\n"}),
        ]:
            with self.subTest(code=code):
                status, _, body = self.request(**changes)
                self.assertEqual(status, code)
                self.assertTrue(json.loads(body)["error"])
        self.reader.read.assert_not_called()

    def test_all_modes_and_unicode_transcript(self):
        status, headers, data = self.request()
        self.reader.read.assert_called_once_with(PNG, "text")
        self.assertEqual(status, 200)
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(json.loads(data), self.reader.read.return_value)
        self.reader.read.return_value = {"text": "x", "truncated": True}
        status, _, data = self.request("/api/read?mode=formula", JPEG, **{"Content-Type": "image/jpeg"})
        self.reader.read.assert_called_with(JPEG, "formula")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(data), {"text": "x", "truncated": True})
        status, headers, data = self.request("/api/read?mode=section")
        self.reader.read.assert_called_with(PNG, "section")
        self.assertEqual((status, headers["Cache-Control"]), (200, "no-store"))
        self.assertEqual(json.loads(data), self.reader.read.return_value)

    def test_busy_and_failures_release_lock_without_leaking_details(self):
        with self.server.busy:
            self.assertEqual(self.request()[0], 409)
        self.reader.read.assert_not_called()
        self.reader.read.side_effect = [
            web.InputError("Bad image."), web.ModelError("Model unavailable."),
            RuntimeError("private transcript"), {"text": "done", "truncated": False},
        ]
        for expected in (422, 503, 500, 200):
            status, _, data = self.request()
            self.assertEqual(status, expected)
            self.assertNotIn(b"private transcript", data)
            self.assertFalse(self.server.busy.locked())
