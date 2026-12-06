"""Serve one approved byte string via the isolated VM's virtual network."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler
import hashlib
from pathlib import Path
import socketserver
import tempfile
import threading


@contextmanager
def fixture(path, out):
    data = path.read_bytes()
    if not 0 < len(data) <= 1_048_576:
        raise ValueError("the approved network fixture must be from 1 byte to 1 MiB")
    sha256 = hashlib.sha256(data).hexdigest()

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(2)
            super().setup()

        def do_GET(self):
            if self.path != "/resource":
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-SHA256", sha256)
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, message, *args):
            with (out / "fixture-http.txt").open("a") as stream:
                print(message % args, file=stream)

    with tempfile.TemporaryDirectory(prefix="fixture-", dir=out) as scratch:
        directory = Path(scratch)
        with socketserver.UnixStreamServer(str(directory / "http.sock"), Handler) as service:
            worker = threading.Thread(target=service.serve_forever, daemon=True)
            worker.start()
            try:
                yield directory, sha256
            finally:
                service.shutdown()
                worker.join()
