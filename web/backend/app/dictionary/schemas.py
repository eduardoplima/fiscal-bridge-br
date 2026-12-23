from __future__ import annotations

from pydantic import BaseModel


class Field(BaseModel):
    name: str
    type: str
    description: str
    source: str
    empty: int
    distinct_values: int
    examples: str


class Table(BaseModel):
    name: str
    path: str
    rows: int
    fields: list[Field]


class Title(BaseModel):
    title: str
    years: list[int]


class OfficialCode(BaseModel):
    type: str
    code: str
    titles: list[Title]  # oldest first; more than one when the title changed


class CodeSearch(BaseModel):
    total: int
    items: list[OfficialCode]


class Category(BaseModel):
    gfs: str
    name: str
    primary: bool
    source: str
    codes: int
    value_brl: float
