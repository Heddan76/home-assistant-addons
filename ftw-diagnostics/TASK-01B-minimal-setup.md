# Task 01B — Minimal isolated diagnostic setup

Approved alternative to blocked TASK-01-import.md. Read PROJECT.md and TASK-01-result.md first. Core baseline remains v0.186.0-beta.1. Do not restore the original state database or identity files.

Implement a fresh diagnostic installation with only the settings needed to reproduce CTEK OCPP behavior. Prefer supported configuration/setup mechanisms and manual local entry over database surgery. Identify the minimum required local meter (Ferroamp), site fuse and phase limits, OCPP server settings, connector 1 and 2 loadpoints, and any other dependencies required for safe operation. Do not assume a charger-only configuration is safe. Preserve all electrical protections and account for other loads, battery and PV behavior; if safe coordination cannot be demonstrated, restrict testing to synthetic devices or observe-only and document the blocker.

Verify exact-version startup and isolation of Cloud, app enrollment, Nova, web push and fleet reporting. Do not copy or reuse original identity, pairing state or cloud credentials. A fresh identity alone is not proof of isolation. Avoid unnecessary Core changes; if a diagnostic-only isolation switch is required, propose it with exact scope and tests before implementation. Do not disable safety checks. Use synthetic fixtures, no real secrets or household data in GitHub.

Deliver a tested minimal setup, configuration checklist for manual entry, and exact HA update, validation and rollback instructions. Use GitHub Actions Linux/container tests if local Docker is unavailable. Test OCPP with simulated dual connectors and verify meter loss and fuse protections before physical testing. Original must remain untouched; diagnostic add-on remains stopped until operator approval, original stopped and automatic restart disabled. Never run both controllers simultaneously. Do not deploy from Codex.

Commit to ctek-diagnostics, document tests, limitations and blockers in TASK-01B-result.md. Update PROJECT.md stage status. No OCPP control changes in this task. If isolation or safe control cannot be verified, stop before enabling live operation.

## Status

Synthetic lab and manual checklist delivered. Physical operation remains
blocked. See [TASK-01B-result.md](TASK-01B-result.md).
