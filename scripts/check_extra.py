# /// script
# dependencies = ["duckdb"]
# ///
"""Check the other MSC classes and months. Usage: uv run scripts/check_extra.py

Prints rows with wrong keys, repeated entries and gaps. Writes data/derived/double_entry_check.csv: debits minus
credits by unit and year for the asset (1-4), budget (5-6) and control (7-8) groups, December, in BRL.
"""
from pathlib import Path

import duckdb

DATA = Path(__file__).resolve().parent.parent / "data"
I = DATA / "interim"
MONTHS = f"""(select *, regexp_extract(filename, 'month=(\\d+)', 1)::int as month
    from read_parquet('{I}/msc_months/*/*.parquet', hive_partitioning = true, filename = true))"""
q = lambda s: duckdb.sql(s).fetchall()

print("months: rows, units x months, wrong year or month, wrong class or type:", q(f"""select count(*),
    count(distinct (cod_ibge, year, month)), count(*) filter (exercicio <> year or mes_referencia <> month),
    count(*) filter (classe_conta <> 6 or tipo_valor <> 'ending_balance') from {MONTHS}"""))
# Several entries may share all codes; entrada_msc numbers each entry, so a repeat would mean a paging error.
print("months: repeated entries:", q(f"""select count(*) from (select 1 from {MONTHS}
    group by cod_ibge, year, month, entrada_msc having count(*) > 1)""")[0][0])
print("other classes: repeated entries:", q(f"""select count(*) from (select 1 from read_parquet(
    '{I}/msc_classes/*/*.parquet', union_by_name = true)
    group by cod_ibge, exercicio, entrada_msc having count(*) > 1)""")[0][0])
for e in ("msc_orcamentaria", "msc_patrimonial", "msc_controle"):
    print(e, "rows, units x years x classes, wrong month:", q(f"""select count(*),
        count(distinct (cod_ibge, exercicio, classe_conta)), count(*) filter (mes_referencia <> 12)
        from '{I}/msc_classes/{e}/*.parquet'"""))

# Decimal, not float: float sums change with the order in which the threads finish.
t = duckdb.sql(f"""
with a as (select exercicio y, cod_ibge uf, classe_conta c, valor::decimal(18, 2) valor, natureza_conta dc from read_parquet(
             ['{I}/msc_classes/*/*.parquet', '{I}/msc/*/*/*.parquet'], union_by_name = true)),
g as (select y, uf, case when c <= 4 then '1-4' when c <= 6 then '5-6' else '7-8' end grp,
        sum(case dc when 'D' then valor else -valor end) diff, sum(valor) filter (dc = 'D') debits from a group by all)
select y as year, uf, grp as classes, debits, diff as debits_minus_credits
from g order by all""")
t.write_csv(str(DATA / "derived" / "double_entry_check.csv"))
print("double entry: year, classes, units, balanced (< BRL 1), largest gap")
for r in duckdb.sql("""select year, classes, count(*), count(*) filter (abs(debits_minus_credits) < 1),
        max(abs(debits_minus_credits)) from t group by 1, 2 order by 2, 1""").fetchall():
    print(r)
for r in duckdb.sql("""select * from t where abs(debits_minus_credits) >= 1
        order by abs(debits_minus_credits) desc limit 12""").fetchall():
    print(r)
