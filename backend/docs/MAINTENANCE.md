# The maintenance guide

For the person who looks after the library. Perhaps that is you, at night, and tired. So each part begins with what to do. The reasons are in lesson 103.

> **What was tried, and what was not.** The backup, the restore, the swap in part 4 and the clean-up were run against a real PostgreSQL 16, with a pretend `docker` in front. In December 2026, we also ran the real `docker` commands on one computer: `backup.sh` and `restore.sh`. The swap in part 4 was not tried with it. Try each part once **on a quiet day**.

All commands run on the server, in the folder `backend`. First, once for each window:

```bash
cd ~/library/backend
export COMPOSE_FILE=compose.yaml:compose.internet.yaml COMPOSE_PROFILES=app
```

## 1. The calendar

| When | What | Part |
|---|---|---|
| Each night, by itself | Backup, and a copy to another place | 2 |
| Each hour, by itself | The worker deletes old logins, old keys and old bills | – |
| Each week, 10 minutes | Is last night's backup there? Any alarms? Given-up jobs? Is the disk full? | 6 |
| Each month, 1 hour | **Restore a backup.** Update the packages. Look from outside | 3, 5 |
| Each year | Change the passwords. Read the notes in the [deploy guide](DEPLOY.md). Is there a new PostgreSQL? | 5 |

## 2. Backup

```bash
bash deploy/backup.sh
```

It writes one file into `backups/`, and deletes its own files that are older than 14 days. The newest 7 always stay. Visitors may stay inside.

**Each night by itself.** `crontab -e`, and add this as one line. (`cron` is the clock of Linux that starts programs.)

```text
15 3 * * * cd "$HOME/library/backend" && bash deploy/backup.sh >> "$HOME/backup.log" 2>&1
```

**Copy it away.** If the server burns, the backups on it burn too. On **another computer**, which is on each day:

```bash
rsync --archive --ignore-existing --exclude "*.part" \
    keeper@192.0.2.10:library/backend/backups/ library-backups/
```

The first time, this computer needs its own key for the server. Make it there with `ssh-keygen -t ed25519`. Then take the line from its file `~/.ssh/id_ed25519.pub`, and add it on the server to `~/.ssh/authorized_keys`, from a computer that already gets in. If it works, put the command into the `crontab` there, as one line, for example at 5 o'clock.

This computer deletes nothing by itself. So once a month, delete what is older than a year. Names and email addresses should not lie around for ever.

The other computer fetches. The server cannot delete anything there, so a burglar on the server cannot either.

The file holds names, email addresses and hashes of passwords. The disk of the other computer should be encrypted. **Also keep a copy of `.env`** in your password manager. It is not in the backup.

**What you lose:** everything since the last backup, so up to one day. If that is too much, run it more often.

## 3. Does the backup work?

```bash
DROP=1 bash deploy/restore.sh "$(ls backups/library-*.dump | tail -1)" library_try
```

It loads the newest backup into a new database, counts, and removes it again. The real library is not touched. Compare the numbers with the real ones:

```bash
docker compose exec database psql -U library -c \
  "SELECT (SELECT count(*) FROM books) AS books, (SELECT count(*) FROM members) AS members"
```

They should be nearly the same. Write the date and the time it took into your notes.

## 4. Repair: something is lost or broken

**First breathe. Then stop the damage.** The website shows an error meanwhile. That is better than a wrong library.

```bash
docker compose stop app worker
KEEP_ALL=1 bash deploy/backup.sh
ls -l backups/
```

Yes, a backup of the broken state. Perhaps you need something from it. With `KEEP_ALL=1`, nothing old is deleted. Also switch off the backup of the night until you are finished: `crontab -e`, and a `#` before the line.

Choose the last **good** file, from **before** the accident. Load it beside the broken database:

```bash
bash deploy/restore.sh backups/library-THE-GOOD-ONE.dump library_good
```

Look at the numbers. If they are right, swap the names:

```bash
docker compose exec database psql -U library -d postgres \
  -c "ALTER DATABASE library RENAME TO library_broken" \
  -c "ALTER DATABASE library_good RENAME TO library"
docker compose run --rm migrate
docker compose start app worker
```

(Have you gone back to an older version, and `migrate` says "Can't locate revision"? Then leave this line out.)

If it says that the database is being used by others, somebody is still inside. Is a `psql` open in another window?

Look at the website. After some days, when nobody misses anything, delete the broken one:

```bash
docker compose exec database dropdb -U library library_broken
```

**Only the rows of one table are missing, such as reviews?** Then do not swap. Everything else since last night would be lost. Load the backup into `library_good` as above, and copy only this table. Rows that are still there stay as they are:

```bash
docker compose exec -T database sh -c \
  'pg_dump -U library --data-only --inserts --on-conflict-do-nothing --table=reviews library_good \
   | psql -U library -d library --quiet --single-transaction -v ON_ERROR_STOP=1'
docker compose exec database dropdb -U library library_good
docker compose start app worker
```

If a book or a member was deleted in the meantime, it stops with "foreign key", and changes nothing.

**The whole server is gone?** Follow the [deploy guide](DEPLOY.md) up to step 4, with the new address in the A record, and with the old `.env` from your password manager. Bring the newest backup from the other computer:

```bash
scp library-backups/library-THE-NEWEST.dump keeper@THE-NEW-ADDRESS:library/backend/
```

Then on the new server, start only the database, load the backup, swap, and start the rest:

```bash
cd ~/library/backend
export COMPOSE_FILE=compose.yaml:compose.internet.yaml COMPOSE_PROFILES=app
docker compose up --detach --wait database
bash deploy/restore.sh library-THE-NEWEST.dump library_good
docker compose exec database psql -U library -d postgres \
  -c "ALTER DATABASE library RENAME TO library_empty" \
  -c "ALTER DATABASE library_good RENAME TO library"
```

Go on with step 5 of the deploy guide, but without the first librarian and the first book. They are in the backup.

## 5. Updates

**One at a time, and never on Friday evening.**

**One Python package.** On your own computer, on a new branch:

```bash
uv audit
uv tree --outdated --depth 1
uv add "fastapi==THE.NEW.NUMBER"
uv run pytest app
TEST_ON=postgres uv run pytest app
git diff --stat
```

`uv audit` names known holes, and those come first. Read the release notes of the package before the third line. Is it a package that only another package needs? Then `uv lock --upgrade-package NAME` instead of `uv add`, and `uv sync`.

All tests green? Commit `pyproject.toml` and `uv.lock`, and release (see "A new version" in the [deploy guide](DEPLOY.md)).

**The new version is bad.** Go back:

```bash
git switch --detach THE-LAST-GOOD-COMMIT
BACK=1 bash deploy/release.sh
```

Until the repaired version comes, start and stop only with `docker compose start` and `stop`, and **not** with `up`: the old code does not know the newest migration, and `up` would try to run it. When the repair is ready: `git switch main`, and then "A new version" in the deploy guide.

At home, this is how you go back: `git switch main`, then `git diff THE-LAST-GOOD-COMMIT -- pyproject.toml uv.lock` shows what is different, `git revert THE-BAD-COMMIT` takes it back, and `uv sync` installs the old packages again.

The tables stay. That works because old code must be able to live with new tables (lesson 43). If a migration has destroyed something, only part 4 helps.

**Caddy, Redis, Python and uv.** Their numbers are in `compose.internet.yaml`, `compose.yaml` and `Dockerfile`. Change one **at home**, test it, commit and push. If you change a file on the server, the next `git pull` will refuse. Then on the server, with a short break:

```bash
git pull --ff-only
docker compose up --build --detach --wait
```

**PostgreSQL, a small update** (16.x to 16.y). Our image is `pgvector/pgvector:1.0.0-pg16-trixie`. `1.0.0` is the number of pgvector, and `pg16` means "the newest 16 at the time when the image was built". So fetch it again, and look at the number:

```bash
bash deploy/backup.sh
docker compose pull database
docker compose up --detach --wait
docker compose exec database psql -U library -c "SELECT version()"
```

**PostgreSQL, from 16 to 17, is something else.** The new one cannot read the old files. Try it at home first:

1. `docker compose stop app worker`, then a backup, and copy it away.
2. In `compose.yaml`: the new image, and also a **new** name for the volume, such as `library-data-17`, in both places. So the old files stay as they are.
3. `docker compose up --detach --wait database`. It is empty.
4. Load the backup and swap, as in part 4 under "The whole server is gone?".
5. `docker compose up --build --detach --wait`, and look at the website. Keep the old volume for a month.

**The database password.** Make one with `openssl rand -hex 24`. It may hold only letters, digits and `-`. First change it in the database, then in `.env`, then restart. Between the first and the last command, the app has errors. So do it in a quiet hour:

```bash
docker compose exec database psql -U library -c "\password library"
nano .env
docker compose up --detach --wait
```

**And change the copy of `.env` in your password manager.** On the day when the server is gone, you need the right one.

**The server.** `sudo apt update && sudo apt upgrade`. If `/var/run/reboot-required` is there, choose a quiet hour and run `sudo reboot`. Everything should start by itself again (`restart: unless-stopped`). Look with `docker compose ps`.

## 6. The weekly look

```bash
ls -l backups | tail -3
df -h /
docker compose ps
docker compose logs --since 168h app worker | grep -E "ALARM|given up|CRITICAL"
docker compose exec database psql -U library -c \
  "SELECT id, kind, tries, run_at FROM jobs WHERE tries >= 5"
```

(The logs of a copy go away when it is replaced by a release. That is why "A new version" saves them first.)

- **No new backup?** Read `~/backup.log`. Repair it today.
- **The disk is over 80 % full?** Look with `docker system df`. Old images go with `docker image prune`. **Never** use `docker volume prune` or `docker compose down --volumes`. The books are in a volume.
- **Given-up jobs?** Read the log lines with their number. If the cause is repaired, let it run again: `docker compose exec database psql -U library -c "UPDATE jobs SET tries = 0 WHERE id = 7"`, with the number of the job. If nobody needs it any more: the same with `DELETE FROM jobs WHERE id = 7`.

## 7. It is slow, or it does not answer

Go from top to bottom, and stop when you find it.

| Question | Command | If yes |
|---|---|---|
| Is it only me? | `uv run python deploy/check_server.py library.example`, on another network | Your own network |
| Did we release today? | `git log -1 --format=%cd` | Go back (part 5). Look for the reason afterwards |
| Is a part not running? | `docker compose ps` | `docker compose logs --tail 50 NAME`, then `docker compose up --detach --wait` |
| Is the disk full? | `df -h /` | Part 6. A full disk stops PostgreSQL |
| Is the computer busy? | `docker stats --no-stream` | Which part? Go on below |
| Do many get 503 or 429? | `docker compose logs --since 10m app \| grep -c " 503 "` | Too many visitors. See below |
| Is the database waiting? | the question below | A lock, or a slow question |

```bash
docker compose exec database psql -U library -c \
  "SELECT pid, state, now() - xact_start AS since, wait_event_type, left(query, 60)
   FROM pg_stat_activity WHERE datname = 'library' AND state <> 'idle'
   ORDER BY since DESC"
```

Something that has been there for minutes blocks others. With its number from the column `pid`, this stops only its question: `docker compose exec database psql -U library -c "SELECT pg_cancel_backend(1234)"`. If its state is "idle in transaction", there is no question to stop. Then use `pg_terminate_backend` instead: it closes the whole connection.

**Too many visitors?** Look at the log: is it one address? Then the limits already slow it down. If they are real visitors, start more copies: `COPIES=4 bash deploy/release.sh`. How much our app can serve, and what fails first, is in lesson 100.

**A slow question?** `docker compose logs app | grep slow`. Lesson 47 shows how to go on.

## 8. Somebody has broken in

1. Close the library: `docker compose stop proxy`.
2. Do not delete anything. `docker compose logs --no-color > ~/evidence.log`, and `KEEP_ALL=1 bash deploy/backup.sh`. Switch off the backup of the night (`crontab -e`).
3. Change all secrets: the database password, the key for the AI, and your `ssh` keys. 4. Do not repair the server. Make a new one with the deploy guide, and load a backup from **before** the break-in (part 4).
5. **After** loading it, on the new server: end all logins, and look who is a librarian. The old backup has brought back the old ones.

   ```bash
   docker compose exec database psql -U library -c "DELETE FROM login_sessions"
   docker compose exec database psql -U library -c \
     "SELECT id, name, email FROM members WHERE is_librarian"
   docker compose exec app python -m app.make_librarian --remove EMAIL
   ```

6. Were data of members stolen? Then you may have to tell them and an authority, often within a few days. In the EU, it is 72 hours for the authority. Ask somebody who knows the law.

## 9. The diary

One line for each change. In half a year, it is the most useful page here.

| Date | What | Did it work? |
|---|---|---|
| | | |
