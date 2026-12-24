# Lesson 65: Exercises

## Easy: which attack is it?

Guessing, spraying, stuffing, or an honest person?

1. From one address: 300 different accounts, each with `Welcome2026`, one try each.
2. One account, 4 wrong tries, then a right one.
3. One account, 2,000 different passwords in an hour.
4. 5,000 accounts, each with **another** password, one try each, and some of them are right.

## Medium: one house, many numbers

With IPv6, the newer kind of internet addresses, a home has not one number, but a whole block with billions of them. An attacker takes a new number for each try, and always has a full bucket.

In `my_house.py`, write `house(address: str) -> str`. For IPv4, it returns the address itself. For IPv6, it returns the block, which is the first 64 bits, such as `2001:db8:1:2::/64`. If the text is no address (the test client is called `testclient`), return it unchanged.

Our app does this already, in `app/limits.py`. Try it yourself before you look.

Hint: `ipaddress.ip_network((address, 64), strict=False)`. Then prove with `Guard` from step 3 that 100 addresses of one house together get only 5 tries.

```bash
uv run pytest lessons/lesson_65_login_guessing/test_my_house.py
```

## Hard: the friend with the stamp

A big attack comes from thousands of addresses. We would like to close Asha's account for **strangers**, but not for Asha.

Idea: after a good login, her browser gets a **stamp** for this account, which stays for months. It is no login. It only says: "this device has been here before."

In `my_stamp.py`, write `make_stamp(email) -> str` and `is_known(email, stamp) -> bool`, with `hmac` (lesson 56). Then write `StampGuard`, which has the same rules as `Guard`, and one more: for each account, all **strangers** together get 50 tries, and then one in 10 seconds. Who has a good stamp is not touched by this rule. Only tries that pass the other two limits count here. (Why?)

Test: 1,000 addresses attack Ben. Without a stamp, Ben waits at a new address. With the stamp, he gets in. What can an attacker still do who has stolen a stamp?

## Quiz

1. Why is it dangerous to lock an account after five wrong tries?
2. Why do we count before the check, and not after it?
3. Why does the address not get a full bucket after a good login?
4. Why does the rule "one capital letter and one digit" help so little?
5. What helps against passwords that were stolen from another website?
