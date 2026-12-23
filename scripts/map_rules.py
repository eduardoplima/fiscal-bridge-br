"""Apply the code-based rules of the codebook. Usage: python3 scripts/map_rules.py   (after build_inventory.py)

codebook/rules.csv: a pattern matches the start of the code, "." stands for any digit, and the pattern with most
digits wins. Reads data/derived/nature_inventory.csv and writes data/derived/rule_mapping.csv.
The result is a hypothesis until it is validated against human annotation.
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(path):
    with open(ROOT / path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def best_rule(rules, kind, code):
    hits = [r for r in rules if r["type"] == kind and re.match(r["pattern"], code)]
    if not hits:
        return None
    size = lambda r: len(r["pattern"].replace(".", ""))
    top = [r for r in hits if size(r) == max(map(size, hits))]
    if len(top) > 1:
        raise ValueError(f"{kind} {code}: tie between {[r['pattern'] for r in top]}")
    return top[0]


def classify(rules, kind, code):
    """Return the rule of a code. Element 92 (expense of earlier years) takes the rule of its original element,
    given by digits 7-8, unless a rule names the code itself or that element has no rule."""
    own = best_rule(rules, kind, code)
    if kind == "expenditure" and code[2] == "9" and code[4:6] == "92" and code[6:] not in ("00", "92", "99"):
        if own is None or len(own["pattern"]) < 8:
            moved = best_rule(rules, kind, code[:4] + code[6:] + "00")
            if moved and len(moved["pattern"]) >= 6:
                return moved
    return own


def main():
    rules = read("codebook/rules.csv")
    primary = {c["gfs"]: c["primary"] == "yes" for c in read("codebook/categories.csv")}
    unknown = {r[k] for r in rules for k in ("gfs", "alternative") if r[k]} - primary.keys()
    if unknown:
        raise ValueError(f"categories not in the codebook: {unknown}")
    out, total, open_, used = [], defaultdict(float), defaultdict(float), set()
    for x in read("data/derived/nature_inventory.csv"):
        if x["intra"] == "true":  # eliminated in the GFS measure
            continue
        r = classify(rules, x["type"], x["code"]) or defaultdict(str)
        used.add((x["type"], r["pattern"]))
        alt = r["alternative"]
        effect = "" if not alt else "balance" if primary[r["gfs"]] != primary[alt] else "category"
        value = float(x["value_brl"])
        total[x["type"], r["gfs"] or "NO RULE"] += value
        if alt:
            open_[effect, x["type"], r["pattern"], r["gfs"], alt] += value
        out.append([x["type"], x["code"], x["description"], x["value_brl"], r["gfs"], alt, effect, r["pattern"],
                    r["source"], r["note"]])
    with open(ROOT / "data/derived/rule_mapping.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["type", "code", "description", "value_brl", "gfs", "alternative", "open_question_affects",
                    "pattern", "source", "note"])
        w.writerows(out)
    print("codes", len(out), "| without rule", sum(not o[4] for o in out),
          "| rules never used", sorted(r["pattern"] for r in rules if (r["type"], r["pattern"]) not in used))
    print("category, BRL bn")
    for (kind, gfs), v in sorted(total.items(), reverse=True):
        print(f"  {kind} {gfs} {v / 1e9:.2f}")
    print("open questions: what they affect, rule, chosen, alternative, BRL bn")
    for k, v in sorted(open_.items(), key=lambda i: (i[0][0], -abs(i[1]))):
        print(" ", *k, f"{v / 1e9:.2f}")


if __name__ == "__main__":
    main()
