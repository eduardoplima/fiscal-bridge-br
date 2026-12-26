"""Annotation sample: does the text of a commitment for third-party services describe labour? Year 2024.

Usage:
  python3 scripts/annotation_sample.py draw                       # draws the sample, writes the query for its texts
  uv run --with openpyxl python scripts/annotation_sample.py sheet  # builds the spreadsheet, after run_siai.py
Everything is read from and written to data/raw/tce, which Git ignores: texts may name people.

Design: monetary unit sampling within each element. The chance of a commitment is proportional to its net amount, and
those larger than the sampling interval enter with certainty. `probability` in the key gives the weight (1/probability).
The sheet hides element, municipality and amount from the annotator; they stay in the key file.
"""
import csv
import random
import re
import sys
from pathlib import Path

TCE = Path(__file__).resolve().parent.parent / "data" / "raw" / "tce"
FRAME, KEY = TCE / "annotation2024_frame_1.csv", TCE / "annotation2024_key.csv"
TEMPLATE, QUERY, TEXTS = (TCE / f"annotation2024_text{x}" for x in (".template.sql", ".sql", "_1.csv"))
SHEET = TCE / "annotation2024.xlsx"
SEED = 2024
SIZES = {"36": 60, "37": 40, "39": 200}  # natural persons, hired labour, legal entities
OBJECT = ["mão de obra", "serviço com entrega", "não é serviço", "texto insuficiente"]
ACTIVITY = ["atividade típica", "atividade de apoio", "não dá para saber"]
# 11 digits, with or without the CPF punctuation, not inside a longer number
CPF = re.compile(r"(?<![\d./-])\d{3}[. ]?\d{3}[. ]?\d{3}[- ]?\d{2}(?!\d)")
GUIDE = [
    "Leia só o texto, o tipo de credor e a função. Não consulte outras fontes nem peça opinião a um modelo.",
    "OBJETO: o que o texto diz que foi contratado?",
    "  mão de obra: o que se paga é o trabalho de pessoas (postos, plantões, horas, prestador que exerce uma função).",
    "  serviço com entrega: paga-se um resultado ou uso (obra, exame, sistema, evento, transporte, energia, publicação).",
    "  não é serviço: material, aluguel, tarifa, tributo, transferência, auxílio.",
    "  texto insuficiente: o texto não permite decidir. Não adivinhe.",
    "ATIVIDADE (só quando o objeto é mão de obra):",
    "  atividade típica: função própria do serviço público (médico, professor, enfermeiro, motorista do órgão).",
    "  atividade de apoio: limpeza, vigilância, copa, recepção e semelhantes.",
    "  não dá para saber: o texto não informa a função.",
    "Se houver mais de um objeto, marque o principal e escreva o outro em OBSERVAÇÃO.",
    "O rótulo descreve o texto. Ele não afirma erro nem despesa de pessoal: a LRF, art. 18, § 1º, exige substituição de servidor.",
    "Os nomes de credores pessoa física e os CPFs foram retirados, mas outros nomes podem ter ficado no texto. Não compartilhe.",
]


def draw(amounts, size, rng):
    """{id: probability} drawn with probability proportional to amount (systematic, random order).

    A unit at or above the interval is taken with certainty and the interval is computed again for the others."""
    rest, chosen = {k: v for k, v in amounts.items() if v > 0}, {}
    if len(rest) <= size:
        return dict.fromkeys(rest, 1.0)
    while True:
        step = sum(rest.values()) / (size - len(chosen))
        large = [k for k, v in rest.items() if v >= step]
        if not large:
            break
        for k in large:
            chosen[k] = 1.0
            del rest[k]
        if len(chosen) == size:
            return chosen
    order = sorted(rest)
    rng.shuffle(order)
    point, total, end = rng.random() * step, 0.0, len(chosen)
    for k in order:
        total += rest[k]
        if total > point and end < size:
            chosen[k] = rest[k] / step
            point += step
            end += 1
    return chosen


def mask(text):
    return CPF.sub("[CPF]", " ".join((text or "").split()))


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def make_draw():
    if SHEET.exists():
        sys.exit(f"{SHEET.name} exists and may hold annotations; move it before drawing again")
    frame = {r["id"]: r | {"net": round(float(r["amount"]) + float(r["reinforced"]) - float(r["cancelled"]), 2)}
             for r in csv.DictReader(open(FRAME, encoding="utf-8"))}
    rng, sample = random.Random(SEED), []
    for element, size in SIZES.items():
        amounts = {k: r["net"] for k, r in frame.items() if r["element"] == element}
        drawn = draw(amounts, size, rng)
        valid = [v for v in amounts.values() if v > 0]
        print(f"element {element}: {len(amounts)} commitments, {len(valid)} above zero, BRL {sum(valid)/1e6:.1f} m; drawn "
              f"{len(drawn)}, {sum(p == 1 for p in drawn.values())} with certainty, "
              f"{sum(amounts[k] for k in drawn)/sum(valid):.1%} of the amount, "
              f"{len({frame[k]['city'] for k in drawn})} municipalities")
        sample += [(k, p) for k, p in drawn.items()]
    rng.shuffle(sample)
    write_csv(KEY, [{"item": i, "id": k, "city": frame[k]["city"], "element": frame[k]["element"],
                     "modality": frame[k]["modality"], "net_amount": frame[k]["net"], "probability": p}
                    for i, (k, p) in enumerate(sample, 1)])
    QUERY.write_text(TEMPLATE.read_text(encoding="utf-8").replace("{ids}", ", ".join(str(int(k)) for k, _ in sample)),
                     encoding="utf-8")


def make_sheet():
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    if SHEET.exists():
        sys.exit(f"{SHEET.name} exists and may hold annotations; move it before building again")
    key = list(csv.DictReader(open(KEY, encoding="utf-8")))
    texts = {r["id"]: r for r in csv.DictReader(open(TEXTS, encoding="utf-8"))}
    if {r["id"] for r in key} != set(texts):
        sys.exit("the texts do not match the key; run the query again")
    book = Workbook()
    ws, guide = book.active, book.create_sheet("instruções")
    ws.title = "anotação"
    ws.append(["ITEM", "TEXTO DO EMPENHO", "CREDOR", "NOME (só PJ)", "FUNÇÃO", "OBJETO", "ATIVIDADE", "OBSERVAÇÃO"])
    for r in key:
        t = texts[r["id"]]
        ws.append([int(r["item"]), mask(t["text"]) or "(sem texto)", t["creditor_type"], mask(t["creditor_name"]),
                   t["budget_function"]])
        for c in ws[ws.max_row]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if c.data_type == "f":  # a text that starts with "=" is not a formula
                c.data_type = "s"
    last = ws.max_row
    for column, options in (("F", OBJECT), ("G", ACTIVITY)):
        v = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True, showErrorMessage=True)
        ws.add_data_validation(v)
        v.add(f"{column}2:{column}{last}")
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="FFE8A3" if c.column in (6, 7, 8) else "DDDDDD")
    for column, width in zip("ABCDEFGH", (7, 80, 14, 34, 18, 22, 20, 34)):
        ws.column_dimensions[column].width = width
    ws.freeze_panes = "B2"
    guide.column_dimensions["A"].width = 120
    for line in GUIDE:
        guide.append([line])
        guide.cell(guide.max_row, 1).alignment = Alignment(wrap_text=True)
    book.save(SHEET)
    masked = [mask(t["text"]) for t in texts.values()]
    print(f"{SHEET.relative_to(TCE.parents[2])}: {len(key)} items; without text {sum(not t for t in masked)}, "
          f"under 20 characters {sum(len(t) < 20 for t in masked)}, with [NOME] {sum('[NOME]' in t for t in masked)}, "
          f"with [CPF] {sum('[CPF]' in t for t in masked)}")


if __name__ == "__main__":
    {"draw": make_draw, "sheet": make_sheet}[sys.argv[1]]()
