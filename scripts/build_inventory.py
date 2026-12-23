# /// script
# dependencies = ["duckdb"]
# ///
"""List the revenue and expenditure natures to classify. Usage: uv run scripts/build_inventory.py

Writes data/derived/nature_inventory.csv: one row per code, with its description in the MSC layout, the years and
units that use it, and its cash value in 2023-2025 (BRL, intra-budgetary included, all units added up).
Cash: revenue collected net of deductions (accounts 6.2.1.2 and 6.2.1.3); expenditure paid in the year
(6.2.2.1.3.04) plus carry-overs paid (6.3.1.4 and 6.3.2.2), the same stages as RREO Annex 6.
A code without a description stays empty. Codes with no cash value are left out.
"""
from pathlib import Path

import duckdb

DATA = Path(__file__).resolve().parent.parent / "data"
YEARS = (2023, 2024, 2025)

duckdb.sql(f"""create view m as select *, valor::decimal(18, 2) * case natureza_conta when 'C' then 1 else -1 end v
    from read_parquet('{DATA}/interim/msc/*/*/*.parquet', union_by_name = true) where exercicio in {YEARS}""")
# The most recent description is kept; "titles" counts the different ones, since a code can change meaning.
duckdb.sql(f"""create view d as select type, code, arg_max(description, year) description,
    count(distinct lower(trim(description, ' .'))) titles
    from '{DATA}/interim/descriptions.parquet' where year in {YEARS} group by all""")
duckdb.sql("""create table cash as
    select 'revenue' type, natureza_receita code, exercicio y, cod_ibge uf, v from m
    where conta_contabil like '6212%' or conta_contabil like '6213%'
    union all select 'expenditure', natureza_despesa, exercicio, cod_ibge, v from m
    where conta_contabil like '6221304%' or conta_contabil like '6314%' or conta_contabil like '6322%'""")
t = duckdb.sql("""with a as (select type, code, count(distinct uf) units, sum(v) value_brl,
        string_agg(distinct y::text, ' ' order by y::text) as years from cash where code is not null group by all)
    select a.type, a.code, d.description, coalesce(d.titles, 0) titles,
        case a.type when 'revenue' then a.code[1] in ('7', '8') else a.code[3:4] = '91' end intra,
        a."years", a.units, a.value_brl
    from a left join d using (type, code) order by a.type, a.code""")
t.write_csv(str(DATA / "derived" / "nature_inventory.csv"))

print("type, codes, without description, more than one title, intra, value (BRL)")
for r in duckdb.sql("""select type, count(*), count(*) filter (description is null), count(*) filter (titles > 1),
        count(*) filter (intra), sum(value_brl) from t group by 1""").fetchall():
    print(*r)
print("rows without a code: type, rows, value (BRL)")
for r in duckdb.sql("select type, count(*), sum(v) from cash where code is null group by 1").fetchall():
    print(*r)
print("codes needed to reach 90, 95 and 99% of the absolute value, intra-budgetary excluded")
for r in duckdb.sql("""with s as (select type, abs(value_brl) a, sum(abs(value_brl)) over (partition by type
        order by abs(value_brl) desc, code) / sum(abs(value_brl)) over (partition by type) c from t where not intra)
    select type, count(*) filter (c < .9) + 1, count(*) filter (c < .95) + 1, count(*) filter (c < .99) + 1, count(*)
    from s group by 1""").fetchall():
    print(*r)
