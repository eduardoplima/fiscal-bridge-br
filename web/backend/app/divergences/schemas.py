from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Kind = Literal["revenue", "expenditure"]


class Decision(BaseModel):
    decided_at: str
    author: str
    type: Kind
    pattern: str
    proposed_gfs: str
    decided_gfs: str
    rationale: str


class DecisionIn(BaseModel):
    author: Literal["Eduardo", "Ana Clara"]
    type: Kind
    pattern: str
    decided_gfs: str
    rationale: str = Field(min_length=1, max_length=4000)


class Category(BaseModel):
    gfs: str
    name: str
    primary: bool
    source: str


class Code(BaseModel):
    code: str
    description: str
    value_brl: float


class SourceValue(BaseModel):
    code: str
    source: str
    name: str
    value_brl: float


class OpenRule(BaseModel):
    """A rule of the codebook that names a second possible category."""

    type: Kind
    pattern: str
    proposed: Category
    alternative: Category
    affects: Literal["balance", "category"]
    source: str
    note: str
    value_brl: float
    codes: list[Code]
    funding_sources: list[SourceValue]
    decision: Decision | None
    rule_changed: bool  # the rule was edited after the decision
    history: list[Decision]


class OpenRules(BaseModel):
    years: list[int]
    mapped_codes: int
    categories: list[Category]
    items: list[OpenRule]


class PaidExpenditure(BaseModel):
    uf: int
    name: str
    year: int
    published: float | None
    diff_with_intra: float | None
    diff_without_intra: float | None
    status: Literal["with_intra", "without_intra", "both", "no_match", "not_comparable"]


class Title(BaseModel):
    title: str
    years: list[int]


class CodeIssue(BaseModel):
    type: Kind
    code: str
    issue: Literal["no_description", "title_changed"]
    intra: bool
    titles: list[Title]
    units: int
    years: list[int]
    value_brl: float
