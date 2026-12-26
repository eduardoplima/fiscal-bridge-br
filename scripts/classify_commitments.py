"""Classify the text of commitments with one language model and with a keyword rule, and evaluate both. Year 2024.

Usage:
  python3 scripts/classify_commitments.py test [MODEL]      # invented texts of codebook/classifier_examples.csv
  python3 scripts/classify_commitments.py items [MODEL] --send-siai-texts   # the 300 annotated texts, to Azure
  python3 scripts/classify_commitments.py evaluate [MODEL]  # docs/classifier-2024.md; without MODEL output, only the rule
MODEL is the name of the deployment in Azure AI Foundry (default DeepSeek-V4-Flash). Resumable: each answer is one line
of data/raw/tce/classifier/, with the raw response, model, prompt version and codebook version. A failure is stored with
its error and without a label, and is tried again in the next run.

The model gets the text (CPF masked), the type of creditor and the budget function; never the name of the creditor, the
element, the municipality or the amount. A text may still name people or the municipality.
"""
import csv
import hashlib
import json
import math
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from annotation_sample import FRAME, ITEMS, KEY, LABELS, SIZES, TCE, mask
from estimate_labour import ASSISTED, INSUFFICIENT, LABOUR, estimate
from run_siai import read_env

ROOT = Path(__file__).resolve().parent.parent
SCHEME, PROMPT, EXAMPLES = (ROOT / "codebook" / n for n in
                            ("annotation_labels.csv", "classifier_prompt.txt", "classifier_examples.csv"))
OUT, REPORT = TCE / "classifier", ROOT / "docs" / "classifier-2024.md"
MODEL, TUNING = "DeepSeek-V4-Flash", 30  # the first items may be used to write the prompt, so they do not evaluate it
DELIVERY, NOT_SERVICE = "serviço com entrega", "não é serviço"
OBJECTS = (LABOUR, DELIVERY, NOT_SERVICE, INSUFFICIENT)

# The keyword rule: the first pattern found gives the label, on text in capitals without accents. It follows the
# examples of the codebook and rules 1 to 5 of docs/annotation-guide.md.
RULE = [(label, re.compile(pattern)) for label, pattern in (
    (NOT_SERVICE, r"(LOCACAO|ALUGUEL|ALUGUEIS)\b.{0,25}\bIMOVE|TARIFAS? BANCARI|AQUISICAO DE|\bTRIBUTO|\bAUXILIO "),
    (DELIVERY, r"COLETA|RESIDUO|\bLIXO|LOCACAO|ALUGUEL|\bSHOW|\bBANDA\b|APRESENTACAO|ARTISTIC|TRANSPORTE|\bEXAME|LABORATORI|"
               r"ENERGIA|INTERNET|TELEFON|SOFTWARE|PUBLICACAO|PAVIMENTACAO|CONSTRUCAO|REFORMA|CONSERTO"),
    (LABOUR, r"PLANTAO|PLANTOES|PLANTONISTA|POSTOS? DE (TRABALHO|VIGILANCIA)|TERCEIRIZ|MAO[ -]DE[ -]OBRA|\bMEDIC[OA]S?\b|"
             r"ENFERMEIR|PROFESSOR|MOTORISTA|VIGILAN|VIGIA|RECEPCIONISTA|OFICINEIR|\bCOPA\b|VARRICAO|CAPINA|\bPODA|"
             r"LIMPEZA(?! (URBANA|PUBLICA))"),
    (DELIVERY, r"MANUTENCAO (PREVENTIVA|CORRETIVA|D[EAO]S? (VEICULO|FROTA|PREDIO|EQUIPAMENTO|ILUMINACAO|MAQUINA|AR))"),
)]


def by_rule(text):
    plain = "".join(c for c in unicodedata.normalize("NFKD", text.upper()) if not unicodedata.combining(c))
    return next((label for label, pattern in RULE if pattern.search(plain)), INSUFFICIENT)


def version(*paths):
    return hashlib.sha256(b"".join(p.read_bytes() for p in paths)).hexdigest()[:8]


def system_prompt():
    rows = list(csv.DictReader(open(SCHEME, encoding="utf-8")))
    lines = lambda field: "\n".join(
        f'- "{r["value"]}": {r["definition"]} Exemplos: {r["examples"]}' + (f' Atenção: {r["caution"]}' if r["caution"] else "")
        for r in rows if r["field"] == field)
    return PROMPT.read_text(encoding="utf-8").format(objects=lines("object"), activities=lines("activity"))


def user_prompt(row):
    return f'Credor: {row["creditor_type"]}\nFunção: {row["budget_function"]}\nTexto do empenho: """{mask(row["text"])}"""'


def parse(content, activities):
    """The answer as {evidence, object, activity}, or ValueError. Nothing is repaired or guessed."""
    found = re.search(r"\{.*\}", content or "", re.S)
    if not found:
        raise ValueError("no JSON in the answer")
    answer = json.loads(found[0])
    label = {k: answer.get(k) or "" for k in ("evidence", "object", "activity")}
    if label["object"] not in OBJECTS:
        raise ValueError(f"unknown object: {label['object']}")
    if (label["object"] == LABOUR) != bool(label["activity"]) or label["activity"] not in ("", *activities):
        raise ValueError(f"activity does not fit the object: {label['activity']}")
    return label


def ask(url, key, body, tries=5):
    """(status, response). Waits and tries again when the service is busy."""
    for attempt in range(1, tries + 1):
        request = urllib.request.Request(url, json.dumps(body).encode(), {"api-key": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=120) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (408, 429, 500, 502, 503, 504) or attempt == tries:
                return e.code, {"error": e.read().decode(errors="replace")[:1000]}
            time.sleep(float(e.headers.get("Retry-After") or 2 ** attempt))
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == tries:
                return None, {"error": str(e)}
            time.sleep(2 ** attempt)


def answers(path):
    """{item: last record} of a file of answers."""
    if not path.exists():
        return {}
    return {r["item"]: r for r in map(json.loads, open(path, encoding="utf-8"))}


def output_path(name, model):
    safe = re.sub(r"[^\w.-]", "_", model)
    return OUT / f"{name}_{safe}_{version(PROMPT, SCHEME)}.jsonl"


def classify(rows, name, model):
    env = read_env(ROOT / ".env")
    host = urlparse(env["AZURE_OPENAI_ENDPOINT"])
    url, key = f"{host.scheme}://{host.hostname}/openai/v1/chat/completions", env["AZURE_OPENAI_API_KEY"]
    system = system_prompt()
    activities = [r["value"] for r in csv.DictReader(open(SCHEME, encoding="utf-8")) if r["field"] == "activity"]
    path = output_path(name, model)
    path.parent.mkdir(exist_ok=True)
    done = {i for i, r in answers(path).items() if r["label"]}
    todo = [r for r in rows if r["item"] not in done]

    def one(row):
        body = {"model": model, "temperature": 0, "seed": 2024, "max_tokens": 4000, "response_format": {"type": "json_object"},
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user_prompt(row)}]}
        status, response = ask(url, key, body)
        label, error = None, None
        try:
            label = parse(response["choices"][0]["message"]["content"], activities)
        except (KeyError, IndexError, TypeError, ValueError) as e:
            error = f"{type(e).__name__}: {e}"
        return {"item": row["item"], "label": label, "error": error, "status": status, "model": model,
                "prompt_version": version(PROMPT), "codebook_version": version(SCHEME),
                "classified_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "response": response}

    with open(path, "a", encoding="utf-8") as f, ThreadPoolExecutor(8) as pool:
        for n, record in enumerate(pool.map(one, todo), 1):
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            f.flush()
            if n == 10 and not any(r["label"] for r in answers(path).values()):
                pool.shutdown(cancel_futures=True)
                sys.exit(f"the first 10 answers failed: {record['status']} {record['error']}")
    result = answers(path)
    print(f"{path.name}: {sum(bool(r['label']) for r in result.values())} of {len(rows)} classified")
    return result


def scores(pairs):
    """[(label, n, precision, recall, F1)] of (human, predicted); a missing prediction is an error of the human label."""
    out = []
    for label in OBJECTS:
        hit = sum(h == p == label for h, p in pairs)
        human, predicted = sum(h == label for h, _ in pairs), sum(p == label for _, p in pairs)
        precision, recall = hit / predicted if predicted else 0.0, hit / human if human else 0.0
        out.append((label, human, precision, recall, 2 * hit / (human + predicted) if human + predicted else 0.0))
    return out


def mcnemar(first, second):
    """Exact two-sided p-value for two lists of right or wrong on the same items."""
    b, c = sum(x and not y for x, y in zip(first, second)), sum(y and not x for x, y in zip(first, second))
    n = b + c
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n) if n else 1.0


def evaluate(model):
    texts = {r["item"]: r["text"] for r in csv.DictReader(open(ITEMS, encoding="utf-8"))}
    human = {r["item"]: r for r in csv.DictReader(open(LABELS, encoding="utf-8"))}  # the last line holds
    amounts = dict.fromkeys(SIZES, 0.0)
    for r in csv.DictReader(open(FRAME, encoding="utf-8")):
        amounts[r["element"]] += max(0, float(r["amount"]) + float(r["reinforced"]) - float(r["cancelled"]))
    total = sum(amounts.values())
    sources = {"Keyword rule": {i: by_rule(t) for i, t in texts.items()}}
    found = answers(output_path("items", model))
    if found:
        sources[model] = {i: (r["label"] or {}).get("object") for i, r in found.items()}
    rows = [{"item": r["item"], "element": r["element"], "human": human[r["item"]]["object"],
             "weight": float(r["net_amount"]) / float(r["probability"])}
            for r in csv.DictReader(open(KEY, encoding="utf-8")) if int(r["item"]) > TUNING]
    free = [r for r in rows if int(r["item"]) not in ASSISTED]
    out = ["# Classifiers against the human labels, 2024", "",
           "Generated by `scripts/classify_commitments.py evaluate`. Automatic labels are hypotheses; the reference is one",
           f"annotator. The first {TUNING} items, kept for writing the prompt, are left out: {len(rows)} items. Without those whose human",
           f"label was suggested or confirmed by a language model: {len(free)} items.", "",
           "| Classifier | Items | Without label | Right | Macro-F1 | Right, unassisted items | Amount wrong on labour |",
           "|---|---|---|---|---|---|---|"]
    detail, right = [], {}
    for name, label in sources.items():
        pairs = [(r["human"], label.get(r["item"])) for r in rows]
        right[name] = [h == p for h, p in pairs]
        table = scores(pairs)
        wrong, margin = estimate(rows, amounts, lambda r: (r["human"] == LABOUR) != (label.get(r["item"]) == LABOUR))
        out.append(f"| {name} | {len(rows)} | {sum(p is None for _, p in pairs)} | {sum(right[name]) / len(rows):.0%} | "
                   f"{sum(t[4] for t in table) / len(table):.2f} | "
                   f"{sum(r['human'] == label.get(r['item']) for r in free) / len(free):.0%} | {wrong / total:.0%} +/-{margin / total:.0%} |")
        bias, spread = estimate(rows, amounts, lambda r: (r["human"] == LABOUR) - (label.get(r["item"]) == LABOUR))
        detail += ["", f"## {name}", "", "| Label | Human labels | Precision | Recall | F1 |", "|---|---|---|---|---|"]
        detail += [f"| {l} | {n} | {p:.2f} | {q:.2f} | {f:.2f} |" for l, n, p, q, f in table]
        detail += ["", "| Human label | " + " | ".join(f"→ {o}" for o in OBJECTS) + " | none |", "|---" * (len(OBJECTS) + 2) + "|"]
        detail += [f"| {h} | " + " | ".join(str(pairs.count((h, p))) for p in (*OBJECTS, None)) + " |" for h in OBJECTS]
        detail += ["", f"Labour by the annotator minus labour by the classifier: {bias / total:+.1%} of the amount, +/-{spread / total:.1%}. "
                   "The second number is the margin that a corrected estimate would keep if every commitment were classified."]
    if len(right) == 2:
        out += ["", f"Exact McNemar test between the two, on right and wrong labels: p = {mcnemar(*right.values()):.3f}."]
    text = "\n".join(out + detail) + "\n"
    REPORT.write_text(text, encoding="utf-8")
    print(text)


def main(args):
    names = [a for a in args[1:] if not a.startswith("--")]
    model = names[0] if names else MODEL
    if args[0] == "test":
        rows = [{**r, "item": str(i)} for i, r in enumerate(csv.DictReader(open(EXAMPLES, encoding="utf-8")), 1)]
        result = classify(rows, "test", model)
        for r in rows:
            label = result[r["item"]]["label"] or {}
            print("ok   " if (label.get("object"), label.get("activity")) == (r["object"], r["activity"]) else "WRONG",
                  r["text"][16:75], "|", label.get("object"), "|", label.get("activity"), "| rule:", by_rule(r["text"]),
                  result[r["item"]]["error"] or "")
    elif args[0] == "items":
        if "--send-siai-texts" not in args:
            sys.exit("this sends commitment texts to Azure: run again with --send-siai-texts, once it is authorised")
        rows = list(csv.DictReader(open(ITEMS, encoding="utf-8")))
        labelled = {r["item"] for r in csv.DictReader(open(LABELS, encoding="utf-8"))}
        if any(r["item"] not in labelled for r in rows):
            sys.exit("label every item before asking the model")
        classify(rows, "items", model)
    else:
        evaluate(model)


if __name__ == "__main__":
    main(sys.argv[1:] or sys.exit(__doc__))
