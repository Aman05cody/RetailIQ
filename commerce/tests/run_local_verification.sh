#!/bin/sh
# Linux only: ephemeral PostgreSQL from pgserver, no existing databases touched.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
cd "$ROOT"
TEMP=$(mktemp -d)
BIN=$(python -c 'import pgserver,pathlib;print(pathlib.Path(pgserver.__file__).parent/"pginstall/bin")')
"$BIN/initdb" -D "$TEMP/pg" --no-locale --encoding=UTF8 --auth=trust >/dev/null
"$BIN/postgres" -D "$TEMP/pg" -h 127.0.0.1 -p 55432 -k '' >"$TEMP/pg.log" 2>&1 & PG=$!
trap 'kill ${API:-} ${WEB:-} $PG 2>/dev/null || true; wait || true; rm -rf "$TEMP"' EXIT
sleep 2
export DATABASE_URL="postgresql+psycopg://$(id -un)@127.0.0.1:55432/postgres"
TEST_DATABASE_URL="$DATABASE_URL" CONFIRM_DISPOSABLE_TEST_DB=yes python -m pytest commerce/tests/test_api.py -v > commerce/reports/api_postgres_tests.txt 2>&1
export DEMO_ADMIN_EMAIL="admin@demo.test"
export DEMO_ADMIN_PASSWORD=$(python -c 'import secrets;print(secrets.token_urlsafe(24))')
(cd commerce/api && python -m alembic upgrade head && python seed.py) > commerce/reports/migration_seed.txt 2>&1
(cd commerce/store && NEXT_TELEMETRY_DISABLED=1 npm run build) > commerce/reports/frontend_build.txt 2>&1
(cd commerce/api && exec uvicorn main:app --host 127.0.0.1 --port 8000) >"$TEMP/api.log" 2>&1 & API=$!
python -m http.server 3000 --bind 127.0.0.1 --directory commerce/store/out >"$TEMP/web.log" 2>&1 & WEB=$!
sleep 3
NETWORK_TEST=1 CHROMIUM_PATH="${CHROMIUM_PATH:?Specify Chromium binary}" python commerce/tests/browser_smoke.py > commerce/reports/browser_smoke_network.txt 2>&1
kill "$API"; wait "$API" || true
(cd commerce/api && exec uvicorn main:app --host 127.0.0.1 --port 8000) >"$TEMP/api-restart.log" 2>&1 & API=$!
python - <<'PY'
import httpx,time
for i in range(30):
    try:
        if httpx.get('http://127.0.0.1:8000/health',trust_env=False,timeout=2).is_success:break
    except Exception:pass
    time.sleep(1)
else:raise RuntimeError('Restart readiness timeout')
PY
python - <<'PY' > commerce/reports/restart_persistence.json.tmp
import os,httpx,json
with httpx.Client(base_url="http://127.0.0.1:8000",trust_env=False) as c:
    r=c.post("/auth/login",json={"email":os.environ["DEMO_ADMIN_EMAIL"],"password":os.environ["DEMO_ADMIN_PASSWORD"]});r.raise_for_status()
    h={"Authorization":"Bearer "+r.json()["token"]}
    cat=c.get("/products");cat.raise_for_status()
    order=c.get("/admin/orders",headers=h);order.raise_for_status()
    met=c.get("/admin/metrics",headers=h);met.raise_for_status()
    assert cat.json()["total"]==12 and len(order.json())==1 and order.json()[0]["status"]=="confirmed" and met.json()["booked_cents"]==899900
    print(json.dumps({"status":"PASS","catalog_total":cat.json()["total"],"orders":len(order.json()),"confirmed_order":order.json()[0]["status"],"booked_cents":met.json()["booked_cents"],"scope":"local backend restart, PostgreSQL retained; not managed hosting"},indent=2))
PY

mv commerce/reports/restart_persistence.json.tmp commerce/reports/restart_persistence.json
