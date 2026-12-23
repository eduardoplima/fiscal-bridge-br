"""Record where each manually downloaded raw file came from, with its hash.

Usage: python3 scripts/register_sources.py
Writes data/derived/sources.csv. Files fetched from the Siconfi API are in manifest.csv instead.
"""
import csv
import hashlib
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
THOT = "https://thot-arquivos.tesouro.gov.br/publicacao-anexo/"
SISWEB = "https://sisweb.tesouro.gov.br/apex/"
IBGE = "https://ftp.ibge.gov.br/"
SIDRA = "https://servicodados.ibge.gov.br/api/v3/agregados/"
SOURCES = {
    "stn/2025_leiaute_msc.xlsx": THOT + "27403",
    "stn/mdf13_mapeamentos_parte3_rreo.zip": THOT + "22085",
    "stn/mdf14_mapeamentos_parte3_rreo_2024-11-06.zip":
        SISWEB + "f?p=60031:9:::::P9_ID_ANEXO,P9_SEQ_ID,P9_TX_HASH:270,,A58B09AF94508087C0336FA152E3A679",
    "stn/mdf14_mapeamentos_parte3_rreo_2026-01-12.zip": SISWEB + "cosis/manuais/mdf.v5 (Anexos)",
    "stn/mdf14_mapeamentos_sintese_2026-01-12.pdf": SISWEB + "cosis/manuais/mdf.v5 (Anexos)",
    "stn/manual_estatisticas_fiscais.pdf": "https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/"
        "thot/arquivos/publicacoes/28680_1720938/Manual_Estatisticas_Fiscais.pdf",
    "imf/gfsm_2014.pdf": "https://www.imf.org/external/pubs/ft/gfs/manual/2014/gfsfinal.pdf",
    "stn/msc_documentos_anos_anteriores.zip": THOT + "29893",
    "ibge/contas_regionais_2024_especiais_2010_2024.zip":
        IBGE + "Contas_Regionais/2024/xls/Especiais_2010_2024_xls.zip",
    "ibge/projecoes_2024_tab4_indicadores.xlsx":
        IBGE + "Projecao_da_Populacao/Projecao_da_Populacao_2024/projecoes_2024_tab4_indicadores.xlsx",
    "ibge/sidra_6579_populacao_estimada.json": SIDRA + "6579/periodos/2021|2024|2025/variaveis/9324?localidades=N3[all]",
    "ibge/sidra_4709_censo_2022.json": SIDRA + "4709/periodos/2022/variaveis/93?localidades=N3[all]",
}

if __name__ == "__main__":
    raw = DATA / "raw"
    found = {str(p.relative_to(raw)) for d in ("stn", "ibge", "imf") for p in (raw / d).iterdir() if p.name[0] != "."}
    with open(DATA / "derived" / "sources.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["file", "url", "file_date", "sha256"])
        for name in sorted(found):
            p = raw / name
            w.writerow([name, SOURCES.get(name, ""), date.fromtimestamp(p.stat().st_mtime),
                        hashlib.sha256(p.read_bytes()).hexdigest()])
    print("files", len(found), "| without a recorded URL:", sorted(found - set(SOURCES)),
          "| missing on disk:", sorted(set(SOURCES) - found))
