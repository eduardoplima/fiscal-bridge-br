"""Train three BERT models on the human labels, by cross-validation, and measure the learning curve. Year 2024.

Usage:
  uv run --python 3.12 --with torch --with transformers python scripts/train_bert.py test   # invented texts, one short run
  uv run --python 3.12 --with torch --with transformers python scripts/train_bert.py run    # all; resumable
  uv run --python 3.12 --with torch --with transformers python scripts/train_bert.py activity  # labour in two, all the labels
Runs on this machine: only the public weights are downloaded, at a fixed revision. Writes the probabilities of the held-out items,
one line for each model, seed, fraction and part, to data/raw/tce/classifier/bert_<name>.jsonl, or activity_<name>.jsonl, which Git ignores.
Design: docs/decisions.md, 2026-12-26. The evaluation is in scripts/classify_commitments.py.
"""
import csv
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

from annotation_sample import ITEMS, KEY, LABELS, TCE, mask

OUT = TCE / "classifier"
EXAMPLES = Path(__file__).resolve().parent.parent / "codebook" / "classifier_examples.csv"
# name: (Hugging Face model, revision). The revision is that of the automatic conversion to safetensors by Hugging Face:
# the original files are in pickle, a format that can run code when it is opened.
MODELS = {
    "BERTimbau": ("neuralmind/bert-base-portuguese-cased", "4a78cfbf83c9c97533dd6d6694ca4323029ff061"),
    "LegalBert-pt": ("raquelsilveira/legalbertpt_fp", "82099c2fa4f0028d82ec3ef1a24756c7879841e4"),
    "GovBERT-BR": ("dccmpmgfinalisticas/GovBERT-BR", "c5054272a23562a05bc34135f4c8d8d7fa9d43b0"),
}
OBJECTS = ("mão de obra", "serviço com entrega", "não é serviço", "texto insuficiente")
TYPICAL, SUPPORT, UNKNOWN = "atividade típica", "atividade de apoio", "não dá para saber"
WITH_ACTIVITY = (TYPICAL, SUPPORT, *OBJECTS[1:])  # labour split by activity
PARTS, SEEDS, FRACTIONS = 5, (1, 2, 3, 4, 5), (0.25, 0.5, 0.75, 1.0)
RATE, EPOCHS, BATCH, GROUP, LENGTH = 3e-5, 10, 16, 4, 256


def split(rows, parts=PARTS):
    """{item: part}. A municipality, and any other that shares an identical text with it, stays in one part."""
    parent = {}

    def root(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x
    for r in rows:
        parent[root(("text", r["text"]))] = root(("city", r["city"]))
    groups = {}
    for r in rows:
        groups.setdefault(root(("city", r["city"])), []).append(r["item"])
    size, chosen = Counter({p: 0 for p in range(parts)}), {}
    for items in sorted(groups.values(), key=lambda g: (-len(g), g[0])):  # the largest first, to the smallest part
        part = min(size, key=lambda p: (size[p], p))
        size[part] += len(items)
        chosen.update(dict.fromkeys(items, part))
    return chosen


def nested(items, seed):
    """{fraction: items}: each training set contains the smaller ones."""
    order = sorted(items, key=int)
    random.Random(seed).shuffle(order)
    return {f: order[:round(f * len(order))] for f in FRACTIONS}


def sentence(row):
    return f'{row["creditor_type"]}. {row["budget_function"]}. {mask(row["text"])}'


def train(model_name, train_rows, test_rows, seed, epochs=EPOCHS, classes=OBJECTS):
    """Probabilities of the test rows, in the order of `classes`. The class of a row is in `object`."""
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup
    path, revision = MODELS[model_name]
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    torch.manual_seed(seed)
    tokenizer = AutoTokenizer.from_pretrained(path, revision=revision)
    model = AutoModelForSequenceClassification.from_pretrained(path, revision=revision, num_labels=len(classes),
                                                               use_safetensors=True).to(device)
    encode = lambda rows: tokenizer([sentence(r) for r in rows], truncation=True, max_length=LENGTH, padding=True,
                                    return_tensors="pt").to(device)
    decay = [p for n, p in model.named_parameters() if p.ndim > 1]
    plain = [p for n, p in model.named_parameters() if p.ndim <= 1]
    optimizer = torch.optim.AdamW([{"params": decay, "weight_decay": 0.01}, {"params": plain, "weight_decay": 0.0}], lr=RATE)
    steps = epochs * -(-len(train_rows) // BATCH)
    schedule = get_linear_schedule_with_warmup(optimizer, round(0.1 * steps), steps)
    rng, order = random.Random(seed), list(train_rows)
    model.train()
    for _ in range(epochs):
        rng.shuffle(order)
        for i in range(0, len(order), BATCH):
            batch = order[i:i + BATCH]
            batch.sort(key=lambda r: len(r["text"]))  # texts of similar length together: less padding and less memory
            for j in range(0, len(batch), GROUP):  # the gradients add up to those of the whole batch
                group = batch[j:j + GROUP]
                target = torch.tensor([classes.index(r["object"]) for r in group], device=device)
                (model(**encode(group), labels=target).loss * len(group) / len(batch)).backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            schedule.step()
            optimizer.zero_grad()
    model.eval()
    found = []
    with torch.no_grad():
        for i in range(0, len(test_rows), 32):
            found += model(**encode(test_rows[i:i + 32])).logits.softmax(-1).cpu().tolist()
    if device == "mps":
        del model, optimizer, schedule
        torch.mps.empty_cache()
    return found


def split_labour(object_, activity):
    """The class with labour split by activity; None for labour whose activity the text does not tell."""
    return object_ if object_ != OBJECTS[0] else None if activity == UNKNOWN else activity


def load(classes=OBJECTS):
    labels = {r["item"]: r["object"] if classes is OBJECTS else split_labour(r["object"], r["activity"]) for r in csv.DictReader(open(LABELS, encoding="utf-8"))}  # the last line holds
    city = {r["item"]: r["city"] for r in csv.DictReader(open(KEY, encoding="utf-8"))}
    return [{**r, "object": labels[r["item"]], "city": city[r["item"]]} for r in csv.DictReader(open(ITEMS, encoding="utf-8"))]


def labels_version(rows):
    import hashlib
    return hashlib.sha256(json.dumps([(r["item"], r["object"]) for r in rows]).encode()).hexdigest()[:8]


def run(prefix="bert", classes=OBJECTS, fractions=FRACTIONS):
    rows = load(classes)
    by_item, part, version = {r["item"]: r for r in rows}, split(rows), labels_version(rows)
    print("items by part:", dict(sorted(Counter(part.values()).items())), "| labels", version, flush=True)
    OUT.mkdir(exist_ok=True)
    for name in MODELS:
        path = OUT / f"{prefix}_{name}.jsonl"
        old = [json.loads(line) for line in open(path, encoding="utf-8")] if path.exists() else []
        if any(r["labels"] != version for r in old):
            sys.exit(f"{path.name} was made with other labels: move it first")
        done = {(r["seed"], r["fraction"], r["part"]) for r in old}
        with open(path, "a", encoding="utf-8") as f:
            for seed in SEEDS:
                for p in range(PARTS):
                    # labour of unknown activity is predicted but teaches nothing; there is none without the split
                    sets = nested([i for i in part if part[i] != p and by_item[i]["object"]], seed)
                    test = [r for r in rows if part[r["item"]] == p]
                    for fraction, items in sets.items():
                        if fraction not in fractions or (seed, fraction, p) in done:
                            continue
                        start = time.time()
                        found = train(name, [by_item[i] for i in items], test, seed, classes=classes)
                        f.write(json.dumps({"model": MODELS[name][0], "revision": MODELS[name][1], "labels": version,
                                            "seed": seed, "fraction": fraction, "part": p, "trained_on": len(items),
                                            "probabilities": {r["item"]: v for r, v in zip(test, found)}}) + "\n")
                        f.flush()
                        print(f"{name} seed {seed} part {p} on {len(items)}: {time.time() - start:.0f} s", flush=True)


def test():
    rows = list(csv.DictReader(open(EXAMPLES, encoding="utf-8")))
    for name in MODELS:
        start = time.time()
        found = train(name, rows * 20, rows, 1, epochs=2)
        right = sum(OBJECTS[max(range(4), key=v.__getitem__)] == r["object"] for r, v in zip(rows, found))
        print(f"{name}: {right} of {len(rows)} invented texts, after training on the same texts; {time.time() - start:.0f} s")


if __name__ == "__main__":
    {"test": test, "run": run, "activity": lambda: run("activity", WITH_ACTIVITY, (1.0,))}[sys.argv[1]]()
