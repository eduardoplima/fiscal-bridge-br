def test_counts_only_the_years_asked(client):
    body = client.get("/api/v1/overview").json()
    assert body["years"] == body["scope"] == [2023, 2024, 2025]
    assert body["msc_rows"] == 2 + 3 + 4
    assert (body["raw_files"], body["raw_files_all"]) == (1, 3)
    assert body["unbalanced"] == [] and body["double_entry_checked"] == 1
    rows = {d["key"]: d["rows"] for d in body["datasets"]}
    assert rows == {"c6": 2, "c6_months": 3, "c1_4": 2, "c5": 1, "c7_8": 1, "rreo6": 1, "rgf2": 1}


def test_monthly_coverage_counts_months(client):
    cells = {c["dataset"]: c for c in client.get("/api/v1/overview").json()["coverage"]}
    assert cells["c6_months"]["months"] == 2
    assert cells["c6"]["months"] is None


def test_earlier_year_brings_its_unbalanced_unit(client):
    body = client.get("/api/v1/overview", params={"year": 2021}).json()
    assert body["msc_rows"] == 1
    assert [(u["name"], u["difference"]) for u in body["unbalanced"]] == [("Rondônia", -3.0)]


def test_unpublished_value_stays_null(client):
    assert client.get("/api/v1/overview").json()["context"][0]["gdp_brl_million"] is None


def test_open_value_is_kept_apart(client):
    values = {c["gfs"]: (c["value_brl"], c["open_value_brl"]) for c in client.get("/api/v1/overview").json()["categories"]}
    assert values == {"11": (100, 0), "14": (40, 40)}


def test_rejects_a_year_not_collected(client):
    assert client.get("/api/v1/overview", params={"year": 2010}).status_code == 422


def test_rejects_another_host(client):
    assert client.get("/health", headers={"host": "example.com"}).status_code == 400
