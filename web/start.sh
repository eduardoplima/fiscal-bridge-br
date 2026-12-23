#!/usr/bin/env bash
# Start the API and the site, both reachable only from this computer. Ctrl+C stops the two.
set -euo pipefail
cd "$(dirname "$0")"
export NEXT_TELEMETRY_DISABLED=1

for port in 8020 3020; do
  if lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "Port $port is already in use; is the app already running?" >&2
    exit 1
  fi
done

(cd backend && uv sync --quiet)
(cd frontend && pnpm install --frozen-lockfile --silent && pnpm --silent build)

trap 'kill $(jobs -p) 2>/dev/null || true' EXIT
trap 'exit 0' INT TERM
(cd backend && exec uv run uvicorn app.main:app --host 127.0.0.1 --port 8020) &
(cd frontend && exec node_modules/.bin/next start -H 127.0.0.1 -p 3020) &
echo "Open http://127.0.0.1:3020"
while kill -0 %1 2>/dev/null && kill -0 %2 2>/dev/null; do sleep 1; done
echo "One of the two processes stopped." >&2
exit 1
