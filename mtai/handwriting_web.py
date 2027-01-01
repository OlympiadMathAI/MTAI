"""Serve the handwriting reader on IPv4 loopback only."""

import argparse
import hashlib
from time import monotonic
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Lock
import webbrowser

from .handwriting import InputError, KATEX, KATEX_HASH, ModelError, PDFJS, PDFJS_DIR, Reader

HOST = "127.0.0.1"
PORT = 8765
MAX_UPLOAD = 10 * 1024 * 1024
ASSETS = Path(__file__).with_name("reader")
PAGES = {
    "/": ("index.html", "text/html"),
    "/reader.css": ("reader.css", "text/css"),
    "/reader.js": ("reader.js", "text/javascript"),
    "/uzbek.js": ("uzbek.js", "text/javascript"),
    "/language.js": ("language.js", "text/javascript"),
    "/document.js": ("document.js", "text/javascript"),
    "/layout.js": ("layout.js", "text/javascript"),
    "/snapshot.js": ("snapshot.js", "text/javascript"),
    "/paper.js": ("paper.js", "text/javascript"),
    "/regions.js": ("regions.js", "text/javascript"),
    "/sections.js": ("sections.js", "text/javascript"),
}
MODES = {f"/api/read?mode={name}": name for name in ("text", "formula", "section")}
MAGIC = {"image/png": b"\x89PNG\r\n\x1a\n", "image/jpeg": b"\xff\xd8\xff"}
CSP = (
    "default-src 'self'; img-src 'self' blob:; media-src 'self' blob:; "
    "worker-src 'self'; font-src 'self' data: blob:; "
    "object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
)


class Handler(BaseHTTPRequestHandler):
    timeout = 15

    def log_message(self, *args):
        # Do not log request paths, image data or transcripts.
        pass

    def _reply(self, status, mime, data):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Permissions-Policy", "camera=(self), microphone=(), geolocation=()")
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status, payload):
        self._reply(status, "application/json", json.dumps(payload).encode("utf-8"))

    def _error(self, status, message):
        self._json(status, {"error": message})

    def _local(self):
        # Enforce the bound address even if another site resolves to loopback.
        if self.headers.get_all("Host") != [self.server.authority]:
            self._error(403, "Open the local address shown in the terminal.")
            return False
        return True

    def do_GET(self):
        if not self._local():
            return
        if self.path in PDFJS or self.path == "/math.js":
            # Hash the same bytes we serve. Never fall back to a network source.
            path, expected = KATEX, KATEX_HASH
            if self.path in PDFJS:
                name, expected = PDFJS[self.path]
                path = PDFJS_DIR / name
            try:
                script = path.read_bytes()
            except OSError:
                script = b""
            if hashlib.sha256(script).hexdigest() != expected:
                if self.path in PDFJS:
                    return self._error(503, "PDF support is unavailable. Run reader setup again.")
                script = b""  # The editor works without a math preview.
            return self._reply(200, "text/javascript", script)
        if self.path not in PAGES:
            return self._error(404, "Page not found.")
        name, mime = PAGES[self.path]
        try:
            page = (ASSETS / name).read_bytes()
        except OSError:
            return self._error(500, "The reader files are missing. Restore the reader folder.")
        self._reply(200, mime, page)

    def do_POST(self):
        if not self._local():
            return
        if self.headers.get_all("Origin") != [self.server.origin]:
            return self._error(403, "Submit this image from the local reader.")
        if self.path not in MODES:
            return self._error(400, "Choose text, formula or section mode.")
        if "Transfer-Encoding" in self.headers:
            return self._error(400, "Send a single image with a known size.")
        lengths = self.headers.get_all("Content-Length")
        if not lengths:
            return self._error(411, "The image size is missing.")
        if len(lengths) != 1 or not lengths[0].isascii() or not lengths[0].isdecimal():
            return self._error(400, "Invalid image size.")
        if len(lengths[0]) > len(str(MAX_UPLOAD)) or int(lengths[0]) > MAX_UPLOAD:
            return self._error(413, "Choose a JPEG or PNG of 10 MiB or less.")
        size = int(lengths[0])
        if not size:
            return self._error(400, "Choose a nonempty image.")
        types = self.headers.get_all("Content-Type", [])
        if len(types) != 1 or types[0].lower() not in MAGIC:
            return self._error(415, "Choose a JPEG or PNG image.")
        try:
            data = self.rfile.read(size)
        except TimeoutError:
            return self._error(408, "The upload timed out. Try a smaller image.")
        if len(data) != size:
            return self._error(400, "Incomplete upload. Select the image again.")
        if not data.startswith(MAGIC[types[0].lower()]):
            return self._error(415, "The image does not match its file type.")

        if not self.server.busy.acquire(blocking=False):
            return self._error(409, "Another image is being read. Try again when it finishes.")
        try:
            result = self.server.reader.read(data, MODES[self.path])
            payload = {"text": result["text"], "truncated": result["truncated"]}
        except InputError as exc:
            return self._error(422, str(exc))
        except ModelError as exc:
            return self._error(503, str(exc))
        except Exception:
            return self._error(500, "Recognition failed. Try a smaller crop or restart the reader.")
        finally:
            self.server.last_scan = monotonic()
            self.server.busy.release()
        self._json(200, payload)


class ReaderServer(ThreadingHTTPServer):
    """Release the CPU model after ten idle minutes, without interrupting a scan."""

    last_scan = None

    def service_actions(self):
        super().service_actions()
        if self.last_scan is None or monotonic() - self.last_scan < 600:
            return
        if self.busy.acquire(blocking=False):
            try:
                if self.last_scan is not None and monotonic() - self.last_scan >= 600:
                    self.reader.unload()
                    self.last_scan = None
            finally:
                self.busy.release()


def make_server(port=PORT, reader=None):
    reader = Reader() if reader is None else reader
    server = ReaderServer((HOST, port), Handler)
    server.authority = HOST if server.server_port == 80 else f"{HOST}:{server.server_port}"
    server.origin = "http://" + server.authority
    server.reader = reader
    server.busy = Lock()
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=PORT, help="Local port, or 0 for an available port")
    parser.add_argument("--open", action="store_true", help="Open the reader in your browser")
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("Choose a port between 0 and 65535.")
    try:
        server = make_server(args.port)
    except OSError:
        parser.error("Cannot open the local port. Try --port 0.")
    with server:
        print(f"MTAI handwriting reader   {server.origin}/   Press Ctrl+C to stop.", flush=True)
        if args.open:
            webbrowser.open(server.origin + "/")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
