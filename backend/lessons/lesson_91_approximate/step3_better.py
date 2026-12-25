"""Step 3: go on searching until there are enough rows."""

from lessons.lesson_91_approximate.step2_breaks import rare_rows

GO_ON = "SET LOCAL hnsw.iterative_scan = strict_order"

if __name__ == "__main__":
    print("rows for each question:", rare_rows(GO_ON))
