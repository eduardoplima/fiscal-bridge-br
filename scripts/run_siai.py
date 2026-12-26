"""Run one read-only SQL file on the TCE/RN database and save each result set as CSV. Never prints credentials.

Usage: uv run --no-project --with pyodbc python scripts/run_siai.py FILE.sql
Writes FILE_1.csv, FILE_2.csv... beside the SQL file, which must be in data/raw/tce (ignored by Git). Needs the VPN and .env.
"""
import csv
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TCE = ROOT / "data" / "raw" / "tce"


def read_env(path):
    pairs = (l.split("=", 1) for l in path.read_text().splitlines() if "=" in l and not l.lstrip().startswith("#"))
    return {k.replace("export ", "").strip(): v.strip().strip("\"'") for k, v in pairs}


def main(sql):
    import pyodbc
    if sql.resolve().parent != TCE:
        sys.exit("the SQL file must be in data/raw/tce, so that its results stay out of Git")
    env = read_env(ROOT / ".env")
    quote = lambda v: "{" + v.replace("}", "}}") + "}"
    start = time.time()
    try:
        cn = pyodbc.connect("DRIVER={ODBC Driver 18 for SQL Server};SERVER=%s,%s;DATABASE=BdSIAI;UID=%s;PWD=%s;Encrypt=yes;"
                            "TrustServerCertificate=yes;ApplicationIntent=ReadOnly" % (
                                env["SQL_SERVER_HOST"], env.get("SQL_SERVER_PORT") or 1433, quote(env["SQL_SERVER_USER"]),
                                quote(env["SQL_SERVER_PASS"])), timeout=15, autocommit=True)
        cn.timeout = 540
        cur, n = cn.cursor(), 0
        cur.execute(sql.read_text(encoding="utf-8"))
        while True:
            if cur.description:
                n, rows = n + 1, cur.fetchall()
                with open(TCE / f"{sql.stem}_{n}.csv", "w", newline="", encoding="utf-8") as f:
                    w = csv.writer(f)
                    w.writerow([c[0] for c in cur.description])
                    w.writerows(rows)
                print(f"result {n}: {len(rows)} rows, {time.time() - start:.0f}s", flush=True)
            if not cur.nextset():
                break
    except pyodbc.Error as e:
        message = str(e)
        for k in ("SQL_SERVER_PASS", "SQL_SERVER_USER", "SQL_SERVER_HOST"):
            if env.get(k):
                message = message.replace(env[k], f"<{k}>")
        sys.exit(f"{type(e).__name__}: {message}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
