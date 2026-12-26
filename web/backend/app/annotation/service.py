"""Blind annotation of the texts of commitments (docs/annotation-guide.md).

It reads the items file only. The key file, with element, municipality and amount, is never opened here.
Labels are appended; the last one for an item holds and the others are its history. Positions of the marked passages
count characters of the text in the items file.
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from threading import Lock

from app.annotation import schemas
from app.config import Settings
from app.data import read_csv

LABOUR = "mão de obra"
EXCERPT = 160
FIELDS = ["annotated_at", "annotator", "item", "object", "activity", "spans", "note"]
_write = Lock()


class UnknownItem(ValueError):
    pass


class InvalidLabel(ValueError):
    pass


def scheme(settings: Settings) -> schemas.Scheme:
    rows = read_csv(settings.codebook_dir / "annotation_labels.csv")
    options = {f: [schemas.Option(**{k: r[k] for k in ("value", "key", "definition")}) for r in rows if r["field"] == f]
               for f in ("object", "activity")}
    return schemas.Scheme(objects=options["object"], activities=options["activity"], labour=LABOUR)


def _items(settings: Settings) -> dict[int, dict[str, str]]:
    path = settings.annotation_items_file
    return {int(r["item"]): r for r in read_csv(path)} if path.exists() else {}


def _labels(settings: Settings) -> dict[int, schemas.Label]:
    path = settings.annotation_labels_file
    if not path.exists():
        return {}
    return {int(r["item"]): schemas.Label(**{**r, "spans": json.loads(r["spans"])}) for r in read_csv(path)}


def queue(settings: Settings) -> schemas.Queue:
    items, labels = _items(settings), _labels(settings)
    out = []
    for n, r in items.items():
        label = labels.get(n)
        text = r["text"]
        out.append(schemas.ItemSummary(
            item=n, excerpt=text if len(text) <= EXCERPT else text[:EXCERPT].rstrip() + "…",
            object=label.object if label else None, activity=label.activity if label else None))
    pending = [n for n in items if n not in labels]
    return schemas.Queue(total=len(items), done=len(items) - len(pending), next_pending=min(pending, default=None),
                         items=out)


def item(settings: Settings, number: int) -> schemas.Item:
    items, labels = _items(settings), _labels(settings)
    if number not in items:
        raise UnknownItem
    order = sorted(items)
    at = order.index(number)
    pending = [n for n in order[at + 1:] + order[:at] if n not in labels]
    r = items[number]
    return schemas.Item(
        item=number, text=r["text"], creditor_type=r["creditor_type"], creditor_name=r["creditor_name"],
        budget_function=r["budget_function"], label=labels.get(number), previous=order[at - 1] if at else None,
        next=order[at + 1] if at + 1 < len(order) else None, next_pending=pending[0] if pending else None,
        total=len(order), done=sum(n in labels for n in order))


def _check(settings: Settings, body: schemas.LabelIn, text: str) -> list[schemas.Span]:
    options = scheme(settings)
    if body.object not in {o.value for o in options.objects}:
        raise InvalidLabel("unknown object")
    if body.object != LABOUR:
        if body.activity or body.spans:
            raise InvalidLabel("activity and passages are only for labour")
        return []
    if body.activity not in {o.value for o in options.activities}:
        raise InvalidLabel("labour needs an activity")
    spans = sorted(body.spans, key=lambda s: s.start)
    if any(s.end <= s.start or s.end > len(text) for s in spans):
        raise InvalidLabel("passage outside the text")
    if any(a.end > b.start for a, b in zip(spans, spans[1:])):
        raise InvalidLabel("passages overlap")
    return spans


def annotate(settings: Settings, number: int, body: schemas.LabelIn) -> schemas.Item:
    items = _items(settings)
    if number not in items:
        raise UnknownItem
    spans = _check(settings, body, items[number]["text"])
    row = {"annotated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "annotator": settings.annotator,
           "item": number, "object": body.object, "activity": body.activity,
           "spans": json.dumps([s.model_dump() for s in spans]), "note": " ".join(body.note.split())}
    path = settings.annotation_labels_file
    with _write:
        new = not path.exists()
        with open(path, "a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n")
            if new:
                w.writeheader()
            w.writerow(row)
    return item(settings, number)
