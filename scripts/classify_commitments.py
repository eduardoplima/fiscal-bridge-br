"""Classify the text of commitments with language models and a keyword rule; evaluate them and the BERT models. Year 2024.

Usage:
  python3 scripts/classify_commitments.py test [MODEL]      # invented texts of codebook/classifier_examples.csv
  python3 scripts/classify_commitments.py items [MODEL] --send-siai-texts   # the 300 annotated texts, to Azure
  python3 scripts/classify_commitments.py evaluate          # docs/classifier-2024.md, with every classifier already run
MODEL is one of MODELS, the deployments in Azure AI Foundry; without it, all of them, in turn. Resumable: each answer is one line
of data/raw/tce/classifier/, with the raw response, model, prompt version and codebook version. A failure is stored with
its error and without a label, and is tried again in the next run.

The model gets the text (CPF masked), the type of creditor and the budget function; never the name of the creditor, the
element, the municipality or the amount. A text may still name people or the municipality.
"""
import csv
import hashlib
import json
import random
import re
import statistics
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
from train_bert import FRACTIONS, PARTS, SEEDS, TYPICAL, WITH_ACTIVITY, labels_version, split_labour

ROOT = Path(__file__).resolve().parent.parent
SCHEME, PROMPT, EXAMPLES = (ROOT / "codebook" / n for n in
                            ("annotation_labels.csv", "classifier_prompt.txt", "classifier_examples.csv"))
OUT, REPORT = TCE / "classifier", ROOT / "docs" / "classifier-2024.md"
# Deployment: does it reason? Then it takes max_completion_tokens and no temperature. The first is the main one (docs/decisions.md).
MODELS = {"DeepSeek-V4-Flash": False, "gpt-4.1": False, "gpt-5.1": True}
RULE_NAME, REPLICATES = "Keyword rule", 2000
RUNS = len(FRACTIONS) * PARTS * len(SEEDS)  # of each BERT model
TUNING = 30  # the first items may be used to write the prompt, so they do not evaluate it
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


def request_body(model, system, row):
    limits = {"max_completion_tokens": 4000} if MODELS[model] else {"max_tokens": 4000, "temperature": 0}
    return {"model": model, "seed": 2024, **limits, "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user_prompt(row)}]}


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
        status, response = ask(url, key, request_body(model, system, row))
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


def macro_f1(pairs):
    return sum(t[4] for t in scores(pairs)) / len(OBJECTS)


def holm(values):
    """p-values adjusted for the number of comparisons, in the same order."""
    order, out, worst = sorted(range(len(values)), key=values.__getitem__), [0.0] * len(values), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, (len(values) - rank) * values[i]))
        out[i] = worst
    return out


def paired_bootstrap(clusters, replicates=REPLICATES, seed=2024):
    """(difference of macro-F1, low, high, p) between two classifiers, drawing municipalities with replacement.

    `clusters`: a list by municipality of [(human, first, second)]."""
    rng, both = random.Random(seed), lambda rows: (macro_f1([(h, a) for h, a, _ in rows]) - macro_f1([(h, b) for h, _, b in rows]))
    found = sorted(both([r for c in rng.choices(clusters, k=len(clusters)) for r in c]) for _ in range(replicates))
    below, above = sum(d <= 0 for d in found), sum(d >= 0 for d in found)
    return (both([r for c in clusters for r in c]), found[int(0.025 * replicates)], found[int(0.975 * replicates) - 1],
            min(1.0, 2 * (min(below, above) + 1) / (replicates + 1)))


def bert_labels(records, fraction=1.0, classes=OBJECTS):
    """{seed: {item: label}} and {item: label of the mean probability over the seeds}."""
    seeds, total = {}, {}
    best = lambda v: classes[max(range(len(classes)), key=v.__getitem__)]
    for r in records:
        if r["fraction"] == fraction:
            for item, v in r["probabilities"].items():
                seeds.setdefault(r["seed"], {})[item] = best(v)
                total[item] = [a + b for a, b in zip(total.get(item, [0] * len(classes)), v)]
    return seeds, {i: best(v) for i, v in total.items()}


def learning_curve(human, bert):
    """Lines of the report. The rule for more labels was set before training, in docs/decisions.md."""
    fractions = sorted({r["fraction"] for records in bert.values() for r in records})
    out = ["", "## Learning curve of the BERT models", "",
           "Macro-F1 on all the items, each predicted by a model that did not see it nor its municipality. Mean of single seeds, and",
           "standard deviation over the seeds.", "",
           "| Model | " + " | ".join(f"{f:.0%} of the labels" for f in fractions) + " |", "|---" * (len(fractions) + 1) + "|"]
    means = []
    for name, records in bert.items():
        cells = []
        for f in fractions:
            values = [macro_f1([(human[i], p) for i, p in labels.items()]) for labels in bert_labels(records, f)[0].values()]
            cells.append((statistics.mean(values), statistics.stdev(values)))
        means.append([m for m, _ in cells])
        out.append(f"| {name} | " + " | ".join(f"{m:.3f} ({d:.3f})" for m, d in cells) + " |")
    average = [statistics.mean(c) for c in zip(*means)]
    out.append("| Mean | " + " | ".join(f"{m:.3f}" for m in average) + " |")
    trained = {f: statistics.mean(r["trained_on"] for rs in bert.values() for r in rs if r["fraction"] == f) for f in fractions}
    gain = average[-1] - average[-2]
    out += ["", "Labels used in training, on average: " + ", ".join(f"{trained[f]:.0f}" for f in fractions) + ". "
            f"The last step adds {gain:+.3f}. The rule asks for 300 more items from +0.020: "
            + ("**more labels are proposed**." if gain >= 0.02 else "**the labels stop at 300**.")]
    return out


def activity_table(rows, amounts, activity, sources):
    """Lines of the report on labour in a typical activity, the closest to what the fiscal rule counts as personnel."""
    if not sources:
        return []
    total, alone = sum(amounts.values()), estimate(rows, amounts, lambda r: activity[r["item"]] == TYPICAL)
    out = ["", "## Labour in a typical activity", "",
           "The part of labour closest to what the fiscal rule counts as personnel (docs/standards-bridge.md). BERT models trained",
           "again with labour split in two, decided after the rule was read. Same columns as above.", "",
           "| Classifier | Precision | Recall | Amount, BRL m | Error to correct | Margin |", "|---|---|---|---|---|---|",
           f"| Labels alone | | | {alone[0] / 1e6:,.0f} | | +/-{alone[1] / total:.1%} |"]
    for name, label in sources.items():
        found, true = [label.get(r["item"]) == TYPICAL for r in rows], [activity[r["item"]] == TYPICAL for r in rows]
        hit = sum(a and b for a, b in zip(found, true))
        raw = estimate(rows, amounts, lambda r: label.get(r["item"]) == TYPICAL)
        bias = estimate(rows, amounts, lambda r: (activity[r["item"]] == TYPICAL) - (label.get(r["item"]) == TYPICAL))
        out.append(f"| {name} | {hit / sum(found) if sum(found) else 0:.2f} | {hit / sum(true):.2f} | {raw[0] / 1e6:,.0f} | "
                   f"{bias[0] / total:+.1%} | +/-{bias[1] / total:.1%} |")
    return out


def evaluate():
    texts = {r["item"]: r["text"] for r in csv.DictReader(open(ITEMS, encoding="utf-8"))}
    last = {r["item"]: r for r in csv.DictReader(open(LABELS, encoding="utf-8"))}  # the last line holds
    human, activity = ({i: r[k] for i, r in last.items()} for k in ("object", "activity"))
    typical = {}
    amounts = dict.fromkeys(SIZES, 0.0)
    for r in csv.DictReader(open(FRAME, encoding="utf-8")):
        amounts[r["element"]] += max(0, float(r["amount"]) + float(r["reinforced"]) - float(r["cancelled"]))
    total = sum(amounts.values())
    sources = {RULE_NAME: {i: by_rule(t) for i, t in texts.items()}}
    bert = {}
    for path in sorted(OUT.glob("bert_*.jsonl")):
        records = [json.loads(line) for line in open(path, encoding="utf-8")]
        if len(records) != RUNS:
            print(f"{path.name}: {len(records)} of {RUNS} runs, left out", file=sys.stderr)
        elif records[0]["labels"] != labels_version([{"item": i, "object": human[i]} for i in texts]):
            print(f"{path.name}: trained on other labels, left out", file=sys.stderr)
        else:
            bert[path.stem[5:]] = records
            sources[path.stem[5:]] = bert_labels(records)[1]
    version = labels_version([{"item": i, "object": split_labour(human[i], activity[i])} for i in texts])
    for path in sorted(OUT.glob("activity_*.jsonl")):
        records = [json.loads(line) for line in open(path, encoding="utf-8")]
        if len(records) == PARTS * len(SEEDS) and records[0]["labels"] == version:
            typical[path.stem[9:]] = bert_labels(records, classes=WITH_ACTIVITY)[1]
        else:
            print(f"{path.name}: incomplete or trained on other labels, left out", file=sys.stderr)
    for model in MODELS:
        found = answers(output_path("items", model))
        if found:
            typical[model] = {i: (r["label"] or {}).get("activity") for i, r in found.items()}
            sources[model] = {i: (r["label"] or {}).get("object") for i, r in found.items()}
    rows = [{"item": r["item"], "element": r["element"], "city": r["city"], "human": human[r["item"]],
             "weight": float(r["net_amount"]) / float(r["probability"])}
            for r in csv.DictReader(open(KEY, encoding="utf-8")) if int(r["item"]) > TUNING]
    free = [r for r in rows if int(r["item"]) not in ASSISTED]
    main_name = next((m for m in MODELS if m in sources), RULE_NAME)
    out = ["# Classifiers against the human labels, 2024", "",
           "Generated by `scripts/classify_commitments.py evaluate`. Automatic labels are hypotheses; the reference is one",
           f"annotator. The first {TUNING} items, kept for writing the prompt, are left out: {len(rows)} items. Without those whose human",
           f"label was suggested or confirmed by a language model: {len(free)} items. A BERT label is the one with the highest mean",
           "probability over 5 seeds, from models that saw neither the item nor its municipality.", "",
           "| Classifier | Without label | Right | Macro-F1 | Right, unassisted items | Amount wrong on labour |",
           "|---|---|---|---|---|---|"]
    alone = estimate(rows, amounts, lambda r: r["human"] == LABOUR)
    amount = [f"| Labels alone | {alone[0] / 1e6:,.0f} | | +/-{alone[1] / total:.1%} |"]
    detail = []
    for name, label in sources.items():
        pairs = [(r["human"], label.get(r["item"])) for r in rows]
        wrong = estimate(rows, amounts, lambda r: (r["human"] == LABOUR) != (label.get(r["item"]) == LABOUR))
        out.append(f"| {name} | {sum(p is None for _, p in pairs)} | {sum(h == p for h, p in pairs) / len(rows):.0%} | "
                   f"{macro_f1(pairs):.2f} | {sum(r['human'] == label.get(r['item']) for r in free) / len(free):.0%} | "
                   f"{wrong[0] / total:.0%} +/-{wrong[1] / total:.0%} |")
        raw = estimate(rows, amounts, lambda r: label.get(r["item"]) == LABOUR)
        bias = estimate(rows, amounts, lambda r: (r["human"] == LABOUR) - (label.get(r["item"]) == LABOUR))
        amount.append(f"| {name} | {raw[0] / 1e6:,.0f} | {bias[0] / total:+.1%} | +/-{bias[1] / total:.1%} |")
        detail += ["", f"## {name}", "", "| Label | Human labels | Precision | Recall | F1 |", "|---|---|---|---|---|"]
        detail += [f"| {l} | {n} | {p:.2f} | {q:.2f} | {f:.2f} |" for l, n, p, q, f in scores(pairs)]
        detail += ["", "| Human label | " + " | ".join(f"→ {o}" for o in OBJECTS) + " | none |", "|---" * (len(OBJECTS) + 2) + "|"]
        detail += [f"| {h} | " + " | ".join(str(pairs.count((h, p))) for p in (*OBJECTS, None)) + " |" for h in OBJECTS]
    others = [n for n in sources if n != main_name]
    if others:
        cities = {}
        for r in rows:
            cities.setdefault(r["city"], []).append(r)
        tests = [paired_bootstrap([[(r["human"], sources[n].get(r["item"]), sources[main_name].get(r["item"])) for r in c]
                                   for c in cities.values()]) for n in others]
        out += ["", f"## Difference to {main_name}", "",
                f"Macro-F1, with {REPLICATES:,} draws of the {len(cities)} municipalities; p-values adjusted by Holm.", "",
                "| Classifier | Difference | 95% interval | p |", "|---|---|---|---|"]
        out += [f"| {n} | {d:+.2f} | {low:+.2f} to {high:+.2f} | {p:.3f} |"
                for n, (d, low, high, _), p in zip(others, tests, holm([t[3] for t in tests]))]
    out += ["", "## Does the amount of labour depend on the classifier?", "",
            "The amount by the classifier, on the same items; the error to correct, which is labour by the annotator minus labour by",
            "the classifier; and the margin of that error, which is what a corrected estimate would keep if every commitment were",
            "classified. On these items the corrected amount equals that of the labels by construction: the gain is in the margin.", "",
            "| Classifier | Labour, BRL m | Error to correct | Margin |", "|---|---|---|---|"] + amount
    present = [m for m in MODELS if m in sources]
    if len(present) > 1:
        same = sum(len({sources[m].get(r["item"]) for m in present}) == 1 for r in rows)
        out += ["", f"The {len(present)} language models give the same label to {same / len(rows):.0%} of the items. Agreement is not accuracy."]
    out += activity_table(rows, amounts, activity, typical)
    if bert:
        out += learning_curve(human, bert)
    text = "\n".join(out + detail) + "\n"
    REPORT.write_text(text, encoding="utf-8")
    print(text)


def main(args):
    names = [a for a in args[1:] if not a.startswith("--")] or list(MODELS)
    if set(names) - set(MODELS):
        sys.exit(f"MODEL must be one of {', '.join(MODELS)}")
    if args[0] == "test":
        rows = [{**r, "item": str(i)} for i, r in enumerate(csv.DictReader(open(EXAMPLES, encoding="utf-8")), 1)]
        for model in names:
            result = classify(rows, "test", model)
            for r in rows:
                label = result[r["item"]]["label"] or {}
                print("ok   " if (label.get("object"), label.get("activity")) == (r["object"], r["activity"]) else "WRONG",
                      r["text"][16:75], "|", label.get("object"), "|", label.get("activity"), result[r["item"]]["error"] or "")
    elif args[0] == "items":
        if "--send-siai-texts" not in args:
            sys.exit("this sends commitment texts to Azure: run again with --send-siai-texts, once it is authorised")
        rows = list(csv.DictReader(open(ITEMS, encoding="utf-8")))
        labelled = {r["item"] for r in csv.DictReader(open(LABELS, encoding="utf-8"))}
        if any(r["item"] not in labelled for r in rows):
            sys.exit("label every item before asking the model")
        for model in names:
            classify(rows, "items", model)
    else:
        evaluate()


if __name__ == "__main__":
    main(sys.argv[1:] or sys.exit(__doc__))
