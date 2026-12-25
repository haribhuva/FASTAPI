"""Step 2: DO NOT USE IN PRODUCTION. One limit for all, and a forged name."""

from fastapi.testclient import TestClient
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from app.limits import Buckets, RateLimit
from lessons.lesson_79_proxy.library import PROXY, app, directly

believes_everybody = ProxyHeadersMiddleware(app, trusted_hosts="*")

if __name__ == "__main__":
    limited = RateLimit(app, Buckets(size=5, each_second=0.01))
    behind_the_proxy = TestClient(limited, client=(PROXY, 50_000))
    for _ in range(5):
        behind_the_proxy.get("/", headers={"X-Forwarded-For": "203.0.113.7"})
    ben = behind_the_proxy.get("/", headers={"X-Forwarded-For": "198.51.100.4"})
    print("Asha came five times. Now Ben gets:", ben.status_code)

    print("forged:", directly(believes_everybody, "192.0.2.66", forged="203.0.113.7"))
