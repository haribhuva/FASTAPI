# Lesson 66: Exercises

## Easy: is the hash enough?

Would a simple hash help, or do we need a signature?

1. A file is copied to a USB stick. Was it copied without a mistake?
2. A shop writes the price into a hidden field of the page, and reads it back.
3. A service tells us over the internet: "Loan 7 has been paid."
4. The website of a package shows its hash. You downloaded the package from another place.

## Medium: every parcel only once

In `my_replay.py`, write `pack(number, books)` and a class `Office` with `unpack(parcel, seal)`. The number of the parcel is **inside** the sealed content. The office accepts only numbers that are larger than the last one, and otherwise raises `BadParcelError`.

Test: the same parcel twice, an old parcel after a new one, and a changed number.

```bash
uv run pytest lessons/lesson_66_integrity/test_my_replay.py
```

Think: why does it not help to write the number next to the parcel, and not into it?

## Hard: a partner that we trust only a little

With `hmac`, we could make a parcel ourselves and say: "The partner sent it." With two keys, this is impossible.

In `my_two_keys.py`, use `Ed25519PrivateKey` from `cryptography.hazmat.primitives.asymmetric.ed25519`:

- `private = Ed25519PrivateKey.generate()` and `public = private.public_key()`
- `private.sign(parcel)` returns the signature, as bytes.
- `public.verify(signature, parcel)` returns nothing, or raises `cryptography.exceptions.InvalidSignature`.

Write `unpack(parcel, signature, public) -> list[dict]`, with the same order as in step 3. Test a good parcel, a changed one, and one that somebody else signed with **their** private key.

## Quiz

1. Why does a hash next to the data not stop an attacker?
2. Why is it dangerous to open a pickle "only to have a look"?
3. Why do we check the seal before we read the content?
4. Why do we check the content even with a good seal?
5. What is a replay?
