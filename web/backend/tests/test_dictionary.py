def search(client, **params):
    body = client.get("/api/v1/dictionary/codes", params=params).json()
    assert body["total"] == len(body["items"])
    return [i["code"] for i in body["items"]]


def test_search_by_code_and_by_text_without_accent(client):
    assert search(client, q="1.3.99") == ["13990000"]
    assert search(client, q="titulo") == ["11110000"]
    assert search(client, q="nada") == []
    assert search(client, q="%") == []


def test_only_real_changes_of_title_count(client):
    assert search(client, changed=True) == ["13990000"]
    items = client.get("/api/v1/dictionary/codes", params={"q": "1399"}).json()["items"]
    assert items[0]["titles"] == [{"title": "Outras", "years": [2023]}, {"title": "Demais receitas", "years": [2024]}]


def test_field_without_official_description_stays_empty(client):
    table = client.get("/api/v1/dictionary/tables").json()[0]
    assert (table["rows"], table["fields"][0]["empty"], table["fields"][0]["description"]) == (4, 1, "")


def test_categories_carry_their_value(client):
    body = {c["gfs"]: (c["codes"], c["value_brl"]) for c in client.get("/api/v1/dictionary/categories").json()}
    assert body == {"11": (1, 100), "14": (1, 40), "33": (0, 0)}
