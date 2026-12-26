"""Join the federal agreements to the official climate tag of their budget action.

Usage: python3 scripts/build_climate_br.py
Reads data/raw/{transferegov,climate_tags,budget_actions}; writes data/climate/br_agreements.csv, one row per
agreement signed from 2010 to 2023, and prints the coverage. Bank and address fields are not kept.
"""
import collections
import csv
import io
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "climate"
YEARS = range(2010, 2024)
VOID = {"Convênio Anulado", "Cancelado", "Convênio Rescindido"}
PURPOSES = {"Principal": "principal", "Secundário Positivo": "secondary", "Secundário Negativo": "negative",
            "Não relacionado": "unrelated"}
FIELDS = ["proposal", "agreement", "year", "state", "body", "ministry", "amount", "code", "reading", "programme",
          "action", "tag", "category", "text"]


def zipped(name):
    """Rows of a Transferegov file, as dictionaries."""
    with zipfile.ZipFile(RAW / "transferegov" / f"{name}.zip") as z, z.open(z.namelist()[0]) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, "utf-8-sig", errors="replace", newline=""), delimiter=";")


def number(text):
    return float(text.replace(".", "").replace(",", ".") if "," in text else text or 0)


def registry():
    """Programme and action pairs, and actions, in the federal budget of each year."""
    pairs, actions = set(), collections.defaultdict(set)
    for year in YEARS:
        with open(RAW / "budget_actions" / f"{year}.csv", encoding="cp1252", errors="replace", newline="") as f:
            for row in csv.DictReader(f, delimiter=";"):
                pairs.add((row["Programa"], row["Ação"]))
                actions[row["Ação"]].add(year)
    return pairs, actions


def read_code(code, pairs, actions, programmes):
    """(reading, programme, action) of the eight characters in ACAO_ORCAMENTARIA.

    Most codes are a programme and an action; some are an action and its location, or an action without programme.
    A pair found in the budget wins. If the left half is a programme, it is never read as an action.
    """
    left, right = code[:4], code[4:]
    if len(code) != 8:
        return "unresolved", "", ""
    if (left, right) in pairs:
        return "programme+action", left, right
    if left == "0000" and right in actions:
        return "action only", "", right
    if left in programmes:
        return ("other programme", left, right) if right in actions else ("unresolved", "", "")
    if left in actions:
        return "action+location", "", left
    return "unresolved", "", ""


def climate_tags(rows):
    """{(year, action): {programme: {purpose: amount}}} and the category with the largest amount."""
    purposes = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    categories = collections.defaultdict(collections.Counter)
    for row in rows:
        key = int(row["Ano Exercício"]), row["Ação"]
        amount = abs(number(row["Despesa (original)"]))
        purposes[key][row["Programa"]][PURPOSES[row["Propósito Mudança Climática"]]] += amount
        categories[key][row["Categoria Mudança Climática"]] += amount
    return purposes, {k: c.most_common(1)[0][0] for k, c in categories.items()}


def tag(year, programme, action, purposes):
    """Climate purpose of an action in a year; "none" if SOF does not list it, "mixed" if it has several."""
    found = purposes.get((year, action))
    if not found:
        return "none"
    chosen = found[programme] if programme in found else sum(found.values(), collections.Counter())
    return next(iter(chosen)) if len(chosen) == 1 else "mixed"


def tag_rows():
    with open(RAW / "climate_tags" / "br_climate_2010_2023.csv", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")
        reader.fieldnames = [" ".join(name.split()) for name in reader.fieldnames]
        yield from reader


def build():
    pairs, actions = registry()
    budget_programmes = {programme for programme, _ in pairs}
    purposes, categories = climate_tags(tag_rows())
    codes = {r["ID_PROGRAMA"]: r["ACAO_ORCAMENTARIA"] for r in zipped("siconv_programa")}
    signed = {}
    for r in zipped("siconv_convenio"):
        if r["ANO"] and int(r["ANO"]) in YEARS and r["SIT_CONVENIO"] not in VOID:
            signed[r["ID_PROPOSTA"]] = r
    programmes = collections.defaultdict(set)
    for r in zipped("siconv_programa_proposta"):
        if r["ID_PROPOSTA"] in signed:
            programmes[r["ID_PROPOSTA"]].add(codes.get(r["ID_PROGRAMA"], ""))
    rows = []
    for p in zipped("siconv_proposta"):
        a = signed.get(p["ID_PROPOSTA"])
        if not a:
            continue
        found = programmes[p["ID_PROPOSTA"]]
        code = next(iter(found)) if len(found) == 1 else ""
        reading, programme, action = read_code(code, pairs, actions, budget_programmes) if code else ("unresolved", "", "")
        year = int(a["ANO"])
        rows.append(dict(zip(FIELDS, (
            p["ID_PROPOSTA"], a["NR_CONVENIO"], year, p["UF_PROPONENTE"], p["NATUREZA_JURIDICA"], p["DESC_ORGAO_SUP"],
            number(a["VL_REPASSE_CONV"]), code, reading, programme, action,
            tag(year, programme, action, purposes) if action else "unknown",
            categories.get((year, action), "") if action else "", " ".join(p["OBJETO_PROPOSTA"].split())))))
    assert len(rows) == len(signed), (len(rows), len(signed))
    return rows


def show(title, rows, key):
    n, total = collections.Counter(), collections.Counter()
    for r in rows:
        n[r[key]] += 1
        total[r[key]] += r["amount"]
    print(f"\n{title}")
    for k, v in total.most_common():
        print(f"{k or '-':<70.70}{n[k]:>8}{v / 1e9:>9.2f} bn{v / sum(total.values()):>8.1%}")


if __name__ == "__main__":
    result = build()
    OUT.mkdir(exist_ok=True)
    with open(OUT / "br_agreements.csv", "w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, FIELDS)
        writer.writeheader()
        writer.writerows(result)
    show("Reading of the code", result, "reading")
    show("Official climate tag", result, "tag")
    show("Category of the tagged", [r for r in result if r["tag"] in ("principal", "secondary")], "category")
