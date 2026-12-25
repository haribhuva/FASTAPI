# Lesson 103: The maintenance guide

After this lesson you can look after the library alone: back it up, bring it back after an accident, update it, and find out at night why it is slow.

> You need PostgreSQL, and its programs `pg_dump`, `pg_restore`, `createdb`, `dropdb` and `psql` in version 16 **on your computer**. If they are missing, you can still read our results. The scripts and the database in this lesson are real, and only `docker` is a pretend one that passes the command on.

## 1. The problem

The library is online. Lesson 102 felt like the end. For the library, it was the beginning.

In the next years, a package will have a hole. The disk will fill up. Somebody will delete the wrong thing. And it will not happen while you have this course open in front of you. It will be in eleven months, at night, and you will have forgotten how it all works.

So today you write a letter to the person that you will be then.

## 2. First principles

Three ideas:

**1. A backup is a copy of the data, at another time and in another place.** Not every copy is one. A second database that follows the first one (lesson 47) deletes the wrong row, too, a moment later.

**2. Nobody needs a backup. People need a restore.** To **restore** means: to turn the file back into a working library. As long as you have not done this, you do not have a backup. You have a file, and hope.

**3. A guide is for somebody who is tired.** So it begins with what to do, and gives the reasons later. Such a guide is called a **runbook**.

Two questions help you to decide how much work you need:

- **How much may be lost?** With one backup each night, up to one day. (The technical name is RPO.)
- **How long may it take until all works again?** (RTO.) You only know this if you have tried it with a clock.

**In the library:** each evening, somebody copies the catalogue and takes the copy **home**. If the building burns, the copy is safe. And once a month, they take one drawer of the copy and check whether one can read the handwriting.

**Where this picture stops being accurate:** a copy on paper that is half finished looks half finished. A file does not. It has a name and a date, and lies there quietly. You will see this now.

## 3. Make it work

One backup by hand, while the library is open:

```bash
uv run python -m lessons.lesson_103_maintenance.step1_works
```

```text
we have a backup of 52 kB
```

(Your number will be a little different.) `pg_dump` writes the whole database into one file. Visitors may stay inside, and the file still shows **one** moment. That is the snapshot from lesson 38.

## 4. Make it break

Nobody makes a backup by hand each night. So we write a small script. [step2_breaks.py](step2_breaks.py) runs it for two nights:

```bash
pg_dump --username library --format=custom "$DATABASE" > "$FOLDER/library.dump"
echo "backup done"
```

Between the two nights, you have changed the password of the database, as lesson 60 told you. Nobody told the script.

```bash
uv run python -m lessons.lesson_103_maintenance.step2_breaks
```

```text
night 1: backup done, 74 kB
night 2: backup done, 0 kB
```

Read the second line again. The script says "backup done". And it has not only failed. **It has destroyed the good backup of the night before.** The sign `>` empties the file, before `pg_dump` has even begun.

It will say "backup done" each night, for months. You notice it on the day when you need the file.

## 5. Make it right

### A script that fails loudly

[deploy/backup.sh](../../deploy/backup.sh) does five things differently:

1. `set -euo pipefail`: it stops at the first error, and does not say "done".
2. Each backup has its own name, with the date.
3. It writes into a file with the ending `.part`. Only when it is complete does it get its real name.
4. It opens the file once, and reads the list of contents.
5. Old backups go only **after** the new one is there. Only files with our own names go, and the newest 7 always stay.

After an accident, use `KEEP_ALL=1`. Otherwise you save the broken library, and at the same moment perhaps delete the last good backup, because it is too old.

And `umask 077` makes sure that only you can read the file. It holds the email addresses of all members.

### A restore that destroys nothing

[deploy/restore.sh](../../deploy/restore.sh) loads a file into a **new** database, and never into one that exists. If something goes wrong, the library is as it was. At the end, it counts: so many books, so many members.

When everything is right, the two databases change their names. This takes a moment, and you can also undo it.

[step3_better.py](step3_better.py) plays the whole drama: a good backup, a bad night, an accident, and the repair.

```bash
uv run python -m lessons.lesson_103_maintenance.step3_better
```

```text
a bad night: exit code 1, and we still have 1 good backup
reviews after the accident: 0
migration: 0007
books: 2000
members: 50
loans: 0
reviews: 3000
The backup is in the database library_practice_299122_copy.
reviews after the repair: 3000
```

The accident was a `DELETE FROM reviews` without a `WHERE`. This happens to people with much experience, too.

We also cut a backup in the middle, and tried to load it. The first version of our script left a half-filled database behind. We noticed it only because we **tried** it. Now it cleans up.

### The library cleans up behind itself

What nobody needs any more should go. Otherwise the tables grow for ever, and it is also private data that nobody needs. [app/clean_up.py](../../app/clean_up.py) deletes

- logins that have ended,
- keys against double loans (lesson 40) after 7 days,
- bills of the AI (lesson 96) after 90 days.

The worker does it once an hour. What it does **not** delete: jobs that were given up. Somebody must look at them.

### The guide

[docs/MAINTENANCE.md](../../docs/MAINTENANCE.md) is the letter to yourself:

| Part | When you need it |
|---|---|
| 1. The calendar | To know what is due |
| 2. Backup, and 3. Does it work? | Each night, and each month |
| 4. Repair | On a very bad day |
| 5. Updates | Each month |
| 6. The weekly look | Ten minutes each week |
| 7. It is slow | Tonight |
| 8. Somebody has broken in | Hopefully never |
| 9. The diary | After each change |

Read part 4 **now**, once, while nothing is burning.

### How to update without fear

A package of last year has known holes (lesson 61). But an update can break something. This order takes the fear away:

1. **One** package at a time. If something breaks, you know which one it was.
2. Read what has changed.
3. All tests, on both databases.
4. A backup, then the release (lesson 80).
5. If it is bad: go back at once, and think afterwards.

## 6. Make it fast

How long does it take? With the practice library of lesson 100:

```bash
uv run python -m lessons.lesson_103_maintenance.measure
```

| | In the database | The file | Backup | Restore and count |
|---|---|---|---|---|
| 10,000 books | 17 MB | 0.2 MB | 0.7 s | 1.4 s |
| 100,000 books | 46 MB | 1.9 MB | 1.5 s | 5.1 s |

The file is much smaller, for two reasons: it is compressed, and it holds no indexes. It only says that there was one. So the restore must build all of them again. That is why it takes longer.

(Our invented books are very similar, so they can be compressed very well. Real ones need more room.)

But look at the whole repair: you must notice the accident, find the guide, choose the right file, and look at the numbers twice. That takes much longer than 5 seconds. **Only the drill shows you your real time.**

## 7. Trade-offs

| Choice | What it costs | When it is not enough |
|---|---|---|
| One backup each night | Up to a day of loans and reviews is lost | For a shop or a bank. PostgreSQL can also save each change at once (its name is "point-in-time recovery"). This is much more work |
| 14 days of backups | A little disk | If somebody notices an accident only after a month. Then also keep one for each month |
| Keeping backups long | More private data in more places. Who has deleted their account is still in there | If you have promised to delete everything. Write down how long you keep them |
| A release and updates by hand | One hour each month | If you have ten such apps |

## What changed in the Smart Library

- [deploy/backup.sh](../../deploy/backup.sh), [deploy/restore.sh](../../deploy/restore.sh) and [docs/MAINTENANCE.md](../../docs/MAINTENANCE.md) are new.
- [app/clean_up.py](../../app/clean_up.py) is new, and [app/worker.py](../../app/worker.py) starts it once an hour.
- Git ignores the folder `backups/`. Private data does not belong into a repository.

## Remember

- A backup that nobody has restored is only hope.
- A script must fail loudly.
- Never restore over the only thing that you still have.
- One update at a time, and always with a way back.
- Write the guide for somebody who is tired. It will be you.

Now try the [exercises](EXERCISES.md). After that comes the last [checkpoint](../checkpoint_g/README.md): a drill with your own guide.

## Sources and checks

- [PostgreSQL: pg_dump](https://www.postgresql.org/docs/16/app-pgdump.html): "It makes consistent backups even if the database is being used concurrently"
- [PostgreSQL: pg_restore](https://www.postgresql.org/docs/16/app-pgrestore.html), about `--single-transaction`
- [PostgreSQL: Continuous archiving and point-in-time recovery](https://www.postgresql.org/docs/16/continuous-archiving.html)
- [Google SRE Book: Data Integrity](https://sre.google/sre-book/data-integrity/): "No one really wants to make backups; what people really want are restores"
- [uv: Upgrading locked packages](https://docs.astral.sh/uv/concepts/projects/sync/)
- [test_lesson.py](test_lesson.py) runs both scripts against a real database.
