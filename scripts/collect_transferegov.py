"""Collect the agreements between the federal government and states, municipalities and other bodies.

Usage: python3 scripts/collect_transferegov.py
Source: open data of Transferegov, module of discretionary and legal transfers (about 243 MB, refreshed daily).
"""
from download import download

BASE = "https://api-publica.transferegov.gestao.gov.br/downloads/dadosgov"
FILES = ("siconv_programa_proposta", "siconv_programa", "siconv_convenio", "siconv_proposta")

if __name__ == "__main__":
    for name in FILES:
        path = download(f"{BASE}/{name}.zip", f"transferegov/{name}.zip")
        print(name, path.stat().st_size, flush=True)
