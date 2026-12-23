"""Collect the pilot data and the delivery log of other years. Resumable.

Usage: python3 scripts/collect.py [pilot|deliveries|classes|debt|months]...
pilot: December MSC, class 6, ending balance, and RREO Annex 6 for 27 units, 2021-2025.
deliveries: delivery log of 27 units, 2015-2025 (shows which years have an MSC).
classes: December MSC, ending balance, all other account classes, 2021-2025 (about 1 hour).
debt: RGF Annex 2 (consolidated debt), executive, 3rd four-month period, 2021-2025.
months: MSC class 6, ending balance, January to November, 2021-2025 (several hours).
"""
import sys

from siconfi import fetch_all
from verify_source import UFS, annex6, msc_params

YEARS = range(2021, 2026)


def pilot():
    for year in YEARS:
        for uf in UFS:
            rows = fetch_all("msc_orcamentaria", **msc_params(uf, "MSCC", year))
            print(year, uf, "msc", len(rows), "rreo6", len(annex6(uf, year)), flush=True)


def deliveries():
    for year in range(2015, 2026):
        n = [len({d["periodo"] for d in fetch_all("extrato_entregas", id_ente=uf, an_referencia=year)
                  if d["entregavel"] == "MSC Agregada" and d["instituicao"].startswith("Governo")})
             for uf in UFS]
        print("deliveries", year, "units with 12 months:", n.count(12),
              "| none:", n.count(0), "| partial:", {u: k for u, k in zip(UFS, n) if 0 < k < 12}, flush=True)


CLASSES = {"msc_orcamentaria": (5,), "msc_patrimonial": (1, 2, 3, 4), "msc_controle": (7, 8)}


def classes():
    for year in YEARS:
        for uf in UFS:
            n = {c: len(fetch_all(endpoint, **{**msc_params(uf, "MSCC", year), "classe_conta": c}))
                 for endpoint, cs in CLASSES.items() for c in cs}
            print(year, uf, "rows by class", n, flush=True)


def annex2(uf, year):
    return fetch_all("rgf", an_exercicio=year, in_periodicidade="Q", nr_periodo=3, co_tipo_demonstrativo="RGF",
                     no_anexo="RGF-Anexo 02", co_poder="E", id_ente=uf)


def debt():
    for year in YEARS:
        n = [len(annex2(uf, year)) for uf in UFS]
        print("debt", year, "rows", sum(n), "| no data:", [u for u, k in zip(UFS, n) if not k], flush=True)


def months():
    for year in YEARS:
        for month in range(1, 12):
            n = [len(fetch_all("msc_orcamentaria", **{**msc_params(uf, "MSCC", year), "me_referencia": month}))
                 for uf in UFS]
            print(year, month, "rows", sum(n), "| no data:", [u for u, k in zip(UFS, n) if not k], flush=True)


if __name__ == "__main__":
    for job in sys.argv[1:] or ["pilot", "deliveries"]:
        {"pilot": pilot, "deliveries": deliveries, "classes": classes, "debt": debt,
         "months": months}[job]()
