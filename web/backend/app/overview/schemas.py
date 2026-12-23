from __future__ import annotations

from pydantic import BaseModel


class Dataset(BaseModel):
    key: str
    label: str
    rows: int


class CoverageCell(BaseModel):
    dataset: str
    uf: int
    year: int
    rows: int
    months: int | None  # only for the monthly matrices


class Unit(BaseModel):
    uf: int
    name: str


class ClassYear(BaseModel):
    account_class: int
    year: int
    rows: int


class Unbalanced(BaseModel):
    uf: int
    name: str
    year: int
    classes: str
    debits: float
    difference: float


class CategoryValue(BaseModel):
    type: str
    gfs: str
    name: str
    primary: bool
    codes: int
    value_brl: float
    open_value_brl: float  # part under a rule that still has an alternative


class StateContext(BaseModel):
    uf: int
    name: str
    year: int
    gdp_brl_million: float | None
    population: int | None
    gross_debt_brl: float | None
    net_debt_brl: float | None
    net_current_revenue_brl: float | None


class Overview(BaseModel):
    years: list[int]
    scope: list[int]
    raw_files: int
    raw_files_all: int
    msc_rows: int
    last_retrieved_at: str
    units: list[Unit]
    datasets: list[Dataset]
    coverage: list[CoverageCell]
    rows_by_class: list[ClassYear]
    double_entry_checked: int
    unbalanced: list[Unbalanced]
    mapping_years: list[int]
    categories: list[CategoryValue]
    context: list[StateContext]
