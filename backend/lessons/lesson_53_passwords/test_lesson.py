"""These tests check the claims of lesson 53."""

from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from lessons.lesson_53_passwords import step1_works, step3_better
from lessons.lesson_53_passwords.library import PEOPLE
from lessons.lesson_53_passwords.step2_breaks import crack, quick_hash
from lessons.lesson_53_passwords.step3_better import NOBODY, hasher, log_in


def test_identity_and_permission_are_two_questions() -> None:
    who = step1_works.log_in("asha@example.com", "Summer2026!")
    assert who == "asha@example.com"
    assert not step1_works.may_delete_books(who)


def test_quick_hashes_are_cracked_and_show_equal_passwords() -> None:
    stolen = {who: quick_hash(password) for who, password in PEOPLE.items()}
    assert stolen["ben@example.com"] == stolen["chitra@example.com"]
    assert set(crack(stolen)) == set(PEOPLE) - {"dev@example.com"}


def test_salt_makes_equal_passwords_look_different() -> None:
    first, second = hasher.hash("dragon123"), hasher.hash("dragon123")
    assert first != second
    assert hasher.verify("dragon123", first)
    assert hasher.verify("dragon123", second)


def test_only_the_right_password_opens() -> None:
    stored = {"ben@example.com": hasher.hash("dragon123")}
    assert log_in(stored, "ben@example.com", "dragon123") == "ben@example.com"
    assert log_in(stored, "ben@example.com", "dragon124") is None
    assert log_in(stored, "nobody@example.com", "there is no such member") is None


def test_an_old_weak_hash_is_replaced_at_the_next_login() -> None:
    weak = PasswordHash((Argon2Hasher(time_cost=1, memory_cost=1024),))
    stored = {"ben@example.com": weak.hash("dragon123")}
    assert log_in(stored, "ben@example.com", "wrong") is None
    assert "m=1024" in stored["ben@example.com"]
    assert log_in(stored, "ben@example.com", "dragon123")
    assert "m=65536" in stored["ben@example.com"]


def test_an_unknown_member_costs_the_same_work(monkeypatch) -> None:  # noqa: ANN001
    checked = []

    class Spy:
        def verify_and_update(self, password: str, stored: str) -> tuple[bool, None]:
            checked.append(stored)
            return False, None

    monkeypatch.setattr(step3_better, "hasher", Spy())
    log_in({}, "nobody@example.com", "guess")
    assert checked == [NOBODY]
