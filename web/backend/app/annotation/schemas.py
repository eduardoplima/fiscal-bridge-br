from __future__ import annotations

from pydantic import BaseModel, Field


class Option(BaseModel):
    value: str
    key: str
    definition: str
    purpose: str  # what the category is for in the estimate
    examples: str
    caution: str  # what it is easily confused with; may be empty


class Scheme(BaseModel):
    objects: list[Option]
    activities: list[Option]
    labour: str  # the object that asks for an activity and accepts marked passages


class Span(BaseModel):
    start: int = Field(ge=0)
    end: int


class LabelIn(BaseModel):
    object: str
    activity: str = ""
    spans: list[Span] = []
    note: str = Field(default="", max_length=2000)


class Label(LabelIn):
    annotated_at: str
    annotator: str


class ItemSummary(BaseModel):
    item: int
    excerpt: str
    object: str | None
    activity: str | None


class Queue(BaseModel):
    total: int
    done: int
    next_pending: int | None
    items: list[ItemSummary]


class Item(BaseModel):
    item: int
    text: str
    creditor_type: str
    creditor_name: str
    budget_function: str
    label: Label | None
    previous: int | None
    next: int | None
    next_pending: int | None  # the first after this one, then from the start; never this one
    total: int
    done: int
