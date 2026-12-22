# /// script
# dependencies = ["duckdb"]
# ///
"""Compare paid primary expenditure in the MSC with RREO Annex 6, by unit and year.

Usage: uv run scripts/check_years.py   (after scripts/build_interim.py)
Only this item: its natures (31, 33, 44, 45 except elements 63, 64, 66) are taken from the 2023
mapping and applied to all years. Computed with and without modality 91 (intra-budgetary).
Writes data/derived/paid_expenditure_check.csv.
"""
from pathlib import Path

import duckdb

DATA = Path(__file__).resolve().parent.parent / "data"
SQL = f"""
with msc as (
  select year, uf, count(*) n_rows, count(natureza_despesa) rows_with_nd,
         sum(v) filter (prim) paid_with_intra,
         sum(v) filter (prim and natureza_despesa[3:4] <> '91') paid_without_intra
  from (select *, case natureza_conta when 'C' then valor else -valor end v,
          conta_contabil like '6221304%' and (natureza_despesa[1:2] in ('31','33','44')
            or (natureza_despesa[1:2] = '45' and (case when natureza_despesa[3:6] = '9092'
                then natureza_despesa[7:8] else natureza_despesa[5:6] end) not in ('63','64','66'))) prim
        from read_parquet('{DATA}/interim/msc/*/*/*.parquet', hive_partitioning = true))
  group by 1, 2),
rreo as (
  select exercicio, cod_ibge, max(valor) published from '{DATA}/interim/rreo6.parquet'
  where cod_conta like 'RREO6TotalDespesaPrimaria%' and coluna like 'DESPESAS PAGAS%' group by 1, 2)
select year, uf, n_rows, rows_with_nd, round(published, 2) published,
       round(paid_with_intra - published, 2) diff_with_intra,
       round(paid_without_intra - published, 2) diff_without_intra
from msc left join rreo on exercicio = year and cod_ibge = uf order by 1, 2
"""

if __name__ == "__main__":
    t = duckdb.sql(SQL)
    t.write_csv(str(DATA / "derived" / "paid_expenditure_check.csv"))
    for r in duckdb.sql("""select year, count(*) units, count(published) published,
        count(*) filter (abs(diff_with_intra) < 1) exact_with_intra,
        count(*) filter (abs(diff_without_intra) < 1) exact_without_intra from t group by 1 order by 1""").fetchall():
        print(dict(zip(("year", "units", "published", "exact_with_intra", "exact_without_intra"), r)))
    print("not exact under either reading:")
    for r in duckdb.sql("""select * from t where coalesce(
            least(abs(diff_with_intra), abs(diff_without_intra)), 1e99) >= 1""").fetchall():
        print(r)
