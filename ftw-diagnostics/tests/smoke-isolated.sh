#!/usr/bin/env bash
# Synthetic data only. This container never joins the host or HA network.
set -euo pipefail

here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
scratch=$(mktemp -d)
container=
cleanup() {
  if [[ -n "$container" ]]; then
    docker logs "$container" >&2 || true
    docker rm -fv "$container" >/dev/null || true
  fi
  rm -r -- "$scratch"
}
trap cleanup EXIT

# This derived image is local to the job and is never published.
docker build -t ftw-diagnostic-lab-seeded -f - "$here/fixtures" <<'DOCKERFILE'
FROM ftw-diagnostic-lab
COPY --chown=100:101 --chmod=0600 minimal-synthetic.yaml /data/config.yaml
DOCKERFILE
container=$(docker create --network none ftw-diagnostic-lab-seeded)
test "$(docker inspect --format '{{.HostConfig.NetworkMode}}' "$container")" = none

wait_for_core() {
  local health
  for ((attempt=0; attempt<90; attempt++)); do
    test "$(docker inspect --format '{{.State.Running}}' "$container")" = true || return 1
    if health=$(docker exec "$container" wget -q -T 2 -O - http://127.0.0.1:18099/api/health) &&
      jq -e '.storage.state == "ok"' <<<"$health" >/dev/null; then
      return 0
    fi
    sleep 1
  done
  return 1
}

for boot in first restart; do
  docker start "$container" >/dev/null
  wait_for_core
  docker stop "$container" >/dev/null
  mkdir "$scratch/$boot"
  docker cp "$container:/data/." "$scratch/$boot/"
done
docker logs "$container" 2>&1 | grep -F 'app link disabled' >"$scratch/app-disabled.log"
test "$(wc -l <"$scratch/app-disabled.log")" -eq 2

python3 - "$scratch" <<'PY'
import json
from pathlib import Path
import sqlite3
import sys
from contextlib import closing

root = Path(sys.argv[1])
for boot in ("first", "restart"):
    data = root / boot
    assert not (data / "cloud.key").exists(), "unexpected Cloud key"
    with closing(sqlite3.connect(data / "state.db")) as db:
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert db.execute("SELECT count(*) FROM push_subscriptions").fetchone() == (0,)
        assert db.execute("SELECT count(*) FROM nova_ders").fetchone() == (0,)
        assert db.execute(
            "SELECT count(*) FROM config WHERE key IN ('cloud/link_v1','cloud/grant_v1','cloud/roster_v1')"
        ).fetchone() == (0,)
        raw, = db.execute("SELECT value FROM config WHERE key='settings/config_v1'").fetchone()
        cfg = json.loads(raw)["document"]["config"]
        assert cfg["setup"]["measurement_only"] is True
        assert cfg["app_link"].get("enabled", False) is False
        assert cfg["nova"].get("enabled", False) is False
        assert {lp["driver_name"] for lp in cfg["loadpoints"]} == {"ci-ctek:1", "ci-ctek:2"}
PY
