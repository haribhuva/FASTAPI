"""Step 2: DO NOT USE IN PRODUCTION. Two parcels from a stranger."""

from lessons.lesson_66_integrity.step1_works import pack, unpack


class Evil:
    """When pickle opens this, it calls print. It could call anything else."""

    def __reduce__(self) -> tuple:
        return print, ("--- a stranger's code runs on our server ---",)


if __name__ == "__main__":
    changed = [{"title": "Dune", "copies": 2_000_000}]
    print("changed parcel:", unpack(*pack(changed)))
    unpack(*pack([Evil()]))
