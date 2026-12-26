"""Download a file into data/raw with its origin. Does nothing if the file is already there."""
import datetime
import hashlib
import json
import pathlib
import urllib.request

RAW = pathlib.Path(__file__).resolve().parent.parent / "data" / "raw"


def download(url, target):
    """Save url at data/raw/target, with a .source.json beside it. Return the path."""
    path = RAW / target
    record = path.with_name(path.name + ".source.json")
    if path.exists() and record.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    digest, size = hashlib.sha256(), 0
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research data collection)"})
    with urllib.request.urlopen(request, timeout=60) as response, part.open("wb") as out:
        expected = response.headers.get("Content-Length")
        modified = response.headers.get("Last-Modified")
        while block := response.read(1 << 20):
            out.write(block)
            digest.update(block)
            size += len(block)
    if expected and int(expected) != size:
        raise OSError(f"{url}: {size} bytes of {expected}")
    part.replace(path)
    record.write_text(json.dumps({
        "url": url, "retrieved_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "last_modified": modified, "bytes": size, "sha256": digest.hexdigest()}, indent=1) + "\n")
    return path
