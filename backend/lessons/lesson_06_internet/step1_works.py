"""Step 1: a tiny server and a client, talking on this computer only."""

import threading
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer


class FrontDesk(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        """Python calls this for each GET request."""
        print("Server: somebody asked for", self.path)
        answer = b"Dune is on shelf 4"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(answer)))
        self.end_headers()
        self.wfile.write(answer)

    def log_message(self, *args: object) -> None:
        """Stay quiet, because we print our own message."""


if __name__ == "__main__":
    # 127.0.0.1 means "this computer", so nobody else can connect.
    # Port 0 asks the computer to choose any free port.
    with HTTPServer(("127.0.0.1", 0), FrontDesk) as server:
        threading.Thread(target=server.serve_forever).start()
        try:
            client = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            client.request("GET", "/books/dune")
            response = client.getresponse()
            print("Client: status", response.status, response.reason)
            print("Client: type  ", response.getheader("Content-Type"))
            print("Client: answer", response.read().decode())
            client.close()
        finally:
            # Without this, a mistake above would leave the server running forever.
            server.shutdown()
