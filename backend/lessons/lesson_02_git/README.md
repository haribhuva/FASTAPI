# Lesson 2: Git basics

After this lesson you can save, compare and undo your work safely.

## 1. The problem

You change a working program. Now it is broken, and you cannot remember what it looked
like this morning.

So people make copies: `books_final`, `books_final2`, `books_REALLY_final`. Soon nobody
knows which one is right, what changed between them, or why.

## 2. First principles

To solve this we need three things:

1. A saved **snapshot** of the files at a moment we choose.
2. A short note that says why we saved it.
3. A link from each snapshot to the one before it, so that we have a history.

**Git** is a tool that does this. A snapshot with its note is called a **commit**. A
folder whose history Git keeps is a **repository**, or "repo".

Git does not save everything automatically. You choose what goes into each snapshot, so a
file passes through three places:

```mermaid
flowchart LR
    A["Your folder<br/>you edit here"] -- "git add" --> B["Staging area<br/>chosen for the next snapshot"]
    B -- "git commit" --> C["History<br/>saved snapshots"]
```

The **staging area** is the list of changes you have chosen for the next commit.

**In the library:** you put books on a trolley (staging). Then you photograph the trolley
and write a note under the photo (commit).

**Where this picture stops being accurate:** a commit also remembers every other file Git
already knows, not only the ones you just chose. And Git keeps the history on your own
computer. It is **not a backup** until you also send it to another place, such as GitHub,
a website that stores repositories. Sending it is called a **push**.

## 3. Make it work

We will use a separate practice folder, so your real project stays safe. From the
`backend` folder, type:

```bash
mkdir -p practice/git && cd practice/git
pwd
```

`mkdir -p` makes the folders, and `cd` moves into them. The `&&` means "continue only if
that worked".

> **Stop and check.** The answer to `pwd` must end in `backend/practice/git`. If it does
> not, do not type the next command. Open a new terminal and start again.
>
> If you ever run `git init` in the wrong folder, do not delete anything. Ask for help.

Now start a new repository there:

```bash
git init --initial-branch=main
git status
```

`git init` starts the history, and calls the first line of work `main`. `git status` shows
what has changed and what is staged. You will use it often. It says `No commits yet`.

**Coming back another day?** Type only `cd practice/git`, then `pwd` to check. Skip
`git init`.

### Save your first snapshot

```bash
echo "Dune" > books.txt
git add books.txt
git commit -m "Add the first book"
```

`echo "Dune" > books.txt` creates a file that contains the word Dune. **Take care with the
arrows:** one `>` replaces everything in the file, and two, `>>`, add to the end. The text
after `-m` is your note, called the **commit message**.

Git writes a name on each commit. If the commit stops with `Author identity unknown`, type
these with your own details, then try again. They apply only to this practice folder. Git
may suggest lines with `--global`, which change your whole computer, so use these instead:

```bash
git config user.name "Your Name"
git config user.email "you@example.com"
```

### Look before you save

Add a second book, then ask Git what changed. If a Git answer fills the screen and you
cannot type, press `q` to leave it:

```bash
echo "Emma" >> books.txt
git diff
```

Ignore the first few lines of the answer. It ends like this:

```text
 Dune
+Emma
```

A `+` marks a line that was added. A `-` marks a line that was removed.

Now save it, and look at the history:

```bash
git add books.txt
git diff --cached --stat
git commit -m "Add Emma"
git log --oneline
```

`git diff --cached --stat` lists what is in the staging area. `--cached` means "staged",
and `--stat` means "a short summary":

```text
 books.txt | 1 +
 1 file changed, 1 insertion(+)
```

**Make this check a habit.** Then `git log --oneline` shows the history, one line for each
commit, with the newest first:

```text
9e3a6f1 (HEAD -> main) Add Emma
eb70c22 Add the first book
```

The code on the left is the commit's name. Yours will be different. **HEAD** means "the
commit you are on now", so this says that you are here, on `main`.

### Undo a mistake

Spoil the file, then bring it back:

```bash
echo "oops" > books.txt
git restore books.txt
cat books.txt
```

`cat` shows what is in a file:

```text
Dune
Emma
```

> **Be careful.** `git restore` throws away edits that you have not staged or committed.
> Git cannot bring those edits back.

### Try an idea on a branch

A **branch** is a separate line of commits. You can try something there without changing
`main`.

```bash
git switch -c more-books
echo "Kindred" >> books.txt
git add books.txt
git commit -m "Add Kindred"
git switch main
cat books.txt
```

`git switch -c` creates a branch and moves to it. After you return to `main`, the file
shows only `Dune` and `Emma`. Kindred is still safe on the other branch.

### Bring the branch back

Joining another branch into the one you are on is called a **merge**. You are on `main`,
so this brings Kindred in:

```bash
git merge more-books
cat books.txt
```

Now `main` has all three books.

Sometimes both branches changed the **same line**. Git cannot know which one you want, so
it stops and asks. That is a **merge conflict**. Git puts both versions in the file:

```text
<<<<<<< HEAD
the line on the branch you are on
=======
the line on the other branch
>>>>>>> the-other-branch
```

You edit the file until it is right, delete the three marker lines, and save. Then
`git add` and `git commit` finish the merge. The hard exercise lets you practise this.

Our course works this way too. The lessons are on a branch called `course`, so `main` is
not disturbed.

### Go back to the project

`..` means "one folder up", so this goes up two:

```bash
cd ../..
pwd
```

The answer should end in `/backend`.

You can also watch the save-and-undo part as one program. It uses a temporary folder:

```bash
uv run python lessons/lesson_02_git/step1_works.py
```

## 4. Make it break

A **secret** is something like a password. Projects often keep secrets in a file called
`.env`. In [step2_breaks.py](step2_breaks.py), a tired developer types `git add .` The dot
means "everything in this folder". The password goes in too.

They notice, delete the file, and commit again. Is the secret safe now?

```bash
uv run python lessons/lesson_02_git/step2_breaks.py
```

The end of the output:

```text
Is the file still in the folder? False
But the older commit still has it:
$ git show HEAD~1:.env
PASSWORD=not-a-real-password
```

`git show HEAD~1:.env` means "show `.env` as it was one commit before this one". **Git did its job: it remembered.** Anyone
who has a copy of the repository can read the password.

If this ever happens to you:

1. Do not push.
2. **Replace the secret.** Change the password, so the old one opens nothing. This is the
   safe choice even if you think nobody saw it.
3. Only then think about cleaning the history, and ask for help with it.

## 5. Make it right

The fix is to stop the secret from entering the history at all.
[step3_better.py](step3_better.py) uses two safety nets:

1. A plain text file called **`.gitignore`**, in the repository's folder. Each line is a
   name that Git should ignore. Here it has one line: `.env`
2. Adding files **by name**, instead of `git add .`

```bash
uv run python lessons/lesson_02_git/step3_better.py
```

```text
Every file in this commit:
$ git ls-tree --name-only HEAD
.gitignore
books.txt
```

This lists the files in the commit. The password file is not there.

**Why it works:** Git does not offer an ignored file for saving, so you cannot add it by
accident.

**The limit:** `.gitignore` works only for files Git has not saved yet. If a file is
already in a commit, adding its name later does not hide it.

Look at this project's own [.gitignore](../../.gitignore), but do not change it. You will
find `.env` there.

## 6. Make it fast

We skip this step. For a project of this size, Git's speed is not a concern.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Small commits | You must stop and write a note | Do not commit half a change that leaves the program broken on `main` |
| Adding files by name | More typing | Some teams use `git add .` and then check the staging area. **In this project we never use it** |
| A new branch | It must be joined to `main` later, and the two may disagree | A tiny change in a project where you work alone may not need one |

## What changed in the Smart Library

Nothing in `app/` yet. We added `practice/` to `.gitignore`, so your experiments never
become part of the project.

## Remember

- Edit, `git add`, check, `git commit`.
- A commit is a snapshot with a reason.
- Deleting a file does not delete it from history.
- If a secret gets into Git, replace the secret.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- Git's own manual, version 2.53.0: `git-add`, `git-commit`, `git-restore`, `git-switch`,
  `git-merge` and `gitignore`
- [.gitignore](../../.gitignore) in this project
- All output above came from real runs. [test_lesson.py](test_lesson.py) checks the three
  programs, and checks that your real project does not store a `.env` file.
