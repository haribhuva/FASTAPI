"""A pretend server on this computer: the real app, with or without a front door."""

import http.client
import os
import ssl
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

from app.database import make_engine
from app.migrate import upgrade
from deploy.check_server import Server

BACKEND = Path(__file__).parents[2]
APP, HTTP, HTTPS = 8810, 8811, 8812
# What a careful owner writes into .env, and what the course uses at home.
CAREFUL = {
    "LIBRARY_ENVIRONMENT": "production",
    "LIBRARY_DATABASE_PASSWORD": "only-for-this-lesson-77",
    "LIBRARY_ALLOWED_HOSTS": '["localhost", "127.0.0.1"]',
    "LIBRARY_ALLOWED_ORIGINS": '["https://localhost"]',
}
AT_HOME = {"LIBRARY_ENVIRONMENT": "local"}


@contextmanager
def running_app(folder: Path, settings: dict[str, str]) -> Iterator[None]:
    """The real Smart Library with these settings, and its own empty database."""
    url = f"sqlite:///{folder}/server.db"
    engine = make_engine(url)
    upgrade(engine)
    engine.dispose()
    nothing_else = {"LIBRARY_DATABASE_URL": url, "LIBRARY_REDIS_URL": ""}
    options = ["app.main:app", "--port", str(APP), "--log-level", "critical"]
    app = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", *options, "--no-access-log"],
        cwd=BACKEND,
        env=os.environ | nothing_else | settings,
        stderr=subprocess.DEVNULL,
    )
    try:
        wait_for_it(app)
        yield
    finally:
        app.terminate()
        app.wait()


def wait_for_it(app: subprocess.Popen[bytes]) -> None:
    ends = time.monotonic() + 15
    while time.monotonic() < ends and app.poll() is None:
        try:
            ask_app("GET", "/health/live", {})
            return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("the app did not start")


def ask_app(
    method: str, path: str, headers: dict[str, str]
) -> tuple[http.client.HTTPResponse, bytes]:
    line = http.client.HTTPConnection("127.0.0.1", APP, timeout=5)
    try:
        line.request(method, path, headers=headers)
        answer = line.getresponse()
        return answer, answer.read()
    finally:
        line.close()


class ToHttps(BaseHTTPRequestHandler):
    """The door for http: it only sends everybody to https."""

    def do_GET(self) -> None:
        self.send_response(308)
        self.send_header("Location", f"https://localhost{self.path}")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *_: object) -> None:
        pass


class FrontDoor(ToHttps):
    """The door for https. In real life, Caddy does this, and much more."""

    def do_GET(self) -> None:
        if self.path.startswith("/health/"):
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        answer, body = ask_app("GET", self.path, {"Host": "localhost"})
        self.send_response(answer.status)
        for name, value in answer.getheaders():
            if name.lower() not in {"date", "server", "content-length"}:
                self.send_header(name, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Door(ThreadingHTTPServer):
    def handle_error(self, *_: object) -> None:
        """Some checks only knock, and go away again. That is no accident."""


def make_certificate(folder: Path) -> tuple[Path, Path]:
    """A certificate that we sign ourselves. No browser believes it."""
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "localhost")])
    now = datetime.now(UTC)
    paper = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=5))
        .not_valid_after(now + timedelta(days=1))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName("localhost")]), False)
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), True)
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(key.public_key()), False
        )
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(key.public_key()), False
        )
        .add_extension(
            x509.KeyUsage(
                *(True, False, False, False, False, True, False, False, False)
            ),
            True,
        )
        .sign(key, hashes.SHA256())
    )
    certificate, secret = folder / "certificate.pem", folder / "key.pem"
    certificate.write_bytes(paper.public_bytes(serialization.Encoding.PEM))
    secret.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    return certificate, secret


@contextmanager
def front_door(folder: Path) -> Iterator[Server]:
    """Both doors. Give back the server as a stranger sees it."""
    certificate, secret = make_certificate(folder)
    plain = Door(("127.0.0.1", HTTP), ToHttps)
    encrypted = Door(("127.0.0.1", HTTPS), FrontDoor)
    rules = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    rules.load_cert_chain(certificate, secret)
    encrypted.socket = rules.wrap_socket(encrypted.socket, server_side=True)
    doors = (plain, encrypted)
    for door in doors:
        threading.Thread(target=door.serve_forever, daemon=True).start()
    try:
        # Your computer may run a database for the course. So we look at no inner doors.
        yield Server("localhost", HTTP, HTTPS, trust=str(certificate), secret_doors={})
    finally:
        for door in doors:
            door.shutdown()
            door.server_close()
