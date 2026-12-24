"""Step 3: every wait has a time limit, and every failure has a clear answer."""

import socket
import time
from http.client import HTTPConnection


def ask(port: int, path: str, longest_wait: float) -> str:
    """Ask the server on this computer, but never wait forever."""
    client = HTTPConnection("127.0.0.1", port, timeout=longest_wait)
    try:
        client.request("GET", path)
        return client.getresponse().read().decode()
    except TimeoutError:
        return "The library is not answering. Please try again later."
    except ConnectionRefusedError:
        return "The library is closed. Nothing is listening there."
    finally:
        client.close()


if __name__ == "__main__":
    with socket.create_server(("127.0.0.1", 0)) as silent_server:
        port = silent_server.getsockname()[1]
        start = time.perf_counter()
        print("Silent server:", ask(port, "/books/dune", longest_wait=0.5))
        print(f"We waited {time.perf_counter() - start:.1f} seconds.")
    # The server is gone now, so nobody is listening on that port.
    print("Closed server:", ask(port, "/books/dune", longest_wait=0.5))
