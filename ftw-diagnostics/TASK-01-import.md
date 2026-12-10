# Task 01 — One-time configuration import

Status: blocked at the identity isolation check. See [TASK-01-result.md](TASK-01-result.md).

Implement and test a safe one-time import into the existing ftw-diagnostics local HA add-on. Review exact core tag v0.186.0-beta.1, not just current upstream. Original runs; diagnostic add-on installed but never started, manual boot, watchdog disabled. Both use host networking. Do not deploy or start either.

HAOS private /data is not accessible from the SSH add-on. Use the diagnostic add-on's own /config mount (addon_configs/local_ftw-diagnostics) as local staging. A readable HA backup contains an inner gzip tar with data/config.yaml, data/state.db, data/state.db-wal, data/state.db-shm, data/state.db.snapshot, data/cloud.key, data/nova.key, data/webpush.key, data/applink.json, data/history.db, data/cache.db, data/forecast-archive.db, data/driver-repository/ and config/drivers/.

## Acceptance criteria
- Preserve configuration, devices, loadpoints and necessary device credentials. Determine authoritative configuration source and verify import completeness.
- Handle SQLite WAL correctly; use consistent snapshot and integrity checks. Never discard WAL blindly. Prefer supported FTW mechanisms where practical.
- Inspect exact-version identity dependencies; avoid duplicate cloud/app/Nova identities or unexpected enrollment. Do not blindly copy keys or assume omitting keys is sufficient. Document safe isolation and any unsupported integrations.
- No history transfer required. Preserve necessary custom/managed drivers or document how they are restored.
- Explicit opt-in; fail closed on missing, invalid or interrupted import. No Core start on failed import. Never overwrite an existing installation automatically. Ensure restart behavior is safe and idempotent.
- Protect staging and imported credentials; no secrets in logs, commits, fixtures or build context. Reject unsafe paths and links.
- No changes to upstream control logic, original installation, or live equipment.
- Increment diagnostic add-on version for HA update while keeping core at v0.186.0-beta.1.
- Automated tests with synthetic data: success including WAL, invalid/missing inputs, existing destination, interruption/retry and repeated startup. Run relevant lint/build checks.
- Document exact local extraction, transfer, update/rebuild, verification, cleanup and rollback steps. Original must be stopped and its automatic restart disabled before diagnostic Core starts. Never run both.

## Delivery
Commit and push to Heddan76/home-assistant-addons branch ctek-diagnostics. Keep changes scoped to import and tests. Add a task result document with commit references, tests actually run, decisions, limitations, and exact operator instructions. Do not claim physical validation. If identity or database safety cannot be established, stop and document blocker rather than enable unsafe import.
