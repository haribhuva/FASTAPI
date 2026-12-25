# Lesson 81: Exercises

## Easy: a layer or a detour?

Would you make an own function or class for it?

1. "A member may borrow only if they have no overdue books." The website and a machine at the entrance both need it.
2. `get_member(id)`, which only calls `db.get(Member, id)`, and is used once.
3. A difficult question for the ten best books, used on the start page and in a weekly letter.
4. `BookManagerFactory`, because every other project has one.

## Medium: bring a book back

In `my_service.py`, write a service `bring_back(db: Session, loan_id: int) -> Book`. It deletes the loan, and puts the copy back on the shelf. If there is no such loan, it raises `NoSuchLoanError`, which you write yourself.

It must not know HTTP, and it must not commit. Test it without a web app in `test_my_service.py`. After a `rollback`, everything must be as before.

## Hard: exchange two books

"Bring back Emma, and take Dune for it." If Dune cannot be lent, Emma must **stay** with the member.

In `my_exchange.py`, write `exchange(engine, loan_id: int, new_book_id: int, member_id: int) -> bool`. Use `bring_back` from your last exercise, and `lend_book` from `step3_better.py`. Why is this only possible because neither of them commits?

## Quiz

1. What does a service know, and what does it not know?
2. Why does a service raise its own error, and no `HTTPException`?
3. Why should it not commit?
4. Name a good reason for a repository, and a weak one.
5. When is it time for a new layer?
