"""Annotation sample: does the text of a commitment for third-party services describe labour? Year 2024.

Usage:
  python3 scripts/annotation_sample.py draw                       # draws the sample, writes the query for its texts
  python3 scripts/annotation_sample.py items                      # builds the items to annotate, after run_siai.py
  python3 scripts/annotation_sample.py margin                     # margin of error by number of items labelled
Everything is read from and written to data/raw/tce, which Git ignores: texts may name people.

Design: monetary unit sampling within each element. The chance of a commitment is proportional to its net amount, and
those larger than the sampling interval enter with certainty. `probability` in the key gives the weight (1/probability).
Items are annotated in the web app (web/README.md). They leave out element, municipality and amount, which stay in the
key file. The labels are defined in codebook/annotation_labels.csv.
"""
import csv
import math
import random
import re
import sys
from pathlib import Path

TCE = Path(__file__).resolve().parent.parent / "data" / "raw" / "tce"
FRAME, KEY = TCE / "annotation2024_frame_1.csv", TCE / "annotation2024_key.csv"
TEMPLATE, QUERY, TEXTS = (TCE / f"annotation2024_text{x}" for x in (".template.sql", ".sql", "_1.csv"))
ITEMS, LABELS = TCE / "annotation2024_items.csv", TCE / "annotation2024_labels.csv"
SEED = 2024
SIZES = {"36": 60, "37": 40, "39": 200}  # natural persons, hired labour, legal entities
TARGET = 0.05  # margin of error set on 2026-12-26 (docs/decisions.md)
# 11 digits, with or without the CPF punctuation, not inside a longer number
CPF = re.compile(r"(?<![\d./-])\d{3}[. ]?\d{3}[. ]?\d{3}[- ]?\d{2}(?!\d)")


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


def refuse_if_annotated(labels):
    """New items would no longer match the numbers and the positions already annotated."""
    if labels.exists():
        sys.exit(f"{labels.name} exists: the items are already being annotated; move it first")


def items(key, texts):
    """What the annotator may see, in the order of the key."""
    if {r["id"] for r in key} != {t["id"] for t in texts}:
        sys.exit("the texts do not match the key; run the query again")
    by_id = {t["id"]: t for t in texts}
    rows = [{"item": r["item"], "text": mask(t["text"]), "creditor_type": t["creditor_type"],
             "creditor_name": mask(t["creditor_name"]), "budget_function": t["budget_function"]}
            for r in key for t in [by_id[r["id"]]]]
    if any(ord(c) > 0xFFFF for r in rows for c in r["text"]):
        sys.exit("a text has characters that the browser counts as two; the marked positions would be wrong")
    return rows


def make_draw():
    refuse_if_annotated(LABELS)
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


def make_items():
    refuse_if_annotated(LABELS)
    rows = items(*(list(csv.DictReader(open(p, encoding="utf-8"))) for p in (KEY, TEXTS)))
    write_csv(ITEMS, rows)
    print(f"{ITEMS.name}: {len(rows)} items; without text {sum(not r['text'] for r in rows)}, "
          f"with [NOME] {sum('[NOME]' in r['text'] for r in rows)}, with [CPF] {sum('[CPF]' in r['text'] for r in rows)}")


def margin(amounts, counts, variance=0.25):
    """95% margin of the share of the amount, stratified by element. 0.25 is the worst case, a share of 50%.

    Approximate: normal, and with no gain from the units taken with certainty."""
    total = sum(amounts.values())
    return 1.96 * math.sqrt(sum((v / total) ** 2 * variance / counts[e] for e, v in amounts.items()))


def extra_items(amounts, counts, element, target):
    """Items to add to one element so that the worst-case margin meets the target."""
    extra = 0
    while margin(amounts, {**counts, element: counts[element] + extra}) > target:
        extra += 1
    return extra


def show_margin():
    amounts = dict.fromkeys(SIZES, 0.0)
    for r in csv.DictReader(open(FRAME, encoding="utf-8")):
        amounts[r["element"]] += max(0, float(r["amount"]) + float(r["reinforced"]) - float(r["cancelled"]))
    key = sorted(csv.DictReader(open(KEY, encoding="utf-8")), key=lambda r: int(r["item"]))
    for n in (70, 100, 150, 200, 300):  # the items are in random order, so the first n are a random part of the sample
        counts = {e: sum(r["element"] == e for r in key[:n]) for e in SIZES}
        m = margin(amounts, counts)
        print(f"{n} items: +/-{m:.1%} of the amount, BRL {m * sum(amounts.values()) / 1e6:.0f} m; by element",
              {e: f"{margin({e: 1}, counts):.1%}" for e in SIZES})
    print(f"target +/-{TARGET:.0%}, BRL {TARGET * sum(amounts.values()) / 1e6:.0f} m: labels alone need "
          f"{extra_items(amounts, SIZES, '39', TARGET)} more items of element 39; with a model, the {sum(SIZES.values())} "
          f"items are enough if its error is up to {0.25 * (TARGET / margin(amounts, SIZES)) ** 2:.1%} of the amount")


if __name__ == "__main__":
    {"draw": make_draw, "items": make_items, "margin": show_margin}[sys.argv[1]]()
