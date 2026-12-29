# Put the library on the internet

This guide leads from an empty server to a running website. Lesson 102 explains why each step is there.

> **What was tried, and what was not.** The settings, the `Caddyfile`, the scripts and the check from outside were run on our own computer. In December 2026, we also ran the real `docker` commands on one computer, also `deploy/release.sh`. The commands for the server come from the official instructions. We have **not** run them on a real server. If a step does not work as written, correct this file. That is part of your work now.

## Before you begin

You need:

- [ ] a server with Ubuntu 26.04 or 24.04 (LTS), 2 cores, 4 GB of memory and 40 GB of disk. This is our estimate, and not measured: PostgreSQL, Redis, two copies of the app, the worker and Caddy run on it
- [ ] a domain, such as `library.example`
- [ ] a second place for the backups, which is not this server
- [ ] all your work committed, pushed, and on the main branch. The server gets only what is there
- [ ] about half a day without hurry

In this guide, replace `library.example` by your domain, `192.0.2.10` by the address of your server, and `keeper` by the name of your user on the server.

## 1. The server

Log in as the user that your host has given you. If that is `root`, make a user of your own first, and go on as this user:

```bash
adduser keeper
usermod -aG sudo keeper
```

**Log in with a key, and not with a password.** On your own computer:

```bash
ssh-keygen -t ed25519
ssh-copy-id keeper@192.0.2.10
ssh keeper@192.0.2.10
```

Does `ssh-copy-id` say "Permission denied"? Then your host has forbidden passwords from the beginning, and your key is only at the user `root`. Log in as `root`, and copy it: `rsync --archive --chown=keeper:keeper ~/.ssh /home/keeper`.

If the last command works without the password of the server, switch passwords off. **Keep this window open** until a second window can log in, or you may lock yourself out. On the server:

```bash
echo "PasswordAuthentication no" | sudo tee /etc/ssh/sshd_config.d/10-only-keys.conf
sudo sshd -t && sudo systemctl reload ssh
sudo sshd -T | grep passwordauthentication
```

The last line must say `no`.

**Updates.** Ubuntu installs security updates by itself. Look whether it does:

```bash
sudo apt update && sudo apt upgrade
systemctl status unattended-upgrades
```

**The firewall.** Open only three doors: 22 for you, 80 and 443 for visitors. Many hosts have a firewall on their website. Use that one. A firewall on the server itself (`ufw`) does **not** stop the doors that Docker publishes: Docker goes around it. Our `compose.yaml` publishes the inner doors only for `127.0.0.1`, so nobody outside reaches them. Step 6 checks it. Your host has no firewall? Then you can go on all the same, for this reason.

## 2. Docker

Follow [the official instructions for Ubuntu](https://docs.docker.com/engine/install/ubuntu/), the part "Install using the apt repository". Then:

```bash
sudo docker run hello-world
sudo usermod -aG docker $USER
```

Log out and in again. Whoever is in the group `docker` has the power of `root`. So add nobody else.

## 3. The name

At the company where you bought the domain, make an **A record**: `library.example` leads to `192.0.2.10`. Make **no** AAAA record. Our proxy listens only on IPv4 (lesson 101).

On your own computer, wait until this shows the address of your server:

```bash
nslookup library.example
```

## 4. The code and the settings

On the server. Is your repository private? Then the server needs a **deploy key**: a key that can only read this one repository. Make it with `ssh-keygen -t ed25519`, and show the public half with `cat ~/.ssh/id_ed25519.pub`. On GitHub, add this line in the repository under **Settings → Deploy keys**, without the right to write. Then clone with the address that begins with `git@`.

```bash
git clone THE-ADDRESS-OF-YOUR-REPOSITORY library
cd library/backend
cp .env.example .env
chmod 600 .env
openssl rand -hex 24
nano .env
```

`openssl` prints a password that nobody can guess. In `.env`, change these lines:

| Line | Value |
|---|---|
| `LIBRARY_DATABASE_PASSWORD` | the text from `openssl` |
| `LIBRARY_DOMAIN` | `library.example` |
| `LIBRARY_AI_PROVIDER` | leave `fake`, until everything else works. A real one costs money |

Write the whole file into your password manager, too. **Without it, you cannot repair much.**

These lines also work on the server, if you need them later: `LIBRARY_AI_KEY`, `LIBRARY_AI_MODEL`, both `LIBRARY_AI_CENTS_...`, `LIBRARY_MAX_LOANS_PER_MEMBER`, `LIBRARY_BURST_OF_REQUESTS` and `LIBRARY_REQUESTS_PER_SECOND`. All others are for working at home. In Docker, the Compose files set those values themselves.

## 5. Start

```bash
export COMPOSE_FILE=compose.yaml:compose.internet.yaml COMPOSE_PROFILES=app
docker compose up --build --detach --wait
docker compose ps
```

The first line says which files belong together. You need it **once in each new window**. If you forget it, the app starts with the settings from home, and without HTTPS.

There must be a line for `database`, `cache`, `worker`, `proxy`, and two for `app`, all with `Up`. (`migrate` has done its work and is gone.) If something is missing, read what it says:

```bash
docker compose logs --tail 50 migrate app
docker compose logs --tail 50 proxy
```

The proxy may complain that it gets no certificate. Then the name does not lead to this server yet (step 3), or port 80 is closed at your host.

**The first librarian.** The library has no web pages of its own yet, so we talk to it with `curl`. Write two small files, with your own data. The password needs at least 15 letters.

```bash
cd ~
echo '{"name": "Asha", "email": "asha@library.example", "password": "CHANGE-THIS-ONE"}' > join.json
echo '{"email": "asha@library.example", "password": "CHANGE-THIS-ONE"}' > login.json
nano join.json
nano login.json
curl https://library.example/members -H "Content-Type: application/json" -d @join.json
```

The answer holds your number, probably `1`. Now make this member a librarian:

```bash
cd ~/library/backend
docker compose exec app python -m app.make_librarian asha@library.example
```

It shows the number and the name. Type `yes` only if both are yours.

**The first book.** Log in, and keep the cookie in a file. Then add a book:

```bash
cd ~
curl -c cookies.txt https://library.example/login -H "Content-Type: application/json" -d @login.json
curl -b cookies.txt https://library.example/books -H "Content-Type: application/json" \
    -d '{"title": "Kim", "author": "Rudyard Kipling", "pages": 368, "copies": 2}'
rm join.json login.json cookies.txt
```

Each new book is prepared for the assistant by the worker. If your website is somewhere else, its address must stand in `LIBRARY_ALLOWED_ORIGINS` in `compose.internet.yaml`, or browsers will refuse it (lesson 51).

## 6. Look from outside

On **your own computer**, and not on the server, in the folder `backend` of the course:

```bash
uv run python deploy/check_server.py library.example
```

All six lines must say `good`. If one says `WRONG`, do not tell anybody about the website yet.

| WRONG | Look here |
|---|---|
| `http` leads to `https`, or the certificate | The log of the proxy, the name (step 3), and port 80 |
| The app answers | `docker compose ps`, and the log of the app |
| The headers, or private pages | The app was started without `compose.internet.yaml`. See the `export` in step 5 |
| Inner doors | Somebody has taken `127.0.0.1:` out of `compose.yaml` |

**How many visitors can this server serve?** Try it now, before there are any. Add the line `LIBRARY_BURST_OF_REQUESTS=1000000` to `.env`, and then on the server:

```bash
docker compose up --detach --wait
docker compose exec app python -m app.load_test --visits-per-second 20 --books 1
```

This asks only one of the two copies. Go up slowly (lesson 100). Afterwards, **take the line out again**, and run the first command once more.

## 7. Backups, today

Not tomorrow. Do part 2 and part 3 of the [maintenance guide](MAINTENANCE.md) now, with a real test. A library without a tested backup is not finished. You should see the one book and the one member from step 5.

## 8. Notes for later

Fill this in, and keep it where you find it when the server is dead:

| Question | Answer |
|---|---|
| Which host, which account? | |
| Address of the server, name of the user | |
| Where is the domain, and when must it be paid? | |
| Where are the passwords and the key for `ssh`? | |
| Where are the backups? | |
| Who can help if I am ill? | |

## A new version

```bash
cd ~/library/backend
export COMPOSE_FILE=compose.yaml:compose.internet.yaml COMPOSE_PROFILES=app
bash deploy/backup.sh
docker compose logs --no-color app worker > ~/logs-before-$(date +%F).txt
git log -1 --format=%H
git pull --ff-only
bash deploy/release.sh
```

The fourth line saves the logs, because they go away together with the old copies. The fifth line shows the number of the old version. Write it into your diary: with it, you can go back.

`release.sh` changes only the app and the worker. Has something changed in `compose.yaml`, `compose.internet.yaml` or `Caddyfile`? Then afterwards also run this. It makes a short break:

```bash
docker compose up --detach --wait
docker compose up --detach --force-recreate proxy
```

Then step 6 once more. How to go back is in part 5 of the maintenance guide.
