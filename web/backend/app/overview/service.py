"""What was collected, counted from the files each time they change."""

from __future__ import annotations

from collections import Counter, defaultdict

from app.config import Settings
from app.data import SCOPE, number, query, read_csv
from app.overview import schemas

BY_CLASS = """select cod_ibge uf, exercicio as "year", classe_conta "class", count(*) "rows",
    count(distinct mes_referencia) "months" from {files} group by all order by all"""
BY_REPORT = 'select cod_ibge uf, exercicio as "year", count(*) "rows" from {files} group by all order by all'

DATASETS = {
    "c6": "Classe 6, dezembro",
    "c6_months": "Classe 6, janeiro a novembro",
    "c1_4": "Classes 1 a 4, dezembro",
    "c5": "Classe 5, dezembro",
    "c7_8": "Classes 7 e 8, dezembro",
    "rreo6": "RREO Anexo 6",
    "rgf2": "RGF Anexo 2",
}


def _raw_year(file: str) -> str:
    """Year in raw/siconfi/<endpoint>/<year>/...; "all" for tables without a year."""
    return file.split("/")[3]


def build(settings: Settings, years: list[int]) -> schemas.Overview:
    interim, derived = settings.data_dir / "interim", settings.data_dir / "derived"
    msc = [("c6", r) for r in query(BY_CLASS, interim / "msc/*/*/*.parquet")]
    msc += [("c6_months", r) for r in query(BY_CLASS, interim / "msc_months/*/*.parquet")]
    for r in query(BY_CLASS, interim / "msc_classes/*/*.parquet"):
        msc.append(("c5" if r["class"] == 5 else "c1_4" if r["class"] < 5 else "c7_8", r))
    reports = [(k, r) for k in ("rreo6", "rgf2") for r in query(BY_REPORT, interim / f"{k}.parquet")]

    rows: dict[tuple[str, int, int], int] = defaultdict(int)
    by_class: dict[tuple[int, int], int] = defaultdict(int)
    months: dict[tuple[str, int, int], int] = {}
    for key, r in msc + reports:
        if r["year"] in years:
            cell = (key, r["uf"], r["year"])
            rows[cell] += r["rows"]
            if "class" in r:
                by_class[r["class"], r["year"]] += r["rows"]
            if key == "c6_months":
                months[cell] = r["months"]
    totals: Counter[str] = Counter()
    for (key, _, _), n in rows.items():
        totals[key] += n

    manifest = read_csv(derived / "manifest.csv")
    context = read_csv(derived / "state_context.csv")
    names = {int(r["uf"]): r["name"] for r in context}
    balance = [r for r in read_csv(derived / "double_entry_check.csv") if int(r["year"]) in years]
    inventory = read_csv(derived / "nature_inventory.csv")
    return schemas.Overview(
        years=years,
        scope=list(SCOPE),
        raw_files=sum(_raw_year(r["file"]) in {str(y) for y in years} for r in manifest),
        raw_files_all=len(manifest),
        msc_rows=sum(by_class.values()),
        last_retrieved_at=max(r["retrieved_at"] for r in manifest),
        units=[schemas.Unit(uf=u, name=n) for u, n in sorted(names.items())],
        datasets=[schemas.Dataset(key=k, label=v, rows=totals[k]) for k, v in DATASETS.items()],
        coverage=[
            schemas.CoverageCell(dataset=k, uf=u, year=y, rows=n, months=months.get((k, u, y)))
            for (k, u, y), n in sorted(rows.items())
        ],
        rows_by_class=[schemas.ClassYear(account_class=c, year=y, rows=n) for (c, y), n in sorted(by_class.items())],
        double_entry_checked=len(balance),
        unbalanced=[
            schemas.Unbalanced(
                uf=int(r["uf"]), name=names[int(r["uf"])], year=int(r["year"]), classes=r["classes"],
                debits=float(r["debits"]), difference=float(r["debits_minus_credits"]),
            )
            for r in balance if float(r["debits_minus_credits"]) != 0
        ],
        mapping_years=sorted({int(y) for r in inventory for y in r["years"].split()}),
        categories=_categories(settings),
        context=[
            schemas.StateContext(
                uf=int(r["uf"]), name=r["name"], year=int(r["year"]),
                **{k: number(r[k]) for k in ("gdp_brl_million", "population", "gross_debt_brl", "net_debt_brl",
                                             "net_current_revenue_brl")},
            )
            for r in context if int(r["year"]) in years
        ],
    )


def _categories(settings: Settings) -> list[schemas.CategoryValue]:
    book = {r["gfs"]: r for r in read_csv(settings.codebook_dir / "categories.csv")}
    out: dict[tuple[str, str], schemas.CategoryValue] = {}
    for r in read_csv(settings.data_dir / "derived/rule_mapping.csv"):
        c = out.setdefault((r["type"], r["gfs"]), schemas.CategoryValue(
            type=r["type"], gfs=r["gfs"], name=book[r["gfs"]]["name"], primary=book[r["gfs"]]["primary"] == "yes",
            codes=0, value_brl=0, open_value_brl=0))
        c.codes += 1
        c.value_brl += float(r["value_brl"])
        if r["alternative"]:
            c.open_value_brl += float(r["value_brl"])
    return sorted(out.values(), key=lambda c: (c.type, -abs(c.value_brl)))
