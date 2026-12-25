"""Pilot, 2023-2025: municipal expenditure sent to TCE/RN (SIAI) against the annual accounts in Siconfi (DCA, Annex I-D).

Usage: python3 scripts/compare_siai_siconfi.py [YEAR]... (default 2024)
Reads the cached DCA and the SIAI totals in data/raw/tce/pilotYEAR_*.csv (not in Git; the queries are kept beside them).
Writes data/interim/pilotYEAR_{group,element}.csv, by municipality, which Git ignores, and prints a summary.
Net commitments = commitments + reinforcements - cancellations; net liquidation = liquidations - cancellations.
A divergence is a difference between two reports. It is not evidence of error or intent.
"""
import csv
import re
import statistics
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

from siconfi import fetch_all

ROOT = Path(__file__).resolve().parent.parent
TCE = ROOT / "data" / "raw" / "tce"
OUT = ROOT / "data" / "interim"
SIGN = {"commitment": ("committed", 1), "reinforcement": ("committed", 1), "cancellation": ("committed", -1),
        "liquidation": ("liquidated", 1), "liquidation_cancelled": ("liquidated", -1)}
STAGE = {"Despesas Empenhadas": "committed", "Despesas Liquidadas": "liquidated"}
GROUPS = {"1": "personnel", "2": "interest", "3": "other current", "4": "investment", "5": "financial inversions",
          "6": "debt repayment"}


# Elements of personnel cost that the DCA of RN never shows in group 3 in 2023-2025. Element 04 is left out: it does appear.
PERSONNEL = {"01", "03", "11", "13", "16"}
ALIAS = {"ASSU": "ACU"}  # spelling in SIAI -> spelling in Siconfi


def normalise(name):
    """City name without accents, case or punctuation, to join the two sources."""
    text = unicodedata.normalize("NFKD", name.upper())
    key = re.sub(r"[^A-Z]+", " ", "".join(c for c in text if not unicodedata.combining(c))).strip()
    return ALIAS.get(key, key)


def parse_nature(code):
    """'DO3.1.90.11.00.00' -> ('1', '90', '11'). None for totals and for sub-elements, already in their element."""
    m = re.fullmatch(r"DO\d\.(\d)\.(\d\d)\.(\d\d)\.00\.00", code)
    return m.groups() if m else None


def siai_totals(rows, current_only=True):
    """Net totals by (city, group, modality, element, stage). current_only drops superseded or failed files."""
    total = defaultdict(float)
    for r in rows:
        if current_only and not (r["is_current"] == "1" and r["child_current"] == "1"):
            continue
        stage, sign = SIGN[r["kind"]]
        total[normalise(r["city"]), r["grp"], r["modality"], r["element"], stage] += sign * float(r["amount"])
    return total


def dca_totals(items):
    """Split DCA items into totals by group and by element: {(group, modality, element, stage): amount}."""
    group, element = defaultdict(float), defaultdict(float)
    for x in items:
        nature, stage = parse_nature(x["cod_conta"]), STAGE.get(x["coluna"])
        if not nature or not stage or x["valor"] is None:
            continue
        g, m, e = nature
        if g != "0" and m == "00":
            group[g, stage] += x["valor"]
        elif e != "00":
            element[g, m, e, stage] += x["valor"]
    return group, element


def gap(siai, dca):
    """Relative difference to the DCA; None without a DCA value."""
    return (siai - dca) / dca if dca else None


def personnel_in_group_3(siai, city, stage):
    """Amount under group 3 in elements that belong to personnel, for the reclassification test."""
    return sum(v for k, v in siai.items() if k[0] == city and k[1] == "3" and k[3] in PERSONNEL and k[4] == stage)


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main(year):
    rows = [r for p in sorted(TCE.glob(f"pilot{year}_*.csv")) for r in csv.DictReader(open(p, encoding="utf-8"))]
    cities = {normalise(x["ente"]): x["cod_ibge"] for x in fetch_all("entes") if x["uf"] == "RN" and x["esfera"] == "M"}
    siai, everything = siai_totals(rows), siai_totals(rows, current_only=False)
    names = {k[0] for k in siai}
    print("\n#####", year)
    print("cities: Siconfi", len(cities), "SIAI", len(names), "| only SIAI", sorted(names - set(cities)),
          "| only Siconfi", sorted(set(cities) - names))
    by_group, by_element, missing = [], [], []
    for city, ibge in sorted(cities.items()):
        group, element = dca_totals(fetch_all("dca", an_exercicio=year, no_anexo="DCA-Anexo I-D", id_ente=ibge))
        if not group:
            missing.append(city)
            continue
        for stage in ("committed", "liquidated"):
            for g in GROUPS:
                s, a = (sum(v for k, v in t.items() if k[0] == city and k[1] == g and k[4] == stage)
                        for t in (siai, everything))
                by_group.append([city, stage, g, round(s, 2), round(a, 2), round(group.get((g, stage), 0), 2)])
            keys = {k[:3] for k in element if k[3] == stage} | {k[1:4] for k in siai if k[0] == city and k[4] == stage}
            for g, m, e in sorted(keys, key=str):
                by_element.append([city, stage, g, m, e, round(siai.get((city, g, m, e, stage), 0), 2),
                                   round(element.get((g, m, e, stage), 0), 2)])
    write(OUT / f"pilot{year}_group.csv", ["city", "stage", "group", "siai", "siai_all_files", "dca"], by_group)
    write(OUT / f"pilot{year}_element.csv", ["city", "stage", "group", "modality", "element", "siai", "dca"], by_element)
    print("without DCA:", len(missing), missing)
    for stage in ("committed", "liquidated"):
        print("\n==", stage, "(BRL million; relative gap = SIAI/DCA - 1)")
        for g in [None, *GROUPS]:
            cells = defaultdict(lambda: [0.0, 0.0, 0.0])
            for r in by_group:
                if r[1] == stage and g in (None, r[2]):
                    for i in range(3):
                        cells[r[0]][i] += r[3 + i]
            s, a, d = (sum(c[i] for c in cells.values()) for i in range(3))
            gaps = sorted(x for x in (gap(c[0], c[2]) for c in cells.values()) if x is not None)
            q = statistics.quantiles(gaps, n=4)
            within = [sum(abs(x) <= t for x in gaps) for t in (0.01, 0.05, 0.10)]
            print(f"{GROUPS.get(g, 'TOTAL'):21} siai {s/1e6:9.1f} all files {a/1e6:9.1f} dca {d/1e6:9.1f} gap {gap(s, d):+.1%}"
                  f" | median {q[1]:+.1%} IQR [{q[0]:+.1%}, {q[2]:+.1%}] | within 1/5/10%: {within} of {len(gaps)}")
        moved = {c: personnel_in_group_3(siai, c, stage) for c in {r[0] for r in by_group}}
        pairs = [(r[3] + moved[r[0]], r[5]) for r in by_group if r[1] == stage and r[2] == "1"]
        gaps = [gap(*p) for p in pairs if p[1]]
        print(f"personnel after moving its elements from group 3 to 1 (BRL {sum(moved.values())/1e6:.1f} m): gap {gap(sum(p[0] for p in pairs), sum(p[1] for p in pairs)):+.1%}, "
              f"within 1/5/10%: {[sum(abs(x) <= t for x in gaps) for t in (0.01, 0.05, 0.10)]} of {len(gaps)}")


if __name__ == "__main__":
    for y in sys.argv[1:] or ["2024"]:
        main(int(y))
