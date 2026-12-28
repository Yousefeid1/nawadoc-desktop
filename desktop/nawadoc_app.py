"""NawaDoc desktop launcher: serves the bundled built UI locally and shows it in a native window."""
import os
import socket
import sys
import threading
import http.server
import socketserver
from functools import partial

APP_TITLE = "NawaDoc - مراجعة الإيصالات"


def resource_dir() -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    for candidate in (os.path.join(base, "web"), os.path.join(base, "dist"), base):
        if os.path.isfile(os.path.join(candidate, "index.html")):
            return candidate
    return base


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *args):
        pass


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def main() -> None:
    root = resource_dir()
    port = free_port()
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", port), partial(Handler, directory=root))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/" % port

    import webview

    webview.create_window(APP_TITLE, url, width=1280, height=900, min_size=(900, 640))
    webview.start()
    httpd.shutdown()


if __name__ == "__main__":
    main()
