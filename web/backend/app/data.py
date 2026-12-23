"""Read-only access to the files of the repository. Nothing here writes."""

from __future__ import annotations

import csv
from functools import lru_cache
from pathlib import Path
from typing import Any

import duckdb

SCOPE = (2023, 2024, 2025)  # pilot and paper, docs/decisions.md
YEARS = (2021, 2022, *SCOPE)


def read_csv(path: Path) -> list[dict[str, str]]:
    """Rows as text: codes keep their digits, and an empty cell stays an empty string."""
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def number(text: str) -> float | None:
    return float(text) if text else None


def query(sql: str, pattern: Path, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Run SQL over the Parquet files of a pattern, named "{files}" in the text. Cached until a file changes."""
    files = sorted(Path(pattern.anchor).glob(str(pattern.relative_to(pattern.anchor))))
    if not files:
        return []
    stamp = max(f.stat().st_mtime_ns for f in files)
    return _query(sql, tuple(map(str, files)), stamp, tuple(sorted((params or {}).items())))


@lru_cache(maxsize=128)
def _query(sql: str, files: tuple[str, ...], stamp: int, params: tuple[tuple[str, Any], ...]) -> list[dict[str, Any]]:
    names = ", ".join("'" + f.replace("'", "''") + "'" for f in files)
    with duckdb.connect() as con:
        cursor = con.execute(sql.replace("{files}", f"read_parquet([{names}], union_by_name = true)"), dict(params))
        columns = [c[0] for c in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
