# Lesson 2: Solutions

## Easy

```bash
echo "Kim" >> books.txt
git diff
git add books.txt
git diff --cached --stat
git commit -m "Add Kim"
```

Use two arrows, `>>`. One arrow would replace the whole list. `git diff` would have shown
you that mistake, because the other books would have a `-` beside them.

## Medium

First type `pwd` and check that the answer ends in `practice/git`.

```bash
echo "Asha" > members.txt
echo "private notes" > notes.txt
git add members.txt
git commit -m "Add the first member"
git status

echo "notes.txt" > .gitignore
git add .gitignore
git commit -m "Ignore private notes"
git status
```

The last command says `nothing to commit, working tree clean`. The file `notes.txt` is
still in your folder. Git is only ignoring it.

We commit `.gitignore` itself so that everyone who works on the project gets the same
protection.

## Hard

After `git switch -c add-author`, the edit and commit, then `git switch main`, the second
edit and commit, and `git merge add-author`, the file contains these lines, with your other
books around them:

```text
<<<<<<< HEAD
Emma (1815)
=======
Emma by Jane Austen
>>>>>>> add-author
```

- Between `<<<<<<< HEAD` and `=======` is the line from the branch you are on, `main`.
- Between `=======` and `>>>>>>> add-author` is the line from the other branch.

Git cannot know which one you want, so it asks. Replace those five lines with one
correct line, and leave the other books alone:

```text
Emma by Jane Austen (1815)
```

Then finish:

```bash
git add books.txt
git commit -m "Keep the author and the year"
```

A conflict is not an error you caused. It is Git refusing to guess.

## Quiz

1. `git add` chooses changes for the next snapshot. `git commit` saves the snapshot.
2. No. The older commit still contains it.
3. Replacing it, so that the old password no longer opens anything. Deleting the file, or
   cleaning the history, does not help if somebody already has a copy.
4. When you have edits that you have not staged or committed. It replaces them.
5. No. If the laptop is lost, the history is lost too. It becomes a backup only when a
   copy is also kept somewhere else.
