"""Shared helpers: serve the site locally the way GitHub Pages does (under /Portfolio/)."""
import contextlib
import http.server
import threading
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREFIX = "/Portfolio"


class _Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if path.startswith(PREFIX + "/") or path == PREFIX:
            path = path[len(PREFIX):] or "/"
        return super().translate_path(path)

    def send_error(self, code, message=None, explain=None):
        # Mirror GitHub Pages: unknown paths get the custom 404 page.
        if code == 404 and (ROOT / "404.html").exists():
            body = (ROOT / "404.html").read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().send_error(code, message, explain)

    def log_message(self, *args):
        pass


@contextlib.contextmanager
def serve(port=0):
    """Yield the base URL, e.g. http://127.0.0.1:54321/Portfolio/ (port 0 = any free port)."""
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), partial(_Handler, directory=str(ROOT)))
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}{PREFIX}/"
    finally:
        httpd.shutdown()
        httpd.server_close()


def pages():
    """Every HTML page on the site, as paths relative to ROOT."""
    out = ["index.html", "404.html"]
    out += sorted(f"case-studies/{p.name}" for p in (ROOT / "case-studies").glob("*.html"))
    return out
