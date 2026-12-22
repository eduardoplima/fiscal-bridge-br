"""Primary balance (with RPPS), above the line, rebuilt from the MSC.

Rules: MDF 13th edition, "Mapeamentos - Parte III - RREO" (published 2024-01-26),
workbook "RREO - ANEXO 06", sheet "Anexo 6 - E, DF, M 2023".
https://thot-arquivos.tesouro.gov.br/publicacao-anexo/22085
Intra-budgetary items are included, as in the official mapping.
Not covered: PPP accounts (8.6.3.1.x, added to investment in the mapping).
"""
RPPS_SOURCES = {"800", "801", "802"}
# Non-primary revenue; intra-budgetary codes repeat these with first digit 7 / 8.
FIN_CURRENT = ("132101", "132102", "132103", "132104", "132105", "132999",
               "164101", "164103", "1922012", "1922064", "1944", "199911", "1999993")
FIN_ASSET_SALES = ("221101", "221102")
FIN_ELEMENTS = {"63", "64", "66"}
STAGES = {
    "paid": ("6221304",),
    "rpp_paid": ("6322",),
    "rpnp_paid": ("6314",),
}


def signed(row):
    """Credit positive, debit negative: classes 6212 and 62213 have credit nature."""
    return row["valor"] if row["natureza_conta"] == "C" else -row["valor"]


def is_rpps(row):
    return (row["fonte_recursos"] or "")[1:4] in RPPS_SOURCES


def is_primary_revenue(row):
    nr = row["natureza_receita"]
    if not nr:
        return False
    code = {"7": "1", "8": "2"}.get(nr[0], nr[0]) + nr[1:]
    if code[0] == "1":
        if code[1] == "7" and is_rpps(row):  # line V does not list 17/77
            return False
        return not code.startswith(FIN_CURRENT)
    if code[:2] == "22":
        return not code.startswith(FIN_ASSET_SALES)
    return code.startswith(("24", "291", "299"))


def is_primary_expenditure(row):
    nd = row["natureza_despesa"]
    if not nd:
        return False
    if nd[:2] in ("31", "33", "44"):
        return True
    if nd[:2] == "45":
        element = nd[6:8] if nd[2:6] == "9092" else nd[4:6]
        return element not in FIN_ELEMENTS
    return False


def is_intra(row):
    nd, nr = row["natureza_despesa"], row["natureza_receita"]
    return bool((nd and nd[2:4] == "91") or (nr and nr[0] in "78"))


def primary_balance(rows):
    out = {"revenue": 0.0, "paid": 0.0, "rpp_paid": 0.0, "rpnp_paid": 0.0,
           "intra_revenue": 0.0, "intra_expenditure": 0.0}
    for r in rows:
        acc = r["conta_contabil"]
        if acc.startswith(("6212", "6213")) and is_primary_revenue(r):
            out["revenue"] += signed(r)
            out["intra_revenue"] += signed(r) * is_intra(r)
        for stage, prefixes in STAGES.items():
            if acc.startswith(prefixes) and is_primary_expenditure(r):
                out[stage] += signed(r)
                out["intra_expenditure"] += signed(r) * is_intra(r)
    out["balance"] = out["revenue"] - out["paid"] - out["rpp_paid"] - out["rpnp_paid"]
    return {k: round(v, 2) for k, v in out.items()}


def published(rows):
    """Same items as reported in RREO Annex 6."""
    cols = {"DESPESAS PAGAS (a)": "paid", "RESTOS A PAGAR PROCESSADOS PAGOS (b)": "rpp_paid",
            "PAGOS (c)": "rpnp_paid"}
    out = {}
    for r in rows:
        if r["cod_conta"] == "RREO6TotalReceitaPrimaria" and r["coluna"].startswith("RECEITAS REALIZADAS"):
            out["revenue"] = r["valor"]
        elif r["cod_conta"] == "RREO6TotalDespesaPrimaria" and r["coluna"] in cols:
            out[cols[r["coluna"]]] = r["valor"]
        elif r["cod_conta"] == "ResultadoPrimarioComRPPSAcimaDaLinha":
            out["balance"] = r["valor"]
    return out
