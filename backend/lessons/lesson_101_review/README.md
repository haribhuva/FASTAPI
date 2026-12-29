# Lesson 101: A full security review

After this lesson you can look for weaknesses in a whole app, rank them, repair the worst first, and say honestly what is still open.

> Attack only your own local app.

## 1. The problem

Since lesson 51, we have built many walls: passwords, limits, rights, careful headers, a budget for the AI. Each one has its tests, and all are green.

Is the library safe now?

We do not know. We tested each wall. But nobody has walked **around the whole house**. And whoever builds a wall sees the wall, and not the gap beside it.

## 2. First principles

A **security review** is a search with a plan. It answers four questions, in this order:

1. **What do we have to lose?** The data of the members, the books on the shelves, money for the AI, and the open door for everybody.
2. **Who could want it?** A bored visitor, a member with a grudge, a robot that tries all websites, a librarian who makes a mistake.
3. **How would they do it?** Here you change sides, and try.
4. **What do we repair first?** You never have time for everything.

For the last question, give each finding two numbers from 1 to 3:

- **How likely** is it? 1: hardly anybody does this. 3: it will happen.
- **How bad** is it? 1: annoying. 3: the library or its people suffer.

Multiply them. This is the **risk**. A 9 comes first.

**In the library:** once a year, somebody walks around the building in the evening, tries every window, and writes a list. A broken window on the ground floor comes before a loose tile on the roof.

**Where this picture stops being accurate:** a building has perhaps fifty windows, and you can see them. Software has thousands of ways in, and new ones come with each change. So a review never proves that there are no holes. It only finds some of them before others do.

And the numbers are guesses. A risk of 6 is not "twice as bad" as 3. They only help you to put a list in order, and to talk about it.

## 3. Make it work

Most people begin with a list, such as those of OWASP (lessons 69 and 98). That is a good beginning. [step1_works.py](step1_works.py) goes through a small one, with the real app:

```bash
uv run python -m lessons.lesson_101_review.step1_works
```

```text
good  short passwords are refused
good  changes need a login
good  foreign pages are refused
good  foreign host names are refused
good  careful headers are there
good  no secret in the answer
```

(In between, the app writes some lines of its own log. We leave them out in this lesson.)

Everything is good. A list asks: **"Is the wall there?"** It does not ask what somebody can do who follows all the rules.

## 4. Make it break

Now the other question: **"I am one person, and I want to do harm. What is allowed?"**

There are 20 books with 3 copies each on the shelves. Each member may have 5 books (lesson 64). [step2_breaks.py](step2_breaks.py) shows the app with two old holes:

```bash
uv run python -m lessons.lesson_101_review.step2_breaks
```

```text
one person, 40 invented members: 0 copies are left
a word with 1000 letters: 0.09 s
a word with 2000 letters: 0.34 s
a word with 4000 letters: 1.37 s
```

**The first line.** The limit of 5 books works. But one person can be 40 members. We never check an email address, so `invented-7@example.com` is good enough. Then all shelves are empty, and only a librarian can bring the books back. No wall was broken. **The gap was between two walls.**

**The other lines.** This is the filter from lesson 98 that removes links from the answers of the AI. Twice the letters need four times as long. With 8,000 letters, it needs more than 5 seconds. And one search with a pattern is a single step for Python. It does not pass on the pen (lesson 20) until it has finished. So meanwhile, this process serves nobody else. A visitor only has to bring the model to write one very long word.

Such an attack is called **ReDoS**: a search pattern (a regular expression) that takes extremely long for some texts. The old pattern began with `\S*`, "as many signs as you like". So Python tried it from the first letter, then from the second, then from the third, each time until the end.

## 5. Make it right

### Somebody else must look

We did not find these two holes ourselves. The review was done by somebody who had not built the app, and who did not know what we thought of it. Here it was an AI, with only the code and this task: "Find real weaknesses. Prove them with a script, or say that you have only read the code."

Then **we** checked each finding. An outside eye sees more, but it can also be wrong.

If you work alone, wait a week, and then look with these questions:

- For each **route**: who may call it? With whose number? How often? What does one call cost us?
- For each **table**: who can fill it? Who empties it again? Who can delete a row?
- For each **wait**: what do I hold in my hand while I wait? A thread, a connection, a place?
- For each **helper** (AI, Redis, database): what if it is slow, and not dead?
- For each **person**: what can they not do, although they need it? For example, take something back.

### First a test that fails

For each repair, the same order as always: write a test that shows the hole, see it red, repair, see it green. They are all in [app/test_review_findings.py](../../app/test_review_findings.py).

One of them is worth a closer look. When you join, the app calculates a slow hash (lesson 53). Only 4 may do this at once, and the others wait for a seat. But they already held one of the 30 places at the database (lesson 100). 30 of them are enough to take all places. We tried it with 55, and then others only got a `503`. The repair is only another order: **first the seat, then the place.**

```python
def join(
    seat: HashingSeat,
    new_member: NewMember,
    request: Request,
    db: Db,
) -> Member:
```

### The list

[step3_better.py](step3_better.py) repeats both attacks, and then prints everything that we have found:

```bash
uv run python -m lessons.lesson_101_review.step3_better
```

```text
one person, 10 members accepted: 10 copies are left
a word with 4000 letters: 0.0008 s

risk
   9 OPEN     one person invents many members, and borrows everything
   9 repaired too many visitors at once: the app stands still
   6 OPEN     no way to delete an account, or to get a new password
   6 repaired 55 people who join block all others
   6 repaired an AI answer that comes too late is booked as free
   6 repaired nobody can delete a review, or take a right away
   4 repaired a search with two letters reads all books
   4 repaired a very long word in an AI answer stops the app
   4 repaired all visitors with IPv6 look like one
   3 OPEN     joining tells who is a member already
   3 OPEN     the app is the administrator of the database
   3 repaired a stranger joins with the address of a future librarian
   2 repaired the logs fill the disk
```

Two of them need a sentence. **IPv6:** behind our proxy, all visitors with IPv6 could arrive with one and the same address, and then they share one limit (lesson 79). Now the proxy takes only IPv4. **The future librarian:** somebody joins with the email address of your colleague, before the colleague does. Then you make this stranger a librarian. Now the command shows the number and the name, and asks.

**Look at the first line. We have not solved it.** One address may now bring 10 new members, and then one in 10 minutes. And the bell rings: the log says `ALARM: 10 times join_blocked`. So the attack is slower, and we notice it. But 50 of 60 books are still gone, and somebody with many addresses is not stopped at all.

The real solution: a new member must show that the email address is theirs, by a link in a letter. Or a librarian must confirm them. For the first way, we need a mail service, and we have none. The second way needs no mail. But then nobody can borrow until a librarian has time. We did not want to decide this for you. So it stays open, and it stands at the top, where everybody sees it. **If your library is on the internet, build this first.**

**An open risk that is written down is a decision. One that nobody has written down is a surprise.**

### The open list of the Smart Library

| Risk | Until it is solved | What would solve it |
|---|---|---|
| Invented members (9) | The limit, the bell, and a librarian who looks | A letter with a link, or a librarian confirms |
| No deleting of accounts, no new password (6) | A person writes to you, and you do it in the database | Routes for both. The second one needs letters |
| Joining tells who is a member (3) | The limit, and the bell `join_known_email` | The same answer for all, and the rest in a letter |
| The app may do everything in the database (3) | We know no way to bring in foreign SQL (lesson 63) | A second user for the app, without the right to change tables |

And one more, which we could not test: whether a real provider takes money for an answer that we no longer waited for. Now we book the highest price, for each try. So the budget is rather too careful.

## 6. Make it fast

What does one bad request cost **us**, before and after?

```bash
uv run python -m lessons.lesson_101_review.measure
```

| Letters in one word | Old filter | New filter |
|---|---|---|
| 1,000 | 86 ms | 0.2 ms |
| 2,000 | 343 ms | 0.4 ms |
| 4,000 | 1,374 ms | 0.7 ms |
| 8,000 | 5,491 ms | 1.5 ms |

And the search, with 100,000 books:

| Search for | Time in the database |
|---|---|
| `zq` | 254 ms |
| `zqx` | 2.1 ms |

The index from lesson 100 knows groups of **three** letters. With two letters that are in no title, PostgreSQL reads all books. For the visitor, both requests cost the same. For us, one is 100 times as expensive. Attackers look for exactly this. So the app now refuses words without three letters in a row.

## 7. Trade-offs

| Choice | What it costs | When it is wrong |
|---|---|---|
| At least three letters in the search | Nobody finds the book "Up". Languages with short words, such as Chinese, suffer most | If such titles matter to you. Then find another way for short words |
| 10 new members from one address | A school class behind one address must wait | At a school. Then make the number larger |
| Repair everything at once | Weeks without a release, and many new mistakes | Nearly always. The worst first |
| Leave a risk open | You carry it | If it is a 9, and you have the means to solve it |

## What changed in the Smart Library

- [app/members.py](../../app/members.py): a limit for new members, and the right order of waiting. [app/login.py](../../app/login.py) has the same order now.
- [app/reviews.py](../../app/reviews.py): `DELETE /books/{book_id}/reviews/{member_id}`, for the writer and for librarians. The summary of the AI goes too, because it could repeat what was deleted.
- [app/make_librarian.py](../../app/make_librarian.py) shows the number and the name, and asks. With `--remove`, it takes the right away and ends all logins.
- [app/ai_text.py](../../app/ai_text.py): the filter works word by word.
- [app/ai_budget.py](../../app/ai_budget.py): an answer that came too late stays on the bill.
- [app/books.py](../../app/books.py): the search needs three letters.
- [compose.yaml](../../compose.yaml): the logs have a largest size. [compose.internet.yaml](../../compose.internet.yaml): the proxy listens only on IPv4. (In December 2026, both started with the real Docker.)

## Checklist

- [ ] Every route is in a list "who may do this", and a test compares it.
- [ ] For each route, you know what one call costs, and how often one person may call it.
- [ ] Somebody who has not built it has looked.
- [ ] Each finding has a proof, or the note "only read".
- [ ] Each repair has a test that was red before.
- [ ] The open risks are written down, with the worst one first.
- [ ] `uv audit` was run today (lesson 61).
- [ ] The date of the next review is in your calendar.

## Remember

- A list finds missing walls. Changing sides finds the gaps between them.
- Risk is how likely, times how bad. The worst comes first.
- While you wait for one thing, hold nothing that others need.
- A review never proves that an app is safe.
- Write down what is open.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP: Risk Rating Methodology](https://owasp.org/www-community/OWASP_Risk_Rating_Methodology), a longer way to do it
- [OWASP: Regular expression Denial of Service](https://owasp.org/www-community/attacks/Regular_expression_Denial_of_Service_-_ReDoS)
- [PostgreSQL: pg_trgm](https://www.postgresql.org/docs/16/pgtrgm.html), about words without a group of three letters
- [test_lesson.py](test_lesson.py) checks the claims of parts 3 to 5.
