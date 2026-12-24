"""Step 2: DO NOT USE IN PRODUCTION. Secrets in code, and settings never checked."""

import os

# The mistake: everybody who can read this file, or its Git history, has it.
MAIL_PASSWORD = "not-a-real-password"

# The mistake: a setting from outside is always text, so "False" is not False.
DEBUG = os.environ.get("LIBRARY_DEBUG", "False")

# The mistake: a missing setting is noticed only when somebody needs it.
API_KEY = os.environ.get("LIBRARY_API_KEY")

if __name__ == "__main__":
    print("Mail password:", MAIL_PASSWORD)
    if DEBUG:
        print("Debug is ON. Private details may be shown to visitors.")
    print("The app has started. Everything looks fine.")
    print("... three hours later, a member asks for help ...")
    print("Key starts with:", API_KEY[:4])
