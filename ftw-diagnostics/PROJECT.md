# FTW CTEK diagnostics project

Goal: diagnose why CTEK CC2 dual-outlet charging fails with FTW OCPP despite accepted charging profiles. Preserve upstream behavior until evidence identifies a defect.

Repositories: Heddan76/ftw and Heddan76/home-assistant-addons, both branch ctek-diagnostics. Upstream core baseline v0.186.0-beta.1. Keep upstream default branches clean. Work in small tested commits.

## Stages
1. Baseline core build and separate local HA add-on: completed; installed but not started.
2. Configuration preparation: Task 01 import blocked. Task 01B provides an isolated synthetic lab. Physical operation is blocked pending isolation and coordination verification.
3. Verify baseline against original installation.
4. Add narrowly scoped OCPP diagnostics: raw sanitized request/response, GetCompositeSchedule, controlled profile clearing and RemoteStartTransaction investigation. Do not change normal control without evidence and approval.
5. Document findings and propose upstream fix if warranted.

## Evidence
CTEK reports connectors 0, 1, 2; 0 is station, not an outlet. Aggregate entry removed. Connector 1 alternates Preparing and Available, with accepted TxDefaultProfile limits including 15.94 A. Fuse clamp sometimes returns zero. Reboot, 10 s MeterValues interval, unplugging other EV, removing aggregate entry, raising charger maximum and trying another car did not resolve failure. Exact root cause remains unverified. Upstream PR srcfl/ftw#2223 is merged.

## Safety and collaboration
Never run both controllers simultaneously. Preserve original installation and fuse protections. No real credentials, household data, private logs, databases or backup files in public repositories. Use synthetic fixtures. Do not deploy or operate equipment from Codex. Record tests, assumptions, blockers and configuration changes separately from source changes. Review upstream changes before proposing a PR. Update task status and handoff notes after each stage. Only implement current stage.

## Stage 2 handoff

The import remains blocked at the identity isolation check. The
[Task 01 result](TASK-01-result.md) records the exact-version source review,
synthetic WAL check and conditions for resuming. Stage 3 remains pending.

Task 01B replaces the import approach for diagnostics. See the
[synthetic setup and handoff](TASK-01B-result.md). The existing add-on stays
stopped. Stage 3 remains pending.

The [read-only HA host review](HA-HOST-VERIFICATION.md) confirmed host
networking and identified independent control paths. Effective network
isolation and electrical coordination remain unverified.

The [offline CTEK coexistence follow-up](CTEK-COEXISTENCE.md) documents
the exact outlet profiles, a synthetic 35 A phase-ceiling model and the
remaining host policy and firmware evidence.
