"""Step 1: the same questions each time, and we count."""

from app.check_answers import report, run
from app.fake_llm import FakeModel
from app.meaning import FakeEmbedder

if __name__ == "__main__":
    results = run(FakeModel(), FakeEmbedder())
    for name, value in report(results).items():
        print(f"{name:18} {value:.0%}")
