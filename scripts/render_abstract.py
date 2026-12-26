"""Fill the numbers of the abstract and of the README results. No number is typed by hand.

Usage: python3 scripts/render_abstract.py
Reads data/interim/pilot2024_*.csv, the SIAI totals and frame in data/raw/tce, docs/detection-2024.md and
docs/labour-estimate-300.md. Writes docs/abstract.md and the block between the `results` marks of README.md.
"""
import csv
import re
from pathlib import Path

from annotation_sample import FRAME
from compare_siai_siconfi import TCE, gap, personnel_in_group_3, siai_totals
from estimate_labour import ASSISTED

ROOT = Path(__file__).resolve().parent.parent
YEAR, ITEMS, LIMIT = 2024, 300, 500
MARKS = "<!-- results:start -->", "<!-- results:end -->"
RESULTS = """
| {year}, municipalities of RN | Result |
|---|---|
| Difference between the two reports, total expenditure | {total_gap} |
| Difference in personnel expenditure | {personnel_gap} |
| The same, after moving back personnel elements sent in another group | {reclassified_gap} |
| Smallest wrong group detected by comparing groups (80% of cases, {false_alarms} false alarms) | {group_size} of expenditure (95% interval {group_low} to {group_high}) |
| The same error in both reports | not detected by any comparison |
| Third-party services whose text describes labour | BRL {labour} billion, {labour_share} (95% interval {labour_low} to {labour_high} billion) |
| Third-party services whose text does not say what was contracted | {insufficient_share} of the amount |
| Declared in the element for outsourcing that counts as personnel | BRL {declared} billion |
"""


def cells(text, *start):
    """Cells of the only table row of a generated report that begins with these cells."""
    rows = [[c.strip() for c in line.strip("|\n ").split("|")] for line in text.splitlines() if line.startswith("|")]
    found = [r for r in rows if r[:len(start)] == list(start)]
    if len(found) != 1:
        raise ValueError(f"{len(found)} rows begin with {start}")
    return found[0]


def words(text):
    """Words of the abstract, without title and keywords."""
    return sum(len(p.replace("*", "").split()) for p in text.split("\n\n") if p.startswith("**") and "Keywords" not in p)


def billions(text):
    return f"{float(text.replace(',', '')) / 1000:.1f}"


def values():
    groups = [r for r in csv.DictReader(open(ROOT / "data" / "interim" / f"pilot{YEAR}_group.csv", encoding="utf-8"))
              if r["stage"] == "committed"]
    add = lambda column, g=None: sum(float(r[column]) for r in groups if g in (None, r["group"]))
    siai = siai_totals([r for p in sorted(TCE.glob(f"pilot{YEAR}_*.csv")) for r in csv.DictReader(open(p, encoding="utf-8"))])
    moved = sum(personnel_in_group_3(siai, c, "committed") for c in {r["city"] for r in groups})
    size = lambda x: f"{abs(x):.1%}"
    detection = (ROOT / "docs" / f"detection-{YEAR}.md").read_text(encoding="utf-8")
    labels = (ROOT / "docs" / f"labour-estimate-{ITEMS}.md").read_text(encoding="utf-8")
    labels = labels.split("## By element")[0]  # the last table repeats the rows without the assisted items
    # column 3 is the calibration with 10% of false alarms
    smallest, low, high = re.fullmatch(r"(\S+) \[(\S+), (\S+)\]", next(
        r[3] for r in [[c.strip() for c in line.strip("| ").split("|")] for line in detection.splitlines()]
        if r[:2] == ["wrong group", "groups"] and len(r) == 5)).groups()
    labour = cells(labels, "labour (minimum)")
    known = int(re.search(r"with the known error: (\d+)", detection)[1])
    alarms = re.findall(r"^\| (totals|groups) \| (\d+) \| (\d+) \| (\d+) \|$", detection, re.M)
    flagged = {r[0]: int(r[2]) for r in alarms}
    if flagged["groups"] != known:
        raise ValueError("the abstract says that comparing groups flags every municipality of the real case")
    net = [float(r["amount"]) + float(r["reinforced"]) - float(r["cancelled"]) for r in csv.DictReader(open(FRAME, encoding="utf-8"))]
    return {"year": YEAR, "items": ITEMS, "assisted": len(ASSISTED), "false_alarms": "10%",
            "commitments": f"{sum(v > 0 for v in net):,}",
            "total_gap": size(gap(add("siai"), add("dca"))), "personnel_gap": size(gap(add("siai", "1"), add("dca", "1"))),
            "reclassified_gap": size(gap(add("siai", "1") + moved, add("dca", "1"))),
            "known": known, "known_totals": flagged["totals"], "group_size": smallest, "group_low": low, "group_high": high,
            "labour": billions(labour[1]), "labour_share": labour[3],
            **dict(zip(("labour_low", "labour_high"), map(billions, labour[2].split(" to ")))),
            "insufficient_share": cells(labels, "insufficient text")[3],
            "declared": f"{sum(v for k, v in siai.items() if k[1] == '3' and k[3] == '34' and k[4] == 'committed') / 1e9:.2f}"}


def main():
    v = values()
    text = (ROOT / "docs" / "abstract.template.md").read_text(encoding="utf-8").format(**v)
    if words(text) > LIMIT:
        raise SystemExit(f"{words(text)} words, limit {LIMIT}")
    (ROOT / "docs" / "abstract.md").write_text(text, encoding="utf-8")
    readme = ROOT / "README.md"
    before, rest = readme.read_text(encoding="utf-8").split(MARKS[0])
    readme.write_text(before + MARKS[0] + "\n" + RESULTS.format(**v) + "\n" + MARKS[1] + rest.split(MARKS[1])[1], encoding="utf-8")
    print(f"{words(text)} words of {LIMIT}\n\n{text}{RESULTS.format(**v)}")


if __name__ == "__main__":
    main()
