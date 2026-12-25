"""What does the front door cost? This needs the program caddy on this computer.

Run: CADDY=/path/to/caddy uv run python -m lessons.lesson_79_proxy.measure
"""

import http.client
import os
import shutil
import ssl
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BACKEND = Path(__file__).parents[2]
APP, HTTPS = 8791, 8444
CONFIG = f"""{{
    admin off
    skip_install_trust
    auto_https disable_redirects
}}
https://localhost:{HTTPS} {{
    tls internal
    reverse_proxy 127.0.0.1:{APP}
}}
"""


def middle(times: list[float]) -> float:
    return sorted(times)[len(times) // 2] * 1000


def visit(connection: http.client.HTTPConnection) -> float:
    start = time.perf_counter()
    connection.request("GET", "/")
    connection.getresponse().read()
    return time.perf_counter() - start


def measure(kind: str) -> tuple[float, float]:
    """The first visit with a new connection, and the next one on the same."""
    first, next_one = [], []
    trust_all = ssl._create_unverified_context()  # only for our own test certificate
    for _ in range(100):
        if kind == "http":
            connection = http.client.HTTPConnection("localhost", APP)
        else:
            connection = http.client.HTTPSConnection(
                "localhost", HTTPS, context=trust_all
            )
        first.append(visit(connection))
        next_one.append(visit(connection))
        connection.close()
    return middle(first), middle(next_one)


if __name__ == "__main__":
    caddy = os.environ.get("CADDY") or shutil.which("caddy")
    if caddy is None:
        raise SystemExit("caddy is not installed here. See section 6 for our numbers.")
    with tempfile.TemporaryDirectory() as folder:
        config = Path(folder) / "Caddyfile"
        config.write_text(CONFIG)
        name = "lessons.lesson_79_proxy.library:app"
        server = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", name, "--port", str(APP)]
            + ["--log-level", "error", "--no-access-log"],
            cwd=BACKEND,
        )
        proxy = subprocess.Popen(
            [caddy, "run", "--config", str(config), "--adapter", "caddyfile"],
            env={**os.environ, "XDG_DATA_HOME": folder, "XDG_CONFIG_HOME": folder},
            stderr=subprocess.DEVNULL,
        )
        try:
            time.sleep(4)
            for kind in ("http", "https"):
                first, next_one = measure(kind)
                print(f"{kind:6} first {first:5.2f} ms   next {next_one:5.2f} ms")
        finally:
            for process in (proxy, server):
                process.terminate()
                process.wait()
