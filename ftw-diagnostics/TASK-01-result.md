# Task 01 result

## Status

Blocked before enabling import. The existing diagnostic add-on remains installed
and stopped. Keep it stopped with manual boot and watchdog disabled. The original
installation remains the controller. No add-on version change is needed for this
documentation and test commit. Core stays pinned to v0.186.0-beta.1.

## Source and configuration findings

- Add-on baseline: Heddan76/home-assistant-addons commit
  `a3b36d819d5d1353c84c5085e5b63637f13bccd8`.
- Core tag v0.186.0-beta.1 resolves to
  `4d0588e691d7175b09de1bb1e6ba43a26016495d`. The fork's diagnostic build
  commit `bdede2c420e95eaec2a559cb787f0a2b7f1c2e5c` adds only
  `.github/workflows/ctek-diagnostics-build.yml`.
- Core's current Settings document and revision live in SQLite under
  `config.key = settings/config_v1`. The YAML can be a locator, legacy seed or
  part of legacy migration. Core can load the adjacent database without YAML.
  The Settings document includes the typed drivers and loadpoints. Legacy
  credentials and other runtime settings also use separate SQLite keys.
  The `devices` table tracks hardware identity. See
  [Settings storage](https://github.com/srcfl/ftw/blob/4d0588e691d7175b09de1bb1e6ba43a26016495d/go/internal/config/storage.go)
  and [state schema](https://github.com/srcfl/ftw/blob/4d0588e691d7175b09de1bb1e6ba43a26016495d/go/internal/state/store.go).
- Treat the cold backup's SQLite database and its WAL as a matched set. Rebuild
  SHM in private writable scratch. Use the SQLite backup API there and check
  integrity and the effective Settings revision after export. An integrity pass
  alone does not establish that the copied database includes the latest settings.
  No recovery snapshot was selected as a substitute for the live database.
- FTW portable backup already takes a consistent SQLite copy and excludes
  `cloud.key`. The archive collector also takes other persistent files, and
  the restore workflow is for whole-installation recovery. It does not provide
  a settings-only identity boundary for this clone.
  [Backup implementation](https://github.com/srcfl/ftw/blob/4d0588e691d7175b09de1bb1e6ba43a26016495d/go/internal/backup/archive.go).

## Identity blocker

Core opens the site identity at boot, taking the key path from
`nova.key_path` when configured. App enrollment opens that identity and loads
`applink.json` even with the app uplink disabled. Cloud initializes separately
with database-backed link, grant and roster state. An existing grant requires
the matching cloud key, but a pending pairing code or an eligible roster can
request a new link. Nova federation uses its configured gateway, organization
and site IDs. Web push generates a key and reads subscriptions from SQLite.
Fleet statistics follow Cloud consent. These are separate paths through the
same installation data.
[Core startup](https://github.com/srcfl/ftw/blob/4d0588e691d7175b09de1bb1e6ba43a26016495d/go/cmd/ftw/main.go)
[App link](https://github.com/srcfl/ftw/blob/4d0588e691d7175b09de1bb1e6ba43a26016495d/go/cmd/ftw/app_link.go)
[Cloud link](https://github.com/srcfl/ftw/blob/4d0588e691d7175b09de1bb1e6ba43a26016495d/go/internal/cloudlink/link.go).

A raw restore is unsafe, and omitting key files alone leaves stored settings,
pairing state and enrollment paths. The current host-networked add-on has no
verified network boundary, and this review did not establish a tested
settings-only projection that retains all required device credentials and
local driver behavior while excluding those identities. Custom Lua in
`config/drivers/` and managed Lua in `data/driver-repository/` also need
review. Managed installs have database metadata, so copying the directory
alone is insufficient to establish completeness. App pairing, Cloud and
agents, Nova, web push, and cloud-backed devices are unvalidated for this
diagnostic clone.

## Operator handoff

Keep the existing backup in its private location. Leave
`addon_configs/local_ftw-diagnostics` free of staged backup files. There is
no supported extraction, transfer, update or rebuild procedure for this
blocked build. If diagnostic staging was prepared separately, remove those
copies from the diagnostic add-on's config share and any transfer scratch,
retaining the original cold backup. Keep the current add-on stopped. If the
original was stopped separately, confirm the diagnostic add-on is stopped
before restarting the original and restoring its prior boot and watchdog
settings.

Resume with an offline settings-only projection and exact-version Core
validation. Verify device, loadpoint, credential and driver coverage using
synthetic fixtures, and demonstrate that Cloud, app enrollment, Nova and web
push stay isolated while the local dependencies needed for CTEK work.
Then test atomic publication, invalid inputs, interruption and repeat boots
in an isolated add-on build before writing an operational runbook.
Before any diagnostic Core start, stop the original and disable its watchdog
and automatic startup. Never run both controllers.

## Verification

- Ran `python ftw-diagnostics/tests/check_wal.py` with Python 3.11 and
  synthetic SQLite data. A committed WAL-only row survived the SQLite
  backup. A copy with the WAL omitted passed integrity checking while losing
  the row. The first run exposed a Windows test cleanup issue from open
  connections. Explicitly closing them fixed it and the full rerun passed.
- Compared the exact upstream tag with the fork build commit using
  `git diff --stat HEAD FETCH_HEAD` and `git diff --check HEAD FETCH_HEAD`.
- The add-on build and runtime import tests remain pending. Docker and a
  usable local Linux environment were unavailable. No Home Assistant
  deployment, Core startup, household-data access or physical validation
  was performed.
