from __future__ import annotations

from collections import defaultdict

from app.config import Settings
from app.data import query, read_csv
from app.dictionary import schemas

# Titles that differ only in case or in the final full stop are the same title, as in scripts/build_inventory.py.
CODES = """
with t as (
  select type, code, arg_max(description, year) title, list(year order by year) as years, min(year) as first_year
  from {files}
  where ($kind = '' or type = $kind)
  group by type, code, lower(trim(description, ' .'))),
c as (
  select type, code, list({'title': title, 'years': years} order by first_year) titles,
         string_agg(title, ' ') all_titles, count(*) n
  from t group by type, code)
select type, code, titles, count(*) over () total from c
where (not $changed or n > 1)
  and (code like $prefix or contains(strip_accents(lower(all_titles)), strip_accents(lower($text))))
order by type, code limit $limit offset $offset
"""


def tables(settings: Settings) -> list[schemas.Table]:
    texts = {(r["table_group"], r["field"]): r for r in read_csv(settings.codebook_dir / "data_dictionary.csv")}
    out: dict[str, schemas.Table] = {}
    for r in read_csv(settings.data_dir / "derived/data_profile.csv"):
        table = out.setdefault(r["table"], schemas.Table(name=r["table"], path=f"data/{r['path']}",
                                                         rows=int(r["rows"]), fields=[]))
        text = texts[r["table_group"], r["field"]]
        table.fields.append(schemas.Field(
            name=r["field"], type=r["type"], description=text["description_pt"], source=text["source"],
            empty=int(r["empty"]), distinct_values=int(r["distinct_values"]), examples=r["examples"]))
    return list(out.values())


def codes(settings: Settings, kind: str, text: str, changed: bool, limit: int, offset: int) -> schemas.CodeSearch:
    text = text.strip()
    digits = text.replace(".", "")
    rows = query(CODES, settings.data_dir / "interim/descriptions.parquet", {
        "kind": kind, "text": text, "prefix": f"{digits}%" if digits.isdigit() else "", "changed": changed,
        "limit": limit, "offset": offset})
    return schemas.CodeSearch(
        total=rows[0]["total"] if rows else 0,
        items=[schemas.OfficialCode(type=r["type"], code=r["code"], titles=r["titles"]) for r in rows])


def categories(settings: Settings) -> list[schemas.Category]:
    used: dict[str, list[float]] = defaultdict(list)
    for r in read_csv(settings.data_dir / "derived/rule_mapping.csv"):
        used[r["gfs"]].append(float(r["value_brl"]))
    return [
        schemas.Category(gfs=r["gfs"], name=r["name"], primary=r["primary"] == "yes", source=r["source"],
                         codes=len(used[r["gfs"]]), value_brl=sum(used[r["gfs"]]))
        for r in read_csv(settings.codebook_dir / "categories.csv")]
