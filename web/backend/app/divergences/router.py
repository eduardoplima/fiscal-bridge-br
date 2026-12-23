from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.config import Settings, get_settings
from app.divergences import schemas, service

router = APIRouter(prefix="/api/v1/divergences", tags=["divergences"])
Config = Annotated[Settings, Depends(get_settings)]


@router.get("/rules", response_model=schemas.OpenRules)
def list_open_rules(settings: Config) -> schemas.OpenRules:
    return service.open_rules(settings)


@router.post("/decisions", response_model=schemas.Decision, status_code=201)
def record_decision(settings: Config, body: schemas.DecisionIn) -> schemas.Decision:
    if not body.rationale.strip():
        raise HTTPException(status_code=422, detail="rationale is empty")
    try:
        return service.decide(settings, body)
    except service.UnknownRule:
        raise HTTPException(status_code=404, detail="no open rule with this pattern") from None
    except service.UnknownCategory:
        raise HTTPException(status_code=422, detail="category not in the codebook") from None


@router.get("/paid-expenditure", response_model=list[schemas.PaidExpenditure])
def list_paid_expenditure(settings: Config) -> list[schemas.PaidExpenditure]:
    return service.paid_expenditure(settings)


@router.get("/codes", response_model=list[schemas.CodeIssue])
def list_code_issues(settings: Config) -> list[schemas.CodeIssue]:
    return service.code_issues(settings)
