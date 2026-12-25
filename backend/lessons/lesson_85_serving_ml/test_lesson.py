"""These tests check the claims of lesson 85."""

import pickle
from collections.abc import Iterator
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from lessons.lesson_85_serving_ml import step2_breaks, step3_better
from lessons.lesson_85_serving_ml.danger import LooksLikeAModel
from lessons.lesson_85_serving_ml.library import ReviewModel, load, save, train


@pytest.fixture(scope="module")
def model() -> ReviewModel:
    return train()


@pytest.fixture(scope="module")
def file(model: ReviewModel, tmp_path_factory: pytest.TempPathFactory) -> Path:
    path = tmp_path_factory.mktemp("model") / "reviews.npz"
    save(model, path)
    return path


@pytest.fixture
def client(file: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setattr(step3_better, "FILE", file)
    with TestClient(step3_better.app) as client:
        yield client


def test_the_saved_model_answers_like_the_first_one(
    model: ReviewModel, file: Path
) -> None:
    text = "a wonderful and funny book"
    assert load(file).predict(text) == model.predict(text) > 0.7
    assert model.predict("boring and much too slow") < 0.3


def test_it_does_not_understand_not(model: ReviewModel) -> None:
    assert model.predict("not boring at all") < 0.5


def test_the_file_is_read_only_once(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(_: Path) -> ReviewModel:
        raise AssertionError("loaded again")

    monkeypatch.setattr(step3_better, "load", fail)
    answer = client.post("/mood", json={"text": "I loved it"}).json()
    assert (answer["mood"], answer["model"]) == ("good", "reviews-1")
    assert client.post("/mood", json={"text": "?!"}).json()["mood"] == "unsure"
    assert client.post("/mood", json={"text": "a" * 2_001}).status_code == 422


def test_step_2_reads_the_file_each_time(
    file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    loaded = []

    def count(path: Path) -> ReviewModel:
        loaded.append(path)
        return load(path)

    monkeypatch.setattr(step2_breaks, "FILE", file)
    monkeypatch.setattr(step2_breaks, "load", count)
    client = TestClient(step2_breaks.app)
    for _ in range(3):
        client.post("/mood", json={"text": "I loved it"})
    assert len(loaded) == 3


def test_without_the_file_the_app_does_not_start(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(step3_better, "FILE", tmp_path / "missing.npz")
    with pytest.raises(FileNotFoundError), TestClient(step3_better.app):
        pass


def test_a_pickle_runs_code_and_our_way_refuses_it(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    pickle.loads(pickle.dumps(LooksLikeAModel()))
    assert "running on your computer" in capsys.readouterr().out
    evil = tmp_path / "evil.npz"
    np.savez(evil, meanings=np.array([LooksLikeAModel()], dtype=object))
    with pytest.raises(ValueError, match="allow_pickle"):
        load(evil)
    assert capsys.readouterr().out == ""
