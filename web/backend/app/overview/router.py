from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.config import Settings, get_settings
from app.data import SCOPE, YEARS
from app.overview import schemas, service

router = APIRouter(prefix="/api/v1/overview", tags=["overview"])


@router.get("", response_model=schemas.Overview)
def get_overview(
    settings: Annotated[Settings, Depends(get_settings)],
    year: Annotated[list[int] | None, Query()] = None,
) -> schemas.Overview:
    years = sorted(set(year or SCOPE))
    if not set(years) <= set(YEARS):
        raise HTTPException(status_code=422, detail="year outside the collected period")
    return service.build(settings, years)
