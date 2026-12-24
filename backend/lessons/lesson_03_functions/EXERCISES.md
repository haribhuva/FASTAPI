# Lesson 3: Exercises

Make a new file called `my_rules.py` in the `lesson_03_functions` folder, and write your
answers there. Run it from `backend` with:

```bash
uv run python lessons/lesson_03_functions/my_rules.py
```

## Easy: a friendly label

Write a function called `book_label` that takes a title and an author, and gives back text
such as `Emma by Jane Austen`. Add type hints. Print the answer for two books.

Hint: use text with an `f` before the quotes. Put your `print` lines at the bottom, under
`if __name__ == "__main__":`, as in [step1_works.py](step1_works.py). The hard exercise
needs this.

## Medium: a fee with a limit

No member should pay more than 100 rupees for one book. Write `capped_fee(days_late)`. It
charges 5 rupees a day, but never gives back more than 100. It must refuse text and
negative numbers.

Before you run it, write down the answers you expect for 0, 3, 20 and 21 days. Then print all
four, and compare.

Last, add `print(capped_fee("3"))` and run it again. The program should stop with a
traceback that ends in `TypeError`. **That is success.** Now delete that line.

## Hard: tests of your own

Importing a file runs everything in it, except the part under
`if __name__ == "__main__":`. So first check that `my_rules.py` runs without an error.

1. Make a file called `test_my_rules.py` in the same folder. Start it with:

   ```python
   import pytest

   from lessons.lesson_03_functions.my_rules import capped_fee
   ```

2. Write tests for 0, 3, 19, 20 and 21 days, for text, and for a negative number.
3. Run them with `pytest`, not with `python`:
   `uv run pytest lessons/lesson_03_functions/test_my_rules.py`
4. Now damage the rule on purpose: change the limit from 100 to 1000 everywhere it appears
   in `my_rules.py`. Run the tests again. At
   least one must fail. If none does, your tests are missing something.
5. Repair it.

## Quiz

1. What is the difference between `3` and `"3"`?
2. Will Python stop you from passing text to `days_late: int`?
3. When do you raise a `TypeError`, and when a `ValueError`?
4. Why is a bare `except:` dangerous?
5. You will search a list of ten books once. Should you build a dictionary first?
