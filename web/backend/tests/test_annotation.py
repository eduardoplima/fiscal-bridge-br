from __future__ import annotations

import pytest

from app.data import read_csv

URL = "/api/v1/annotation/items"
LABOUR = {"object": "mão de obra", "activity": "atividade típica"}


def test_queue_and_next_pending(client):
    assert client.get(URL).json() | {"items": None} == {"total": 3, "done": 0, "next_pending": 1, "items": None}
    first = client.post(f"{URL}/1", json=LABOUR)
    assert first.status_code == 201
    assert (first.json()["next_pending"], first.json()["done"]) == (2, 1)
    # after the last item, the queue goes back to the one left behind
    assert client.post(f"{URL}/3", json=LABOUR).json()["next_pending"] == 2
    assert client.post(f"{URL}/2", json={"object": "não é serviço"}).json()["next_pending"] is None
    queue = client.get(URL).json()
    assert (queue["done"], queue["next_pending"]) == (3, None)
    assert queue["items"][0]["object"] == "mão de obra"
    assert queue["items"][1]["excerpt"].endswith("…")


def test_neighbours(client):
    assert [client.get(f"{URL}/{n}").json()[k] for n in (1, 3) for k in ("previous", "next")] == [None, 2, 2, None]


def test_spans_count_characters_with_accents(client):
    text = client.get(f"{URL}/1").json()["text"]
    at = text.index("médicos")
    spans = [{"start": at, "end": at + 7}, {"start": 0, "end": 8}]
    label = client.post(f"{URL}/1", json=LABOUR | {"spans": spans}).json()["label"]
    assert [text[s["start"]:s["end"]] for s in label["spans"]] == ["Plantões", "médicos"]


def test_correction_keeps_the_history(client, settings):
    client.post(f"{URL}/1", json=LABOUR | {"note": " a,\n \"b\" "})
    client.post(f"{URL}/1", json={"object": "não é serviço"})
    label = client.get(f"{URL}/1").json()["label"]
    assert (label["object"], label["activity"], label["annotator"]) == ("não é serviço", "", "Test")
    rows = read_csv(settings.annotation_labels_file)
    assert [r["object"] for r in rows] == ["mão de obra", "não é serviço"]
    assert rows[0]["note"] == 'a, "b"'


@pytest.mark.parametrize("body", [
    {"object": "outro"},
    {"object": "mão de obra"},
    {"object": "mão de obra", "activity": "outra"},
    {"object": "não é serviço", "activity": "atividade típica"},
    {"object": "não é serviço", "spans": [{"start": 0, "end": 2}]},
    LABOUR | {"spans": [{"start": 0, "end": 999}]},
    LABOUR | {"spans": [{"start": 3, "end": 3}]},
    LABOUR | {"spans": [{"start": 0, "end": 5}, {"start": 4, "end": 8}]},
])
def test_invalid_labels_are_refused_and_not_saved(client, settings, body):
    assert client.post(f"{URL}/1", json=body).status_code == 422
    assert not settings.annotation_labels_file.exists()


def test_unknown_item(client):
    assert client.get(f"{URL}/99").status_code == 404
    assert client.post(f"{URL}/99", json=LABOUR).status_code == 404


def test_missing_items_file_is_an_empty_queue(client, settings):
    settings.annotation_items_file.unlink()
    assert client.get(URL).json() == {"total": 0, "done": 0, "next_pending": None, "items": []}


def test_annotation_is_blind(client):
    assert set(client.get(f"{URL}/1").json()) == {
        "item", "text", "creditor_type", "creditor_name", "budget_function", "label", "previous", "next",
        "next_pending", "total", "done"}
    body = client.get(URL).text + client.get(f"{URL}/1").text + client.get("/api/v1/annotation/scheme").text
    assert "SECRET CITY" not in body and "987654" not in body


def test_the_scheme_explains_each_category(client):
    options = client.get("/api/v1/annotation/scheme").json()["objects"]
    assert options[0] == {"value": "mão de obra", "key": "1", "definition": "d", "purpose": "p", "examples": "x", "caution": ""}
