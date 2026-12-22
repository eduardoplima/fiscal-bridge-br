"""Data source check for 2023: coverage, fields and reproduction of RREO Annex 6.

Usage: python3 scripts/verify_source.py
Reads the cache in data/raw (fetching what is missing, 1 request/s) and writes
data/derived/source_check_2023.json, the source of the numbers in docs/data-sources.md.
"""
import json
from collections import Counter
from pathlib import Path

import rreo6
from siconfi import fetch_all, fetch_page

YEAR = 2023
UFS = [11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29,
       31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53]
REPRODUCED = [24, 43]  # RN, RS
OUT = Path(__file__).resolve().parent.parent / "data" / "derived" / f"source_check_{YEAR}.json"


def msc_params(uf, matrix, year=YEAR):
    return dict(id_ente=uf, an_referencia=year, me_referencia=12,
                co_tipo_matriz=matrix, classe_conta=6, id_tv="ending_balance")


def annex6(uf, year=YEAR):
    return fetch_all("rreo", an_exercicio=year, nr_periodo=6,
                     co_tipo_demonstrativo="RREO", no_anexo="RREO-Anexo 06", id_ente=uf)


def coverage(uf):
    deliveries = fetch_all("extrato_entregas", id_ente=uf, an_referencia=YEAR)
    gov = [d for d in deliveries if d["instituicao"].startswith("Governo")]
    months = sorted(d["periodo"] for d in gov if d["entregavel"] == "MSC Agregada")
    rreo = {d["periodo"]: d["status_relatorio"] for d in gov if "Resumido" in d["entregavel"]}
    return {
        "msc_months": len(set(months)),
        "msc_closing": any(d["entregavel"] == "MSC Encerramento" for d in gov),
        "rreo_periods": len(rreo),
        "rreo_p6_status": rreo.get(6),
        "api_msc_dec": bool(fetch_page("msc_orcamentaria", {**msc_params(uf, "MSCC"), "limit": 1})["body"]["items"]),
        "api_msc_closing": bool(fetch_page("msc_orcamentaria", {**msc_params(uf, "MSCE"), "limit": 1})["body"]["items"]),
        "rreo_primary_with_rpps": rreo6.published(annex6(uf)).get("balance"),
    }


def reproduce(uf):
    pub, res = rreo6.published(annex6(uf)), {}
    for matrix in ("MSCC", "MSCE"):
        rows = fetch_all("msc_orcamentaria", **msc_params(uf, matrix))
        got = rreo6.primary_balance(rows)
        res[matrix] = {
            "rows": len(rows),
            "duplicate_rows": len(rows) - len({json.dumps(r, sort_keys=True) for r in rows}),
            "non_null": {k: sum(r[k] is not None for r in rows) for k in rows[0]} if rows else {},
            "branches": dict(Counter(r["poder_orgao"] for r in rows)),
            "msc": got,
            "difference": {k: round(got[k] - v, 2) for k, v in pub.items()},
        }
    return {"rreo": pub, **res}


def main():
    out = {"year": YEAR, "coverage": {u: coverage(u) for u in UFS},
           "reproduction": {u: reproduce(u) for u in REPRODUCED}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    c = out["coverage"].values()
    print("units", len(c), "| 12 months", sum(x["msc_months"] == 12 for x in c),
          "| closing", sum(x["msc_closing"] for x in c), "| 6 RREO", sum(x["rreo_periods"] == 6 for x in c),
          "| API Dec", sum(x["api_msc_dec"] for x in c), "| API closing", sum(x["api_msc_closing"] for x in c),
          "| balance", sum(x["rreo_primary_with_rpps"] is not None for x in c),
          "| p6 rectified", sum(x["rreo_p6_status"] == "RE" for x in c))
    for u, r in out["reproduction"].items():
        print(u, "RREO", r["rreo"])
        for m in ("MSCC", "MSCE"):
            print("  ", m, r[m]["rows"], "dup", r[m]["duplicate_rows"], r[m]["branches"])
            print("     msc ", r[m]["msc"])
            print("     diff", r[m]["difference"])


if __name__ == "__main__":
    main()
