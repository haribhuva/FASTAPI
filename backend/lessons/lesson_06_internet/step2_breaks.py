"""Step 2: DO NOT USE IN PRODUCTION. A client that waits for a silent server."""

import socket
import time
from http.client import HTTPConnection

# This server accepts visitors but never answers them.
with socket.create_server(("127.0.0.1", 0)) as silent_server:
    port = silent_server.getsockname()[1]
    # The mistake is having no limit. We use 5 seconds so that this demo can end.
    client = HTTPConnection("127.0.0.1", port, timeout=5)
    client.request("GET", "/books/dune")
    print("Client: waiting for an answer...")
    start = time.perf_counter()
    try:
        client.getresponse()
    except TimeoutError:
        print(f"Still nothing after {time.perf_counter() - start:.1f} seconds.")
        print("Without a limit, this client would still be waiting.")
    client.close()
