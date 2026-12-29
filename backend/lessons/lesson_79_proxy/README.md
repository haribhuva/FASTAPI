# Lesson 79: Reverse proxy and HTTPS

After this lesson your app has a safe front door: visitors come in encrypted, and the app still knows who they are.

> **What was checked, and what was not.** We ran our real `Caddyfile` with Caddy 2.11.9 and the Smart Library in production mode, both started directly, without Docker. We used a certificate that Caddy makes itself, only for this computer. In December 2026, we also ran the real `docker` commands on one computer, with other ports. A real certificate for a real domain was **not** tried.

## 1. The problem

Your app runs at `http://192.0.2.10:8000`. You want `https://library.example`.

And somebody sits in the café next to a member. With `http`, everything goes through the air in plain text: the password, and the cookie of the login (lesson 62).

Uvicorn can speak HTTPS too. But who gets the certificate? Who renews it, every few weeks? Who gives the visitors to four copies of the app? Who answers while you put a new version in place?

## 2. First principles

We put a program in front of the app, which does only these things. It is called a **reverse proxy**. A **proxy** is somebody who acts for another one.

```mermaid
flowchart LR
    V[visitor] -->|HTTPS, encrypted| P[proxy]
    subgraph inside["only inside of our server"]
        P -->|HTTP| A1[app 1]
        P -->|HTTP| A2[app 2]
    end
```

For HTTPS, the proxy needs a **certificate**: a confirmation from an authority that this server really belongs to `library.example`. Your browser knows these authorities. **Let's Encrypt** is one, and it costs nothing. It checks by machine whether you really control the domain.

We take **Caddy** as our proxy, because it gets and renews the certificate all by itself. **nginx** and **Traefik** are other well-known ones.

**In the library:** there is a porter at the front door. Visitors talk only to the porter. The porter goes to a free clerk, and brings back the answer.

**Where this picture stops being accurate:** the clerk now sees only the porter. Who is really asking? The porter must write it on a note. And that is where today's trouble begins.

## 3. Make it work

The whole configuration is [Caddyfile](../../Caddyfile). Without the comments:

```text
{$LIBRARY_DOMAIN:localhost} {
	respond /health/* 404

	reverse_proxy {
		dynamic a {
			name {$LIBRARY_APP:app}
			port {$LIBRARY_APP_PORT:8000}
			refresh 2s
		}
		lb_try_duration 5s
	}
}
```

- The first line is the name of the website. That is enough for HTTPS. Caddy also sends everybody from `http` to `https`.
- `respond /health/* 404`: the health checks are not for visitors.
- `dynamic a`: "ask who is called `app` at the moment". Docker knows all running copies.
- `lb_try_duration 5s`: if one copy does not answer, try again for up to 5 seconds, also with another copy.

But what does the app see? [step1_works.py](step1_works.py) plays the proxy, without a network. The proxy has the address `172.30.0.10`.

```bash
uv run python -m lessons.lesson_79_proxy.step1_works
```

```text
Asha: 172.30.0.10 came with http
Ben:  172.30.0.10 came with http
```

All visitors look the same. And the app believes that they came without encryption.

## 4. Make it break

The proxy writes the truth into two headers: `X-Forwarded-For` (who) and `X-Forwarded-Proto` (http or https). There are two ways to do it wrong.

```bash
uv run python -m lessons.lesson_79_proxy.step2_breaks
```

```text
Asha came five times. Now Ben gets: 429
forged: 203.0.113.7 came with http
```

1. **Nobody reads the headers.** All visitors share **one** bucket for the limit (lesson 52). Asha uses it up, and Ben is refused. The bell for wrong logins is just as blind.
2. **The app believes everybody.** Then a visitor who reaches the app directly writes the header themselves, and is somebody else each time.

## 5. Make it right

**Believe the header only if it comes from our own proxy.** Uvicorn has an option for this:

```bash
uvicorn app.main:app --proxy-headers --forwarded-allow-ips=172.30.0.10
```

```bash
uv run python -m lessons.lesson_79_proxy.step3_better
```

```text
Asha: 203.0.113.7 came with https
Ben:  198.51.100.4 came with https
forged: 192.0.2.66 came with http
```

And what if a visitor sends a forged header **to the proxy**? Caddy throws it away, and writes its own. That is the normal setting.

### All parts together

The file [compose.internet.yaml](../../compose.internet.yaml) changes three things in `compose.yaml`:

1. **The app has no door to the outside any more** (`ports: !reset []`). Everybody must go through the proxy.
2. **The proxy has a fixed address**, `172.30.0.10`. Only this one is believed.
3. **The app is in production mode.** Now all rules from lesson 60 are checked: a strong password, only `https`, no `*`.

Is your password too short? The database keeps its old one, even if you change `.env` (lesson 36). So first change it in the database, and then write the same one into `.env`:

```bash
docker compose exec database psql -U library -c "\password library"
```

**Do not give your domain an IPv6 address (an AAAA record) yet.** Our Docker network has only IPv4. Visitors with IPv6 could all arrive with one and the same address, and then they would share one bucket (lesson 52). We could not try this here.

Write the name of your website into `.env`, for example `LIBRARY_DOMAIN=library.example`. Then:

```bash
docker compose -f compose.yaml -f compose.internet.yaml --profile app \
    up --build --detach --wait
```

For a real certificate, three things must be true: the domain belongs to you, it leads to this server, and the doors 80 and 443 are open.

To try it on your own computer, write `LIBRARY_DOMAIN=localhost`. Then Caddy makes a certificate itself. Your browser does not know this authority, so it warns you. That is right!

**What we saw in our test** with the real files:

| Request | Answer |
|---|---|
| `http://localhost/books` | 308, "go to https" |
| `https://localhost/books` | 200, with `Strict-Transport-Security` |
| `https://localhost/health/ready` | 404 |
| `https://localhost/docs` | 404, because of production mode |
| The app has stopped | 502, after 5 seconds of trying |

## 6. Make it fast

What does the front door cost? [measure.py](measure.py) needs the program `caddy` on your computer. Without it, you can only read our numbers:

| | First visit | The next one, on the same connection |
|---|---|---|
| Directly, HTTP | 3.94 ms | 3.25 ms |
| Through Caddy, HTTPS | **10.03 ms** | **4.35 ms** |

At the first visit, the browser and the server agree on a secret key. This is called the **TLS handshake**. (TLS is the technique in HTTPS.) Here it costs 6 ms. Over a long distance it costs more, because messages must go back and forth. After that, encryption is nearly free: about one millisecond for the whole way through the proxy.

So connections are kept open and used again. The browser does this by itself.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A proxy of your own | One more program to look after | If your host has one already. Many do. Then find out its address |
| Caddy | Less known than nginx | If your team knows nginx well |
| HTTP inside of the server | Whoever is inside can listen | If the app and the proxy are on different computers. Then encrypt this way too |

**If there is another proxy in front of yours**, for example a large network that protects websites, then the chain is longer. Then Caddy must know whom it may believe (`trusted_proxies`).

## What changed in the Smart Library

- [Caddyfile](../../Caddyfile) and [compose.internet.yaml](../../compose.internet.yaml) are new.
- Behind the proxy, the app starts with `--proxy-headers --forwarded-allow-ips=172.30.0.10`. **Without** a proxy, `--no-proxy-headers` is still right (lesson 52).
- [app/settings.py](../../app/settings.py) knows `LIBRARY_DOMAIN`. The app itself does not need it. But it refuses to start if there is an unknown name in `.env`, and that is good: otherwise a typo would go unnoticed.
- A test makes sure that the address of the proxy and the believed address are the same.

## Remember

- The proxy speaks with the world. The app speaks only with the proxy.
- Believe `X-Forwarded-For` only from your own proxy.
- If nobody can go around the proxy, nobody can forge.
- HTTPS costs a few milliseconds once, and hardly anything after that.
- Certificates must be renewed. Let a program do it.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Caddy: reverse_proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy), about `dynamic a`, `lb_try_duration` and the headers
- [Caddy: Automatic HTTPS](https://caddyserver.com/docs/automatic-https)
- [Uvicorn: Settings](https://www.uvicorn.org/settings/), about `--forwarded-allow-ips`
- `reference/fastapi/docs/en/docs/advanced/behind-a-proxy.md`
- [Docker: Merge Compose files](https://docs.docker.com/reference/compose-file/merge/), about `!reset`
- In a second run of [measure.py](measure.py), the four times were 3.99, 3.25, 9.88 and 4.32 ms.
- [test_lesson.py](test_lesson.py) checks the claims.
