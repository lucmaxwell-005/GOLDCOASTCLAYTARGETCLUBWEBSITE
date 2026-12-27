"""Local sizing review. Serve the viewer separately from unchanged site files."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent


class Viewer(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(HERE.parent / "site"), **kwargs)

    def do_GET(self):
        if self.path != "/__compare/":
            return super().do_GET()
        body = (HERE / "compare.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 4174), Viewer) as server:
        print("Open http://127.0.0.1:4174/__compare/", flush=True)
        server.serve_forever()
