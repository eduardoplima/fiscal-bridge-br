"""Minimal cached client for the Siconfi open data API (stdlib only).

Spec: https://apidatalake.tesouro.gov.br/docs/siconfi.yaml
The spec sets a limit of one request per second and 5,000 items per page.
Every page is stored with its request URL and retrieval time.
"""
import gzip
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt/"
RAW = Path(__file__).resolve().parent.parent / "data" / "raw" / "siconfi"
MIN_INTERVAL = 1.1  # seconds between requests
_last = 0.0


def _get(url, tries=5):
    global _last
    for attempt in range(tries):
        time.sleep(max(0.0, MIN_INTERVAL - (time.monotonic() - _last)))
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            if attempt == tries - 1:
                raise
        finally:
            _last = time.monotonic()
        time.sleep(5 * 2**attempt)


def cache_path(endpoint, params):
    """Readable cache path: endpoint/year/unit/remaining parameters."""
    p = {k: str(v) for k, v in params.items()}
    year = p.pop("an_referencia", None) or p.pop("an_exercicio", None) or "all"
    unit = p.pop("id_ente", "all")
    rest = "_".join(f"{k}={v}" for k, v in sorted(p.items())) or "default"
    return RAW / endpoint / year / unit / (re.sub(r"[^A-Za-z0-9=._-]+", "-", rest) + ".json.gz")


def fetch_page(endpoint, params):
    """Return one page record: url, retrieved_at, body. Cached on disk."""
    url = BASE + endpoint + "?" + urllib.parse.urlencode(params)
    path = cache_path(endpoint, params)
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return json.load(f)
    record = {
        "url": url,
        "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "body": _get(url),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False)
    tmp.replace(path)
    return record


def fetch_all(endpoint, **params):
    """Return all items, following hasMore with an offset parameter."""
    items, offset = [], 0
    while True:
        page = fetch_page(endpoint, {**params, "offset": offset} if offset else params)
        body = page["body"]
        items += body["items"]
        if not body.get("hasMore"):
            return items
        if not body["items"]:
            raise RuntimeError(f"hasMore on an empty page: {page['url']}")
        offset += len(body["items"])
