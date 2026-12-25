"""Step 3: believe the proxy, and nobody else."""

from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from lessons.lesson_79_proxy.library import PROXY, app, directly, through_the_proxy

# This is what "uvicorn --proxy-headers --forwarded-allow-ips 172.30.0.10" does.
believes_the_proxy = ProxyHeadersMiddleware(app, trusted_hosts=[PROXY])

if __name__ == "__main__":
    print("Asha:", through_the_proxy(believes_the_proxy, "203.0.113.7"))
    print("Ben: ", through_the_proxy(believes_the_proxy, "198.51.100.4"))
    forged = directly(believes_the_proxy, "192.0.2.66", forged="203.0.113.7")
    print("forged:", forged)
