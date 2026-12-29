# Lesson 102: Deploy it

After this lesson you can choose a host, put the library on the internet, and check from outside that nothing is open that should be closed.

> **What was checked, and what was not.** The check from outside is real. We ran it against our app in production mode, behind the real Caddy, on this computer. In December 2026, we also ran the real `docker` commands on one computer. We have **not** rented a server. So the steps on a server come from the official instructions, and you will be the first to try them.

## 1. The problem

`localhost` is your own computer. Nobody else can visit it, and in the evening you close the lid.

You want an address that everybody can open, day and night. So the library must live on a computer that never sleeps. Whose computer? How do your files get there? And once it runs: how do you know that you have not left a back door open? On the internet, robots try every address, all day long. They do not wait until you are famous.

## 2. First principles

To **deploy** means: to put your app where its visitors can reach it. A company that gives you a computer for this is called a **host**.

There are three kinds. They differ in **who does the work**:

| | You get | You look after | Good for |
|---|---|---|---|
| **A server** (VPS: a rented part of a big computer) | An empty Linux | Everything: updates, firewall, database, backups | Learning, and small projects. One price for everything |
| **A platform** (PaaS) | "Give us your box, and we run it" | The app and its settings | If nobody wants to look after a server |
| **A cloud of parts** | A hundred services to join together | The plan, and the bill | Teams with somebody who knows it |

There is also a mixture that is often wise: a small server for the app, and a **managed database**. Then the host does the updates and the backups of the database. It costs more, and it takes away the most dangerous work.

**In the library:** you can buy a house, and then the roof is yours, also when it leaks. You can rent a room in a house with a caretaker. Or you can rent shelves here, a door there, and a lamp somewhere else.

**Where this picture stops being accurate:** you can leave a rented room with your furniture in a van. Leaving a host is difficult if your app uses things that only this host has. Our library uses only PostgreSQL, Redis and boxes. It runs everywhere.

### Questions for a host

Prices change every month, so there are none here. Ask these questions, and write down the answers:

1. In which country are the computers? For the data of members, this can be a question of law.
2. What does it cost in a month, **with** the traffic, the disk and the backups?
3. What happens if we use more than expected? Does it stop, or does the bill grow without a limit?
4. Can I take my data away, with normal tools such as `pg_dump`?
5. For a platform: does it run a second program beside the app? Our worker needs that (lesson 83). Does its PostgreSQL have `pgvector` and `pg_trgm`? The migrations need both.

**Our advice:** take a small server for your first time. You have learned every part of it, and one Compose file starts them all.

## 3. Make it work

What do most people check after a release? They open the website. [step1_works.py](step1_works.py) does the same. It starts the real app with the settings from home:

```bash
uv run python -m lessons.lesson_102_deploy.step1_works
```

```text
the library is online: True
```

Champagne!

## 4. Make it break

[deploy/check_server.py](../../deploy/check_server.py) looks at a server as a stranger does. [step2_breaks.py](step2_breaks.py) lets it look at exactly the same app:

```bash
uv run python -m lessons.lesson_102_deploy.step2_breaks
```

```text
WRONG http leads to https: http answers 200, and does not lead to https
WRONG the certificate is good: nobody speaks https at this door
WRONG the app answers: nobody speaks https at this door
WRONG the headers are there: nobody speaks https at this door
WRONG private pages are hidden: nobody speaks https at this door
WRONG inner doors are closed: open doors: 8810 (the app without HTTPS)
```

"It works" only means: **the visitors who should get in get in**. It says nothing about the others.

## 5. Make it right

### The check from outside

Six questions, and each one belongs to an earlier lesson:

| Question | Why | Lesson |
|---|---|---|
| Does `http` lead to `https`? | Otherwise the password travels as plain text | 62, 79 |
| Is the certificate good, for at least 14 days more? | If the renewal does not work, you hear it in time | 79 |
| Does the app answer? | | 76 |
| Are the careful headers there? | | 51, 60 |
| Are `/docs`, `/health` and `/metrics` hidden? | They tell strangers too much | 60, 76 |
| Are the inner doors closed? PostgreSQL, Redis, the app, the metrics | Our Redis has no password at all | 36, 72 |

Run it from **your own computer**. On the server itself, the inner doors are open, and that is right.

A **door** here is a **port**: a number at the address of a computer. Behind each one, another program can listen (lesson 6).

[step3_better.py](step3_better.py) puts a front door before the app. First we forget the settings, and then not:

```bash
uv run python -m lessons.lesson_102_deploy.step3_better
```

```text
with a front door, but still with the settings from home:
good  http leads to https
good  the certificate is good
good  the app answers
WRONG the headers are there: missing headers: Strict-Transport-Security
WRONG private pages are hidden: everybody can see: /docs, /openapi.json
good  inner doors are closed

with a front door and the settings for the internet:
good  http leads to https
good  the certificate is good
good  the app answers
good  the headers are there
good  private pages are hidden
good  inner doors are closed
```

The first half is the dangerous one. In the browser, there is a lock and everything looks right. Only one setting is missing. On our server, `compose.internet.yaml` sets it. So never start without this file.

(In this lesson, the front door is a small Python program with a certificate that we sign ourselves. And because all doors are on one computer here, step 3 looks at no inner doors. With the real Caddy in front, all lines were good too, except for the inner doors: on our computer, the database is open for us.)

### The way to your server

Now it is real. Follow [docs/DEPLOY.md](../../docs/DEPLOY.md). It has eight steps:

1. The server: your own user, a key instead of a password, updates, a firewall
2. Docker
3. The name, `library.example`
4. The code and the settings
5. Start
6. Look from outside
7. A backup, **on the same day**
8. Notes for later

Three places where people lose hours:

- **You lock yourself out.** Before you forbid passwords, try the key in a second window.
- **"But my firewall is closed!"** Docker goes around `ufw`, the usual firewall of Ubuntu. In `compose.yaml`, `127.0.0.1:` stands before each inner port. This is what protects us. If somebody deletes it, the whole world can visit our Redis.
- **The certificate does not come.** The name must already lead to the server, and port 80 must be open: Let's Encrypt knocks there.

### The first visitors

Do not invite everybody on the first day. First yourself, then two friends, for a week. Read the logs each evening. In lesson 100, you measured what the app can do on **your computer**. Measure it on the server again, before the visitors come. Step 6 of the guide shows how.

## 6. Make it fast

This lesson has no measurement of its own. What makes a real website slow is mostly the **distance**. A message from Europe to Australia and back needs about a quarter of a second, because light in a cable is not quicker. And the first visit needs several such trips (lesson 79). So choose a computer that is near your visitors.

(The number is a calculation, and not measured: about 17,000 km, twice, with 200,000 km in each second, are 170 ms. Real cables are not straight.)

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A server of your own | An hour each month, and sometimes a night | If nobody has this hour |
| Everything on one computer | If it dies, the library is closed, until you have built a new one | If one day without the library costs much |
| Release by hand | You must think of it | If several people release each day (lesson 80) |
| A managed database | More money | If you want to learn how it works |

## What changed in the Smart Library

- [docs/DEPLOY.md](../../docs/DEPLOY.md) and [deploy/check_server.py](../../deploy/check_server.py) are new.
- [compose.internet.yaml](../../compose.internet.yaml): there are two copies of the app from the beginning. And the database and Redis start again by themselves, too. Before, only the app came back after a restart of the server. It would have stood there without its database.

## Remember

- "It works" is only half of the check. The other half is what must **not** work.
- Look from outside, with a program, after each release.
- One forgotten setting is enough, and the browser shows a lock all the same.
- A server is not finished before its backup is tested.
- Write down what is where, before you need it.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Docker: Install on Ubuntu](https://docs.docker.com/engine/install/ubuntu/): "when you expose container ports using Docker, these ports bypass your firewall rules"
- [Docker: Linux post-installation steps](https://docs.docker.com/engine/install/linux-postinstall/): the group `docker` "grants root-level privileges"
- [Let's Encrypt: Challenge types](https://letsencrypt.org/docs/challenge-types/): "can only be done on port 80"
- [Ubuntu: Automatic updates](https://ubuntu.com/server/docs/how-to/software/automatic-updates/)
- [test_lesson.py](test_lesson.py) checks the claims of parts 3 to 5.
