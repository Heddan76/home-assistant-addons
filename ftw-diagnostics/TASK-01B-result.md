# Task 01B result

## Status

Synthetic lab setup only. Physical control remains blocked. The add-on
entrypoint, version and Core control logic are unchanged. The lab builds
v0.186.0-beta.1 from upstream commit
`4d0588e691d7175b09de1bb1e6ba43a26016495d`. The add-on baseline for this
work is `4144cd1`. No original database, YAML, identity or credentials are
used.

## What runs in the lab

The [synthetic seed](tests/fixtures/minimal-synthetic.yaml) is a first-boot
Core configuration with measurement-only mode, a synthetic fuse envelope,
the OCPP 1.6J listener on loopback and two separately addressed loadpoints.
It intentionally has no physical meter. Its example electrical values
are fixture data.

The [Linux workflow](../.github/workflows/ctek-diagnostic-lab.yml) runs the
pinned Core's OCPP, Cloud, enrollment, web push and Nova suites, plus focused
dispatch and fuse tests. The connector suite interleaves transactions on
outlets 1 and 2, checks their separate meter readings and verifies
connector-specific profiles. The meter freshness suite exercises stale and
frozen meter data and phase current recovery. The control suite covers
phase headroom and the joint EV and battery budget. These tests exercise
simulated handlers and control state. They give no evidence that a CTEK
applies a profile it accepts.

The image smoke test boots and restarts the actual add-on image with a
fresh database in Docker's loopback-only network. It verifies storage
health, persisted measurement-only mode, app transport off, both outlet
bindings, and the absence of a Cloud key, link, grant, roster, push
subscriptions and registered Nova DERs. The network boundary blocks
outbound delivery independently of application configuration. Core may
generate fresh local site and VAPID keys. Their existence is separate
from enrollment, push delivery or federation. Fleet reporting follows
Cloud consent in this tag. The legacy fleet enabled field does not
provide a separate opt-out. The smoke test does not exercise simultaneous
wire-level OCPP traffic and meter loss.

## Manual-entry checklist for a future approved commissioning

Gather these values privately. Start with a fresh diagnostic installation
and manual local FTW setup through Home Assistant ingress. Choose
measurement-only when configuring the connection and leave it enabled
for the initial review. Keep OCPP disabled through that review. The first
YAML seed can initialize Core Settings, which are stored in SQLite
thereafter. Use local Settings for subsequent changes.

1. Choose the supported bundled Ferroamp EnergyHub driver and designate it
   as the sole grid-boundary site meter. Verify the local MQTT endpoint,
   port, authentication and complete phase telemetry against vendor
   configuration. Verify fresh signed net grid power and L1–L3 current
   during normal changes. An EV-only setup does not establish a safe
   margin for this site.
2. Record the verified shared main protection, number of active phases,
   nominal voltage per phase and the site's existing protection margin.
   Identify feeder, branch, outlet and phase limits as well. Core's
   `fuse.max_amps` is a common per-phase limit. It does not model
   independent branch ratings or substitute for hardware protection.
   Keep the installed protections and verified limits in effect.
3. Identify how other loads, PV and batteries operate with the original
   controller stopped. Verify the meter captures their net effect and
   establish how each device is controlled independently. Do not rely on
   battery discharge or PV production to create headroom. The Ferroamp
   driver can also represent a battery, so selecting it as a meter
   does not itself establish read-only behavior. Review bundled driver
   behavior, device permissions and the effective battery configuration
   before connecting physical equipment.
4. For OCPP, record the station's protocol, exact charge-point ID,
   endpoint path, listening interface and port, supported TLS mode and
   credential format. Plan local access limited to the intended station.
   Enter fresh, distinct OCPP credentials locally. Ensure ports and
   ingress are clear with the original stopped. An OCPP bind setting
   filters the handshake's destination address and does not create an
   outbound network boundary.
5. Define exactly two loadpoints under Settings → Chargers, using
   `<charge-point-id>:1` and `<charge-point-id>:2`. Connector 0 is
   station-level. Keep phase mappings and outlet ratings within the
   manufacturer and installation limits. Before live use, compare
   requested, accepted and measured values on both outlets separately.
6. Keep app transport and Nova disabled and skip phone pairing, agent
   invites, Cloud consent and web push subscriptions. No OAuth, Cloud
   credentials, original state or identity files go into this install.
   These settings alone do not establish persistent isolation with HA
   host networking.

## HA update, verification and rollback

1. **Current stop point.** The current add-on stays stopped, with manual
   startup and watchdog off. There is no runtime update in this stage,
   so Supervisor has no new version to install or rebuild for Task 01B.
   The CI image and seed are for the isolated lab only.
2. **When a runtime build is approved.** Take a private backup of the
   original and record its current OCPP endpoint, Start on boot and
   Watchdog settings. Obtain the diagnostic fork's
   `ctek-diagnostics-packages` artifact for the approved source commit.
   Extract it into `packages/` beside the diagnostic Dockerfile and
   verify each archive against its supplied checksum. Replace only the
   local add-on source at `/addons/ftw-diagnostics` with the approved
   version. Reload the local app store, open **FTW Diagnostics** and use
   **Update** once the approved version appears. Keep diagnostics
   stopped through build and confirm its version, manual boot and
   disabled watchdog. Use empty diagnostic state for the first approved
   start. Keep the original data and backups out of both the diagnostic
   build context and its config share.
3. **Before an approved validation start.** Establish the required
   network boundary for the diagnostic controller and verify denied
   public egress along with access to only the approved local endpoints.
   Stop the original and disable Start on boot and Watchdog. Confirm
   the original process is stopped and the station cannot connect to
   it. Leave live OCPP disabled until the separate site safety review
   and operator approval. In ingress, verify exact version, fresh local
   setup, measurement-only mode and current meter and phase readings.
   Monitor loss-of-meter behavior in the synthetic harness, never by
   interrupting a live installation as part of this task.
4. **Rollback.** Stop diagnostics and verify its process is stopped.
   Leave its Start on boot and Watchdog disabled. If changed in a later
   approved test, restore the station's original endpoint and
   authentication locally. Start only the original. Verify fresh meter
   readings, the original charge-point connection and original
   protections, then restore its previous Start on boot and Watchdog
   settings. Preserve the private backup and original data.

## Verified results

- [GitHub Actions run 48597574665](https://github.com/Heddan76/home-assistant-addons/actions/runs/48597574665)
  passed for add-on commit `1f41276d8d20058fd060af48c51d11ee8eb3555c`.
  It passed the exact-version Go suites, shellcheck, the Linux amd64
  add-on image build, and the isolated container's first start and restart.
- [The initial run](https://github.com/Heddan76/home-assistant-addons/actions/runs/48596536594)
  passed the Go suites and image build, then Core could not read the
  copied fixture at startup. The rerun gave the seed the runtime UID/GID
  and mode 0600 in a CI-only derived image.
- The existing local Python WAL regression test and Git whitespace checks
  passed. The native container check covered amd64. No aarch64 build,
  Home Assistant installation, device connection or physical test ran.

## Open gates

The lab network boundary cannot be assumed on HA's host network. Prefer
a verified network policy that blocks external endpoints and admits
only required local peers. If HA cannot enforce a per-controller
boundary, propose a diagnostic-only Core switch before implementing it.
The proposed scope would gate Cloud initialization and its enrollment
and grant routes, Nova federation, web push initialization and
subscription routes, and both forms of fleet reporting. It would leave
LAN/HA access, local measurement, OCPP and protection logic alone.
Acceptance should include fresh boot and restart, failed pairing or
grant attempts, no external traffic from the gated paths, and unchanged
ordinary startup with the switch unset. Other dependencies and custom
drivers would still require an egress boundary and review.

Physical coordination is unverified. In particular, a valid shared
phase budget under loss of Ferroamp frames and changing household loads,
battery and PV has not been demonstrated at the actual site. The
workflow and this runbook are not authorization for physical operation.
