# /// script
# dependencies = ["duckdb"]
# ///
"""Funding source of the two generic revenue codes. Usage: uv run scripts/check_generic_revenue.py

13999901 (other property revenue) and 29999901 (other capital revenue) do not say what was received. The funding
source (FR, last three digits of fonte_recursos; titles in the MSC layout) does in most cases. Writes
data/derived/generic_revenue_by_source.csv: net revenue collected by code, source, unit and year, 2023-2025, BRL.
"""
from pathlib import Path

import duckdb

DATA = Path(__file__).resolve().parent.parent / "data"
t = duckdb.sql(f"""select natureza_receita code, right(fonte_recursos, 3) source, cod_ibge uf, exercicio as "year",
        sum(valor::decimal(18, 2) * case natureza_conta when 'C' then 1 else -1 end) value_brl
    from read_parquet('{DATA}/interim/msc/*/*/*.parquet', union_by_name = true)
    where exercicio between 2023 and 2025 and natureza_receita in ('13999901', '29999901')
        and (conta_contabil like '6212%' or conta_contabil like '6213%')
    group by all order by all""")
t.write_csv(str(DATA / "derived" / "generic_revenue_by_source.csv"))
print("code, source, units, BRL bn, share of the code")
for r in duckdb.sql("""select code, source, count(distinct uf), round(sum(value_brl) / 1e9, 2),
        round(sum(value_brl) / sum(sum(value_brl)) over (partition by code), 3)
        from t group by 1, 2 qualify abs(sum(value_brl)) > 2e8 order by 1, 4 desc""").fetchall():
    print(*r)
print("judicial deposits (757, 758) in 29999901 by unit and year, BRL bn")
for r in duckdb.sql("""select uf, "year", round(sum(value_brl) / 1e9, 2) from t
        where code = '29999901' and source in ('757', '758') group by all order by 1, 2""").fetchall():
    print(*r)
