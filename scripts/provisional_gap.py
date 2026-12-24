# /// script
# dependencies = ["duckdb"]
# ///
"""Provisional gap between the RREO and the GFS-based primary balance, by unit and year (2023-2025).

Usage: uv run scripts/provisional_gap.py   (after build_interim.py, build_context.py and map_rules.py)

The GFS side uses codebook/rules.csv as it stands: not reviewed by the authors, not validated. A feasibility check,
not a result. Cash basis; intra-budgetary flows eliminated; net interest excluded.

    GFS balance - published RREO balance (with RPPS) = data + intra + classification
      data            Annex 6 rebuilt from the MSC minus the published figure
      intra           minus the net intra-budgetary flow that Annex 6 counts
      classification  the remaining codes that one measure counts as primary and the other does not

Annex 6 rules: scripts/rreo6.py (2023), with the two changes for 2025 listed in docs/data-sources.md.
Scenarios replace each rule whose alternative changes the balance. Writes data/derived/provisional_gap.csv,
provisional_gap_codes.csv and provisional_gap_scenarios.csv.
"""
import csv
from collections import defaultdict
from pathlib import Path

import duckdb
from map_rules import classify
from rreo6 import is_intra, is_primary_expenditure, is_primary_revenue

ROOT = Path(__file__).resolve().parent.parent
YEARS = (2023, 2024, 2025)
JUDICIAL_DEPOSITS = {"757", "758"}


def annex6_primary(kind, code, source, year):
    """Whether Annex 6 of that year counts the code as primary."""
    if kind == "expenditure":
        return is_primary_expenditure({"natureza_despesa": code})
    row = {"natureza_receita": code, "fonte_recursos": source}
    if year == 2025 and code and code[1:] == "9221420" and code[0] in "17":
        return False
    if year == 2025 and code and code[:2] in ("17", "77"):
        return True
    return is_primary_revenue(row)


def intra(kind, code):
    return is_intra({"natureza_despesa": code if kind == "expenditure" else None,
                     "natureza_receita": code if kind == "revenue" else None})


def decompose(flows, gfs_primary):
    """flows: (kind, code, source, year, value). gfs_primary: function of (kind, code, source) -> bool.
    Returns the rebuilt Annex 6 balance, the GFS balance, the intra part and the classification part by code."""
    out = {"annex6": 0.0, "gfs": 0.0, "intra": 0.0, "codes": defaultdict(float)}
    for kind, code, source, year, value in flows:
        v = value if kind == "revenue" else -value
        a = annex6_primary(kind, code, source, year)
        out["annex6"] += v * a
        if intra(kind, code):
            out["intra"] -= v * a
            continue
        g = bool(code) and gfs_primary(kind, code, source)
        out["gfs"] += v * g
        if g != a:
            out["codes"][kind, code] += v * (g - a)
    out["classification"] = sum(out["codes"].values())
    return out


def ranks(values):
    order = sorted(values, key=values.get, reverse=True)
    return {k: i + 1 for i, k in enumerate(order)}


def spearman(a, b):
    n = len(a)
    return 1 - 6 * sum((a[k] - b[k]) ** 2 for k in a) / (n * (n * n - 1))


def read(path):
    with open(ROOT / path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, header, rows):
    with open(ROOT / "data/derived" / name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    rules = read("codebook/rules.csv")
    primary = {c["gfs"]: c["primary"] == "yes" for c in read("codebook/categories.csv")}
    titles = {(r["type"], r["code"]): r["description"] for r in read("data/derived/rule_mapping.csv")}
    interim = ROOT / "data/interim"
    signed = "sum(valor::decimal(18, 2) * case natureza_conta when 'C' then 1 else -1 end)::double"
    flows = defaultdict(list)
    for kind, code, source, year, uf, v in duckdb.sql(f"""
            with m as (select * from read_parquet('{interim}/msc/*/*/*.parquet', union_by_name = true)
                where exercicio in {YEARS})
            select 'revenue', natureza_receita, substr(fonte_recursos::varchar, 2, 3), exercicio, cod_ibge, {signed}
            from m where conta_contabil like '6212%' or conta_contabil like '6213%' group by all
            union all select 'expenditure', natureza_despesa, substr(fonte_recursos::varchar, 2, 3), exercicio,
                cod_ibge, {signed}
            from m where conta_contabil like '6221304%' or conta_contabil like '6314%' or conta_contabil like '6322%'
            group by all""").fetchall():
        # rreo6 reads the source from the whole code, whose first digit is dropped above
        flows[uf, year].append((kind, code, "0" + (source or ""), year, v))
    published, without_rpps = ({(uf, y): v for uf, y, v in duckdb.sql(f"""select cod_ibge, exercicio, max(valor)
        from '{interim}/rreo6.parquet' where cod_conta = 'ResultadoPrimario{name}RPPSAcimaDaLinha'
        and exercicio in {YEARS} group by all""").fetchall()} for name in ("Com", "Sem"))
    context = {(int(r["uf"]), int(r["year"])): r for r in read("data/derived/state_context.csv")}

    cache = {}

    def rule_of(kind, code):
        if (kind, code) not in cache:
            cache[kind, code] = classify(rules, kind, code)
        return cache[kind, code]

    def measure(switched=frozenset()):
        def f(kind, code, source):
            r = rule_of(kind, code)
            if r is None:
                raise ValueError(f"no rule for {kind} {code}")
            if (kind, r["pattern"]) in switched:
                return primary[r["alternative"]]
            if "judicial deposits" in switched and code == "29999901" and source[1:4] in JUDICIAL_DEPOSITS:
                return False
            return primary[r["gfs"]]
        return f

    base = {k: decompose(v, measure()) for k, v in sorted(flows.items())}
    open_rules = [(r["type"], r["pattern"]) for r in rules
                  if r["alternative"] and primary[r["gfs"]] != primary[r["alternative"]]]
    pension = {k for k in open_rules if k[0] == "revenue" and k[1].startswith("1215")}
    scenarios = {"pension contributions as liability": pension, "judicial deposits as liability": {"judicial deposits"}}
    scenarios |= {f"{k} {p}": {(k, p)} for k, p in open_rules if (k, p) not in pension}
    alt = {n: {k: decompose(v, measure(frozenset(s)))["gfs"] for k, v in flows.items()} for n, s in scenarios.items()}

    rows, header = [], ["uf", "name", "year", "published_rreo", "annex6_rebuilt", "gfs_balance", "gap", "gap_data",
                        "gap_intra", "gap_classification", "net_current_revenue", "gap_pct_revenue",
                        "sign_changes", "gfs_min", "gfs_max", "sign_depends_on_open_rules",
                        "published_rreo_without_rpps"]
    for (uf, y), d in base.items():
        p, c = published[uf, y], context[uf, y]
        rcl = float(c["net_current_revenue_brl"])
        # Open rules are taken as independent: the range adds every fall, and every rise
        shifts = [alt[n][uf, y] - d["gfs"] for n in scenarios]
        lo, hi = d["gfs"] + sum(min(s, 0) for s in shifts), d["gfs"] + sum(max(s, 0) for s in shifts)
        parts = (d["annex6"] - p, d["intra"], d["classification"])
        assert abs(sum(parts) - (d["gfs"] - p)) < 1, (uf, y)
        rows.append([uf, c["name"], y, *(round(x, 2) for x in (p, d["annex6"], d["gfs"], d["gfs"] - p, *parts, rcl)),
                     round(100 * (d["gfs"] - p) / rcl, 3), (p < 0) != (d["gfs"] < 0), round(lo, 2), round(hi, 2),
                     (lo < 0) != (hi < 0), round(without_rpps[uf, y], 2)])
    write("provisional_gap.csv", header, rows)

    codes = defaultdict(lambda: [0.0, 0.0, set()])
    for k, d in base.items():
        for c, v in d["codes"].items():
            codes[c][0] += v
            codes[c][1] += abs(v)
            codes[c][2].add(k[0])
    write("provisional_gap_codes.csv", ["type", "code", "description", "gfs", "effect_brl", "abs_effect_brl", "units"],
          [[*c, titles.get(c, ""), rule_of(*c)["gfs"] if c[1] else "", round(v, 2), round(a, 2), len(u)]
           for c, (v, a, u) in sorted(codes.items(), key=lambda i: -i[1][1])])

    summary = []
    for name, g in {"current rules": {k: d["gfs"] for k, d in base.items()}, **alt}.items():
        rho = []
        for y in YEARS:
            keys = [k for k in base if k[1] == y]
            rcl = {k: float(context[k]["net_current_revenue_brl"]) for k in keys}
            rho.append(round(spearman(ranks({k: published[k] / rcl[k] for k in keys}),
                                      ranks({k: g[k] / rcl[k] for k in keys})), 3))
        summary.append([name, round(sum(g.values()), 2),
                        sum((published[k] < 0) != (g[k] < 0) for k in g), *rho])
    write("provisional_gap_scenarios.csv", ["scenario", "gfs_balance_total", "sign_changes",
                                            *(f"spearman_{y}" for y in YEARS)], summary)
    bn = lambda x: f"{x / 1e9:9.2f}"
    print("unit-years", len(rows), "| rows without a code, BRL bn",
          round(sum(f[4] for v in flows.values() for f in v if not f[1]) / 1e9, 3))
    for r in rows:
        print(f"{r[1][:20]:20} {r[2]}", *(bn(x) for x in r[3:10]), f"{r[11]:7.2f}%", "SIGN" if r[12] else "",
              "open" if r[15] else "")
    negative = lambda i: [r[i] < 0 for r in rows]
    differ = lambda a, b: sum(x != y for x, y in zip(negative(a), negative(b)))
    print("total, BRL bn: published", bn(sum(r[3] for r in rows)), "| GFS", bn(sum(r[5] for r in rows)),
          "| data, intra, classification", *(bn(sum(r[i] for r in rows)) for i in (7, 8, 9)))
    print("sum of absolute parts: data, intra, classification", *(bn(sum(abs(r[i]) for r in rows)) for i in (7, 8, 9)))
    print("unit-years with a gap under 0.5% of net current revenue", sum(abs(r[11]) < 0.5 for r in rows),
          "| over 2%", sum(abs(r[11]) > 2 for r in rows))
    print("sign changes: published to GFS", differ(3, 5), "| Annex 6 rebuilt to GFS (method only)", differ(4, 5),
          "| published without RPPS to GFS", differ(16, 5), "| published with to without RPPS", differ(3, 16))
    print("sign depends on the open rules", sum(r[15] for r in rows))
    for y in YEARS:
        ys = [r for r in rows if r[2] == y]
        pos = [ranks({r[0]: r[i] / r[10] for r in ys}) for i in (3, 5)]
        moves = {r[1]: abs(pos[0][r[0]] - pos[1][r[0]]) for r in ys}
        print(y, "largest rank changes", sorted(moves.items(), key=lambda i: -i[1])[:4],
              "| units that move 3 or more places", sum(m >= 3 for m in moves.values()))
    print("scenario, total, sign changes, rank correlation by year")
    for s in summary:
        print(s[0], bn(s[1]), *s[2:])


if __name__ == "__main__":
    main()
