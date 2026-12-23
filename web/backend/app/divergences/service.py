"""Open questions of the codebook and gaps between the MSC and its references.

Decisions are appended to codebook/decisions.csv; the last one for a rule holds and the others are its history.
Nothing here changes codebook/rules.csv or the mapping.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from datetime import datetime, timezone
from threading import Lock

from app.config import Settings
from app.data import number, query, read_csv
from app.divergences import schemas

FIELDS = list(schemas.Decision.model_fields)
TOLERANCE = 1.0  # BRL, as in scripts/check_years.py
_write = Lock()


class UnknownRule(ValueError):
    pass


class UnknownCategory(ValueError):
    pass


def _open_rules(settings: Settings) -> dict[tuple[str, str], dict[str, str]]:
    rules = read_csv(settings.codebook_dir / "rules.csv")
    return {(r["type"], r["pattern"]): r for r in rules if r["alternative"]}


def _categories(settings: Settings) -> dict[str, schemas.Category]:
    return {
        r["gfs"]: schemas.Category(gfs=r["gfs"], name=r["name"], primary=r["primary"] == "yes", source=r["source"])
        for r in read_csv(settings.codebook_dir / "categories.csv")}


def _decisions(settings: Settings) -> dict[tuple[str, str], list[schemas.Decision]]:
    out: dict[tuple[str, str], list[schemas.Decision]] = defaultdict(list)
    if settings.decisions_file.exists():
        for r in read_csv(settings.decisions_file):
            out[r["type"], r["pattern"]].append(schemas.Decision(**r))
    return out


def open_rules(settings: Settings) -> schemas.OpenRules:
    derived = settings.data_dir / "derived"
    categories, decisions = _categories(settings), _decisions(settings)
    mapping = read_csv(derived / "rule_mapping.csv")
    codes: dict[tuple[str, str], list[schemas.Code]] = defaultdict(list)
    for r in mapping:
        codes[r["type"], r["pattern"]].append(
            schemas.Code(code=r["code"], description=r["description"], value_brl=float(r["value_brl"])))
    source_names = {r["code"]: r["name"] for r in read_csv(derived / "funding_sources.csv")}
    by_source: dict[tuple[str, str], float] = defaultdict(float)
    for r in read_csv(derived / "generic_revenue_by_source.csv"):
        by_source[r["code"], r["source"]] += float(r["value_brl"])

    items = []
    for key, r in _open_rules(settings).items():
        used = sorted(codes[key], key=lambda c: -abs(c.value_brl))
        own = {c.code for c in used} if r["type"] == "revenue" else set()
        history = decisions.get(key, [])
        proposed, alternative = categories[r["gfs"]], categories[r["alternative"]]
        items.append(schemas.OpenRule(
            type=r["type"], pattern=r["pattern"], proposed=proposed, alternative=alternative,
            affects="balance" if proposed.primary != alternative.primary else "category",
            source=r["source"], note=r["note"], value_brl=sum(c.value_brl for c in used), codes=used,
            funding_sources=sorted(
                (schemas.SourceValue(code=c, source=s, name=source_names.get(s, ""), value_brl=v)
                 for (c, s), v in by_source.items() if c in own), key=lambda s: -abs(s.value_brl)),
            decision=history[-1] if history else None,
            rule_changed=bool(history) and history[-1].proposed_gfs != r["gfs"],
            history=history[::-1]))
    items.sort(key=lambda i: -abs(i.value_brl))
    inventory = read_csv(derived / "nature_inventory.csv")
    return schemas.OpenRules(
        years=sorted({int(y) for r in inventory for y in r["years"].split()}), mapped_codes=len(mapping),
        categories=list(categories.values()), items=items)


def decide(settings: Settings, body: schemas.DecisionIn) -> schemas.Decision:
    rule = _open_rules(settings).get((body.type, body.pattern))
    if rule is None:
        raise UnknownRule
    if body.decided_gfs not in _categories(settings):
        raise UnknownCategory
    decision = schemas.Decision(
        decided_at=datetime.now(timezone.utc).isoformat(timespec="seconds"), author=body.author, type=body.type,
        pattern=body.pattern, proposed_gfs=rule["gfs"], decided_gfs=body.decided_gfs,
        rationale=" ".join(body.rationale.split()))  # one line per decision keeps the git diff readable
    with _write:
        new = not settings.decisions_file.exists()
        with open(settings.decisions_file, "a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n")
            if new:
                w.writeheader()
            w.writerow(decision.model_dump())
    return decision


def paid_status(with_intra: float | None, without_intra: float | None) -> str:
    if with_intra is None or without_intra is None:
        return "not_comparable"
    a, b = abs(with_intra) < TOLERANCE, abs(without_intra) < TOLERANCE
    return "both" if a and b else "with_intra" if a else "without_intra" if b else "no_match"


def paid_expenditure(settings: Settings) -> list[schemas.PaidExpenditure]:
    derived = settings.data_dir / "derived"
    names = {r["uf"]: r["name"] for r in read_csv(derived / "state_context.csv")}
    out = []
    for r in read_csv(derived / "paid_expenditure_check.csv"):
        a, b = number(r["diff_with_intra"]), number(r["diff_without_intra"])
        out.append(schemas.PaidExpenditure(
            uf=int(r["uf"]), name=names[r["uf"]], year=int(r["year"]), published=number(r["published"]),
            diff_with_intra=a, diff_without_intra=b, status=paid_status(a, b)))
    return out


TITLES = """select type, code, arg_max(description, year) title, list(year order by year) as years from {files}
    where type <> 'account' group by type, code, lower(trim(description, ' .')) order by type, code, min(year)"""


def code_issues(settings: Settings) -> list[schemas.CodeIssue]:
    rows = [r for r in read_csv(settings.data_dir / "derived/nature_inventory.csv")
            if not r["description"] or int(r["titles"]) > 1]
    period = {int(y) for r in rows for y in r["years"].split()}
    titles: dict[tuple[str, str], list[schemas.Title]] = defaultdict(list)
    for t in query(TITLES, settings.data_dir / "interim/descriptions.parquet"):
        years = [y for y in t["years"] if y in period]
        if years:
            titles[t["type"], t["code"]].append(schemas.Title(title=t["title"], years=years))
    out = [
        schemas.CodeIssue(
            type=r["type"], code=r["code"], issue="title_changed" if r["description"] else "no_description",
            intra=r["intra"] == "true", titles=titles[r["type"], r["code"]], units=int(r["units"]),
            years=[int(y) for y in r["years"].split()], value_brl=float(r["value_brl"]))
        for r in rows]
    return sorted(out, key=lambda c: -abs(c.value_brl))
