from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Paths can be changed with FISCAL_* variables, so that tests never write to the real files."""

    model_config = SettingsConfigDict(env_prefix="FISCAL_", extra="ignore")

    data_dir: Path = ROOT / "data"
    codebook_dir: Path = ROOT / "codebook"
    decisions_file: Path = ROOT / "codebook" / "decisions.csv"
    annotation_items_file: Path = ROOT / "data" / "raw" / "tce" / "annotation2024_items.csv"
    annotation_labels_file: Path = ROOT / "data" / "raw" / "tce" / "annotation2024_labels.csv"
    annotator: str = "Eduardo"
    cors_origins: str = "http://127.0.0.1:3020,http://localhost:3020"


@lru_cache
def get_settings() -> Settings:
    return Settings()
