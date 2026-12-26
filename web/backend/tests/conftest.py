"""Small hand-made files in a temporary folder. The real data/ and codebook/ are never touched."""

from __future__ import annotations

import csv
from pathlib import Path

import duckdb
import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_parquet(path: Path, sql: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect() as con:
        con.execute(f"copy ({sql}) to '{path}' (format parquet)")


MSC = "select {uf} cod_ibge, {year} exercicio, {cls} classe_conta, unnest([{months}]) mes_referencia"


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    data, book = tmp_path / "data", tmp_path / "codebook"
    interim, derived = data / "interim", data / "derived"
    write_parquet(interim / "msc/year=2023/uf=11/part.parquet", MSC.format(uf=11, year=2023, cls=6, months="12, 12"))
    write_parquet(interim / "msc/year=2021/uf=11/part.parquet", MSC.format(uf=11, year=2021, cls=6, months="12"))
    write_parquet(interim / "msc_months/year=2023/m.parquet", MSC.format(uf=11, year=2023, cls=6, months="1, 1, 2"))
    write_parquet(interim / "msc_classes/a/2023.parquet",
                  " union all ".join(MSC.format(uf=11, year=2023, cls=c, months="12") for c in (1, 4, 5, 7)))
    for name in ("rreo6", "rgf2"):
        write_parquet(interim / f"{name}.parquet", "select 11 cod_ibge, 2023 exercicio")
    write_parquet(interim / "descriptions.parquet", """select * from (values
        (2023, 'revenue', '11110000', 'Título A'), (2024, 'revenue', '11110000', 'TÍTULO A.'),
        (2023, 'revenue', '13990000', 'Outras'), (2024, 'revenue', '13990000', 'Demais receitas'))
        t("year", type, code, description)""")

    write_csv(derived / "manifest.csv", [
        {"file": "raw/siconfi/msc/2023/11/a.json.gz", "retrieved_at": "2026-01-01T00:00:00+00:00"},
        {"file": "raw/siconfi/msc/2021/11/a.json.gz", "retrieved_at": "2026-01-02T00:00:00+00:00"},
        {"file": "raw/siconfi/entes/all/all/a.json.gz", "retrieved_at": "2026-01-01T00:00:00+00:00"}])
    write_csv(derived / "state_context.csv", [
        {"uf": 11, "name": "Rondônia", "year": y, "gdp_brl_million": g, "population": 10, "gross_debt_brl": 1,
         "net_debt_brl": -1, "net_current_revenue_brl": 2} for y, g in ((2021, 5), (2023, ""))])
    write_csv(derived / "double_entry_check.csv", [
        {"year": 2021, "uf": 11, "classes": "5-6", "debits": 10, "debits_minus_credits": "-3.00"},
        {"year": 2023, "uf": 11, "classes": "5-6", "debits": 10, "debits_minus_credits": "0.00"}])
    write_csv(derived / "nature_inventory.csv", [
        {"type": "revenue", "code": "11110000", "description": "Título A", "titles": 1, "intra": "false",
         "years": "2023 2024", "units": 1, "value_brl": 100},
        {"type": "revenue", "code": "13990000", "description": "Demais receitas", "titles": 2, "intra": "false",
         "years": "2023 2024", "units": 1, "value_brl": 40},
        {"type": "revenue", "code": "71110000", "description": "", "titles": 0, "intra": "true",
         "years": "2023", "units": 1, "value_brl": 60}])
    write_csv(derived / "rule_mapping.csv", [
        {"type": "revenue", "code": "11110000", "description": "Título A", "value_brl": 100, "gfs": "11",
         "alternative": "", "pattern": "11"},
        {"type": "revenue", "code": "13990000", "description": "Demais receitas", "value_brl": 40, "gfs": "14",
         "alternative": "33", "pattern": "1399"}])
    write_csv(derived / "generic_revenue_by_source.csv", [
        {"code": "13990000", "source": "500", "uf": 11, "year": 2023, "value_brl": 25},
        {"code": "13990000", "source": "500", "uf": 11, "year": 2024, "value_brl": 5},
        {"code": "13990000", "source": "999", "uf": 11, "year": 2024, "value_brl": 10}])
    write_csv(derived / "funding_sources.csv", [{"code": "500", "name": "Recursos livres"}])
    write_csv(derived / "paid_expenditure_check.csv", [
        {"year": 2023, "uf": 11, "published": 9, "diff_with_intra": "0.0", "diff_without_intra": "-5.0"},
        {"year": 2021, "uf": 11, "published": "", "diff_with_intra": "", "diff_without_intra": ""}])
    write_csv(derived / "data_profile.csv", [
        {"table": "t", "table_group": "g", "path": "interim/t.parquet", "field": "f", "type": "VARCHAR", "rows": 4,
         "empty": 1, "distinct_values": 2, "examples": "a | b"}])
    write_csv(book / "data_dictionary.csv", [{"table_group": "g", "field": "f", "description_pt": "", "source": ""}])
    write_csv(book / "categories.csv", [
        {"gfs": "11", "name": "Taxes", "primary": "yes", "source": "s"},
        {"gfs": "14", "name": "Other revenue", "primary": "yes", "source": "s"},
        {"gfs": "33", "name": "Liabilities", "primary": "no", "source": "s"}])
    write_csv(book / "rules.csv", [
        {"type": "revenue", "pattern": "11", "gfs": "11", "alternative": "", "source": "s", "note": ""},
        {"type": "revenue", "pattern": "1399", "gfs": "14", "alternative": "33", "source": "s", "note": "n"}])
    more = {"purpose": "p", "examples": "x", "caution": ""}
    write_csv(book / "annotation_labels.csv", [
        {"field": "object", "value": "mão de obra", "key": "1", "definition": "d", **more},
        {"field": "object", "value": "não é serviço", "key": "2", "definition": "d", **more},
        {"field": "activity", "value": "atividade típica", "key": "q", "definition": "d", **more}])
    write_csv(data / "items.csv", [
        {"item": n, "text": t, "creditor_type": "PJ", "creditor_name": "Coop", "budget_function": "Saúde"}
        for n, t in ((1, "Plantões médicos na atenção básica"), (2, "Aquisição de papel " * 20), (3, "Médico"))])
    # what must never reach the annotator
    write_csv(data / "annotation2024_key.csv", [{"item": 1, "city": "SECRET CITY", "element": "39", "net_amount": 987654}])
    return Settings(data_dir=data, codebook_dir=book, decisions_file=book / "decisions.csv",
                    annotation_items_file=data / "items.csv", annotation_labels_file=data / "labels.csv",
                    annotator="Test")


@pytest.fixture
def client(settings: Settings):
    app.dependency_overrides[get_settings] = lambda: settings
    yield TestClient(app, base_url="http://127.0.0.1")
    app.dependency_overrides.clear()
