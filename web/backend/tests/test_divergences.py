import pytest

from app.divergences.service import paid_status

DECISION = {"author": "Eduardo", "type": "revenue", "pattern": "1399", "decided_gfs": "33", "rationale": "Motivo, com vírgula"}
URL = "/api/v1/divergences/decisions"


def rule(client):
    items = client.get("/api/v1/divergences/rules").json()["items"]
    assert len(items) == 1  # rules without an alternative are not open
    return items[0]


def test_open_rule(client):
    r = rule(client)
    assert (r["pattern"], r["affects"], r["value_brl"], r["decision"]) == ("1399", "balance", 40, None)
    assert [(s["source"], s["name"], s["value_brl"]) for s in r["funding_sources"]] == [
        ("500", "Recursos livres", 30), ("999", "", 10)]


def test_last_decision_holds_and_history_is_kept(client, settings):
    rules = (settings.codebook_dir / "rules.csv").read_bytes()
    assert client.post(URL, json=DECISION).status_code == 201
    first = settings.decisions_file.read_text(encoding="utf-8")
    assert client.post(URL, json=DECISION | {"author": "Ana Clara", "decided_gfs": "14"}).status_code == 201
    assert settings.decisions_file.read_text(encoding="utf-8").startswith(first)
    r = rule(client)
    assert (r["decision"]["decided_gfs"], r["decision"]["author"], r["decision"]["proposed_gfs"]) == ("14", "Ana Clara", "14")
    assert [h["decided_gfs"] for h in r["history"]] == ["14", "33"]
    assert r["history"][1]["rationale"] == "Motivo, com vírgula"
    assert (settings.codebook_dir / "rules.csv").read_bytes() == rules


def test_line_breaks_become_spaces(client, settings):
    client.post(URL, json=DECISION | {"rationale": "um\n\ndois"})
    assert len(settings.decisions_file.read_text(encoding="utf-8").splitlines()) == 2
    assert rule(client)["decision"]["rationale"] == "um dois"


def test_flags_a_rule_edited_after_the_decision(client, settings):
    client.post(URL, json=DECISION)
    assert rule(client)["rule_changed"] is False
    path = settings.codebook_dir / "rules.csv"
    path.write_text(path.read_text(encoding="utf-8").replace("1399,14", "1399,11"), encoding="utf-8")
    assert rule(client)["rule_changed"] is True


@pytest.mark.parametrize("change, status", [
    ({"decided_gfs": "999"}, 422), ({"rationale": ""}, 422), ({"rationale": "  \n"}, 422), ({"author": "Outra"}, 422),
    ({"pattern": "0000"}, 404), ({"pattern": "11"}, 404)])
def test_refuses_an_invalid_decision(client, settings, change, status):
    assert client.post(URL, json=DECISION | change).status_code == status
    assert not settings.decisions_file.exists()


@pytest.mark.parametrize("a, b, status", [
    (0.0, -5.0, "with_intra"), (5.0, -0.5, "without_intra"), (0.0, 0.0, "both"), (1.0, 9.0, "no_match"),
    (None, None, "not_comparable")])
def test_paid_status(a, b, status):
    assert paid_status(a, b) == status


def test_code_issues(client):
    body = client.get("/api/v1/divergences/codes").json()
    assert [(c["code"], c["issue"], c["intra"], len(c["titles"])) for c in body] == [
        ("71110000", "no_description", True, 0), ("13990000", "title_changed", False, 2)]
