"""Search strings of the literature review, and a pilot run on OpenAlex.

The strings live only here. The pilot counts the records of each string and checks which known papers it finds.
It does not replace the searches in Scopus, IEEE Xplore and the ACM Digital Library.

Usage: python3 scripts/pilot_search.py            # about 30 seconds; writes the files below
       python3 scripts/pilot_search.py --offline  # rewrites docs/search-strings.md from the saved counts

OpenAlex gives a small free daily budget by network address. With a key of your own in the environment variable
OPENALEX_API_KEY the budget is larger. Never write the key in a file of this repository.

Writes data/derived/literature/{counts,seeds,records}.csv and docs/search-strings.md.
"""
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/derived/literature"
DOC = ROOT / "docs/search-strings.md"
API = "https://api.openalex.org/works"
FIRST_YEAR = 2015
PAUSE = 1.1  # OpenAlex accepts one long boolean search per second
PAGE = 100

NLP = ["natural language processing", "text classification", "text mining", "named entity recognition",
       "information extraction", "language model", "language models", "BERT", "neural network", "neural networks"]
SPENDING = ["public procurement", "government procurement", "public spending", "public expenditure",
            "public expenditures", "public expenses", "government spending", "government expenditure",
            "public contracts", "bidding documents", "bidding notices", "public bidding", "court of accounts",
            "courts of accounts", "audit court", "audit courts", "government accounting", "public sector accounting"]
RESOURCE = ["dataset", "corpus", "benchmark", "annotated", "annotation", "labeled"]
BRAZIL = ["Portuguese", "Brazil", "Brazilian"]
LEGAL = ["legal", "judicial", "legislative", "governmental", "government", "public sector"]
CODING = ["chart of accounts", "account classification", "transaction classification", "expense classification",
          "expenditure classification", "ledger accounts", "occupation coding", "commodity classification",
          "tariff classification", "Harmonized System"]
INFERENCE = ["prediction-powered inference", "design-based supervised learning", "misclassification bias",
             "measurement error"]
MACHINE_LABELS = ["language model", "language models", "text classification", "automated annotation", "text as data"]

# Each string is a list of blocks joined by AND; the terms of a block are joined by OR.
STRINGS = {
    "S1": ("Core: NLP on public spending and external audit", [NLP, SPENDING, RESOURCE + BRAZIL]),
    "S2": ("Family: legal and governmental resources in Portuguese", [NLP, LEGAL, BRAZIL, RESOURCE]),
    "S3": ("Satellite: automatic coding of short descriptions", [NLP, CODING]),
    "S4": ("Satellite: statistical inference with machine labels", [INFERENCE, MACHINE_LABELS]),
}

# For the SBC library (SOL), BDTD and the CAPES catalogue, whose search forms take short expressions.
PORTUGUESE = [
    '("processamento de linguagem natural" OR "classificação de textos" OR "entidades nomeadas") '
    'AND ("gasto público" OR "despesa pública" OR "despesas públicas" OR empenho OR empenhos)',
    '("processamento de linguagem natural" OR "classificação de textos" OR "entidades nomeadas") '
    'AND ("tribunal de contas" OR "tribunais de contas" OR licitação OR licitações)',
    '("aprendizado de máquina" OR "modelos de linguagem") AND ("despesa de pessoal" OR "notas de empenho")',
]

# Known papers, by OpenAlex identifier, with the string expected to find each one.
SEEDS = {
    "W2888185184": ("LeNER-Br", "S2"),
    "W4226057607": ("UlyssesNER-Br", "S2"),
    "W4378942212": ("CDJUR-BR", "S2"),
    "W7123775866": ("LexCare.br", "S2"),
    "W4406941547": ("GovBERT-BR", "S2"),
    "W7247641385": ("decicontas.br", "S1"),
    "W4414578095": ("JurisTCU", "S1"),
    "W7216486167": ("LiPSet", "S1"),
    "W4405175775": ("BidCorpus", "S1"),
    "W7133509638": ("HelBERT", "S1"),
    "W4382052183": ("COVID-19 expenses, TCE/PI", "S1"),
    "W7222012742": ("Descriptive sufficiency of liquidation records", "S1"),
    "W4385485116": ("Auditing personnel expenses, TCM-GO", "S1"),
    "W7120383032": ("Personnel expenses, UFG dissertation", "S1"),
    "W7203820495": ("Semi-supervised, public expenditure", "S1"),
    "W3009032774": ("Purpose of public spending", "S1"),
    "W4388520288": ("Prediction-powered inference", "S4"),
    "W7133232943": ("Design-based supervised learning", "S4"),
}


def quote(term):
    return f'"{term}"' if " " in term or "-" in term else term


def boolean(blocks):
    return " AND ".join("(" + " OR ".join(map(quote, b)) + ")" for b in blocks)


def scopus(blocks):
    return f"TITLE-ABS-KEY({boolean(blocks)}) AND PUBYEAR > {FIRST_YEAR - 1}"


def ieee(blocks):
    """Metadata is the default scope of the command search; the year is a filter of the page."""
    return boolean(blocks)


def acm(blocks):
    """Every block may match in any of the three fields; the year is a filter of the page."""
    parts = []
    for b in blocks:
        terms = " OR ".join(map(quote, b))
        parts.append("(" + " OR ".join(f"{f}:({terms})" for f in ("Title", "Abstract", "Keyword")) + ")")
    return " AND ".join(parts)


def openalex_filter(blocks):
    return f"title_and_abstract.search:{boolean(blocks)},from_publication_date:{FIRST_YEAR}-01-01"


def get(filter_, page=1, per_page=PAGE):
    query = urllib.parse.urlencode({"filter": filter_, "per-page": per_page, "page": page,
                                    "select": "id,title,publication_year,doi,type"})
    key = os.environ.get("OPENALEX_API_KEY")
    request = urllib.request.Request(f"{API}?{query}", headers={"Authorization": f"Bearer {key}"} if key else {})
    for attempt in range(3):
        time.sleep(PAUSE)
        try:
            with urllib.request.urlopen(request, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("Retry-After") or 3)
            if e.code == 429 and wait > 60:
                sys.exit(f"OpenAlex daily budget used up; it returns in {wait / 3600:.1f} hours. Nothing was written.")
            if e.code != 429 or attempt == 2:
                raise
            time.sleep(wait)


def collect(blocks):
    """All records of a string."""
    first = get(openalex_filter(blocks))
    total, rows = first["meta"]["count"], first["results"]
    for page in range(2, -(-total // PAGE) + 1):
        rows += get(openalex_filter(blocks), page)["results"]
    return total, rows


def short(work):
    return work["id"].rsplit("/", 1)[-1]


def write(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run():
    counts, found, works = [], {}, {}
    for key, (_, blocks) in STRINGS.items():
        total, rows = collect(blocks)
        counts.append((key, total, date.today().isoformat()))
        for w in rows:
            works[short(w)] = w
            found.setdefault(short(w), []).append(key)
        print(key, total, "records,", len(rows), "saved")
    write(OUT / "counts.csv", ["string", "records", "searched_on"], counts)
    write(OUT / "seeds.csv", ["openalex_id", "paper", "expected", "found_by"],
          [(i, name, exp, " ".join(found.get(i, []))) for i, (name, exp) in SEEDS.items()])
    write(OUT / "records.csv", ["openalex_id", "year", "type", "title", "doi", "found_by"],
          [(i, w["publication_year"], w["type"], w["title"], w["doi"], " ".join(found[i]))
           for i, w in sorted(works.items(), key=lambda x: (found[x[0]], x[0]))])
    print(len(works), "distinct records")


def document():
    ran = (OUT / "counts.csv").exists()
    n = {c["string"]: c["records"] for c in read(OUT / "counts.csv")} if ran else {}
    lines = ["# Search strings", "",
             "Written by `scripts/pilot_search.py`; edit the script, not this file. How to use them: "
             "[literature-review.md](literature-review.md).", ""]
    if ran:
        day = read(OUT / "counts.csv")[0]["searched_on"]
        lines += [f"Counts: OpenAlex, title and abstract, {FIRST_YEAR} onwards, searched on {day}. "
                  "Other databases will give other numbers."]
    else:
        lines += ["The pilot run is pending, so there are no counts and no check of the known papers yet."]
    lines += ["", "| String | Purpose | Records |", "|---|---|---:|"]
    lines += [f"| {k} | {title} | {n.get(k, 'pending')} |" for k, (title, _) in STRINGS.items()]
    if ran:
        seeds = read(OUT / "seeds.csv")
        hits = sum(bool(s["found_by"]) for s in seeds)
        lines += ["", "## Known papers", "", f"Found by at least one string: {hits} of {len(seeds)}.", "",
                  "| Paper | Expected in | Found by |", "|---|---|---|"]
        lines += [f"| {s['paper']} | {s['expected']} | {s['found_by'] or 'not found'} |" for s in seeds]
    for k, (title, blocks) in STRINGS.items():
        lines += ["", f"## {k}. {title}"]
        for name, render in (("Scopus, advanced search", scopus), ("IEEE Xplore, command search", ieee),
                             ("ACM Digital Library, edit query", acm)):
            lines += ["", f"**{name}**", "", "```", render(blocks), "```"]
    lines += ["", "## In Portuguese: SOL (SBC), BDTD and CAPES catalogue", "",
              "Run one at a time. If the form does not accept parentheses, search the pairs of terms separately."]
    for q in PORTUGUESE:
        lines += ["", "```", q, "```"]
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if "--offline" not in sys.argv:
        run()
    document()
