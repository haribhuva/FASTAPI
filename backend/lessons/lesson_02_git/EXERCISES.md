# Lesson 2: Exercises

Do these in the practice folder from the lesson. From `backend`, type
`cd practice/git`. Then type `pwd`.

> **Stop and check.** The answer must end in `practice/git`. Check this every time you
> start. One exercise creates a `.gitignore`, and in the wrong folder it would replace the
> real project's list.

## Easy: a third book

On `main`, add a book called `Kim` to the end of `books.txt`. Look at the difference,
stage the file, check the staging area, and commit it with a clear message.

## Medium: choose what to save

1. Create two files: `members.txt` with the word `Asha`, and `notes.txt` with the words
   `private notes`.
2. Commit **only** `members.txt`.
3. Type `git status`. Find `notes.txt` under `Untracked files`. **Untracked** means that
   Git has never saved it.
4. Make a new `.gitignore` in `practice/git` so that Git ignores `notes.txt`. Commit that
   rule too.
5. Show that `git status` no longer mentions `notes.txt`.

## Hard: two people change the same line

Edit `practice/git/books.txt` in VS Code. Press Ctrl+S to save **before** each Git command,
because Git sees only saved files.

1. On `main`, make a branch called `add-author`. There, change the line `Emma` to
   `Emma by Jane Austen`, and commit it.
2. Go back to `main`. Change the same line to `Emma (1815)`, and commit it.
3. Type `git merge add-author`. Git will report a conflict. That is expected.
4. Open `books.txt`. Work out what the lines with `<<<<<<<`, `=======` and `>>>>>>>`
   mean.
5. Repair the file so that it keeps both the author and the year. Save it.
6. Type `cat books.txt` and check that no marker lines remain.
7. Finish with `git add books.txt`, then `git commit -m "Keep the author and the year"`.

If you get lost, `git merge --abort` takes you back to before the merge. If you
forget `-m`, Git may open a text editor inside the terminal. In nano, press Ctrl+X to leave.
In vim, press Esc, type `:q!`, and press Enter.

When you finish, type `cd ../..` to return to `backend`.

## Quiz

1. What is the difference between `git add` and `git commit`?
2. You deleted a file with a password and committed the deletion. Is the password safe?
3. A password has been pushed by mistake. What makes it harmless?
4. When can `git restore` lose your work?
5. Is a Git repository on your laptop a backup?
