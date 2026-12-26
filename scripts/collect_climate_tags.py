"""Collect the official climate tags of Brazil and of EU cohesion policy.

Usage: python3 scripts/collect_climate_tags.py
Brazil: federal expenditure 2010-2023 classified by SOF/MPO (climate, biodiversity, disaster risk).
Registry: every action of the federal budget, by year, to read the action codes of Transferegov.
EU: climate coefficients by intervention field, 2014-2020 and 2021-2027.
"""
from download import download

MPO = ("https://www.gov.br/planejamento/pt-br/assuntos/orcamento/gastos-climaticos/documento-dados-abertos/"
       "{}/@@download/file")
REGISTRY = ("https://orcamento.dados.gov.br/siopdoc/lib/exe/fetch.php/dados_abertos:cadastroacao:"
            "{0}:dados_acao{0}.csv")
EU = "https://cohesiondata.ec.europa.eu/resource/{}.json?$limit=5000"
FILES = {
    "climate_tags/br_climate_2010_2023.csv": MPO.format("base_gastos_climaticos_publicacao_2025.csv"),
    "climate_tags/br_dictionary.docx": MPO.format("dicionario-de-dados-gc_2010_2023_v27-03-2026.docx"),
    "climate_tags/eu_fields_2021_2027.json": EU.format("qc6z-w4rz"),
    "climate_tags/eu_fields_2014_2020.json": EU.format("xns4-t7ym"),
} | {f"budget_actions/{year}.csv": REGISTRY.format(year) for year in range(2010, 2024)}

if __name__ == "__main__":
    for target, url in FILES.items():
        print(target, download(url, target).stat().st_size, flush=True)
