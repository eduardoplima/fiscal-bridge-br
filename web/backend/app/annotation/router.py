from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.annotation import schemas, service
from app.config import Settings, get_settings

router = APIRouter(prefix="/api/v1/annotation", tags=["annotation"])
Config = Annotated[Settings, Depends(get_settings)]


@router.get("/scheme", response_model=schemas.Scheme)
def get_scheme(settings: Config) -> schemas.Scheme:
    return service.scheme(settings)


@router.get("/items", response_model=schemas.Queue)
def list_items(settings: Config) -> schemas.Queue:
    return service.queue(settings)


@router.get("/items/{number}", response_model=schemas.Item)
def get_item(settings: Config, number: int) -> schemas.Item:
    try:
        return service.item(settings, number)
    except service.UnknownItem:
        raise HTTPException(status_code=404, detail="no item with this number") from None


@router.post("/items/{number}", response_model=schemas.Item, status_code=201)
def annotate_item(settings: Config, number: int, body: schemas.LabelIn) -> schemas.Item:
    try:
        return service.annotate(settings, number, body)
    except service.UnknownItem:
        raise HTTPException(status_code=404, detail="no item with this number") from None
    except service.InvalidLabel as e:
        raise HTTPException(status_code=422, detail=str(e)) from None
