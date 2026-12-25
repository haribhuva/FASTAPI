"""A pickle file is a program. This one is harmless. DO NOT USE IN PRODUCTION."""

import pickle
import sys


class LooksLikeAModel:
    """Whoever loads it runs what stands here."""

    def __reduce__(self) -> tuple[object, tuple[str]]:
        return (print, ("I am a program, and I am running on your computer!",))


if __name__ == "__main__":
    file = pickle.dumps(LooksLikeAModel())
    print(f"the 'model' has {len(file)} bytes. We only load it:", file=sys.stdout)
    pickle.loads(file)
