"""Collect the pilot data and the delivery log of other years. Resumable.

Usage: python3 scripts/collect.py [pilot|deliveries]...
pilot: December MSC, class 6, ending balance, and RREO Annex 6 for 27 units, 2021-2025.
deliveries: delivery log of 27 units, 2015-2025 (shows which years have an MSC).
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


if __name__ == "__main__":
    for job in sys.argv[1:] or ["pilot", "deliveries"]:
        {"pilot": pilot, "deliveries": deliveries}[job]()
