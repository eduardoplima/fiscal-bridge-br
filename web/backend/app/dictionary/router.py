from __future__ import annotations

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query

from app.config import Settings, get_settings
from app.dictionary import schemas, service

router = APIRouter(prefix="/api/v1/dictionary", tags=["dictionary"])
Config = Annotated[Settings, Depends(get_settings)]


@router.get("/tables", response_model=list[schemas.Table])
def list_tables(settings: Config) -> list[schemas.Table]:
    return service.tables(settings)


@router.get("/codes", response_model=schemas.CodeSearch)
def search_codes(
    settings: Config,
    kind: Literal["", "account", "revenue", "expenditure"] = "",
    q: Annotated[str, Query(max_length=100)] = "",
    changed: bool = False,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> schemas.CodeSearch:
    return service.codes(settings, kind, q, changed, limit, offset)


@router.get("/categories", response_model=list[schemas.Category])
def list_categories(settings: Config) -> list[schemas.Category]:
    return service.categories(settings)
