# Host isolation and Ferroamp–CTEK coexistence

Read-only follow-up on 2026-12-10 to the
[HA host review](HA-HOST-VERIFICATION.md). No add-on, test container,
charger command, MQTT publication or configuration change was made.
Supervisor again reported the diagnostic add-on stopped and the
original running. The calculations below use a **synthetic 35 A
per-phase ceiling** requested for this diagnostic. They do not set a
device or prescribe a charging current.

## Network finding

The installed add-on was previously observed with `host_network: true`,
which also remains in the source manifest. Docker documents that this
mode shares the host networking namespace and does not allocate the
container a separate IP address. This confirms there is **no dedicated
container network boundary** in the installed configuration. A router
rule keyed to the HA IP alone therefore cannot distinguish this add-on
from other host-network traffic. Ingress and the OCPP bind setting
provide no public-egress rule.
[Docker host networking](https://docs.docker.com/engine/network/drivers/host/).

Whether an additional effective host policy restricts this process is
unverified. Supervisor exposes installation state, not the HAOS packet
filter or upstream ACL. This follow-up found no new evidence from those
enforcement points. The existing loopback-only CI run proves its own
network boundary. Further offline verification requires a read-only
export of the effective host policy and upstream ACL, with the
diagnostic process match, IPv4/IPv6 behavior and approved local
destinations visible. Rule placement needs to account for DNS and any
MQTT relay. Keep exports private and share only the verification result.

## OCPP and external balancing

The operator reports that CTEK consumes available-current information
from Ferroamp through ExtAPI independently of FTW. Ferroamp documents
the available-current integration as well as a separate integration
where EnergyHub itself acts as OCPP central system. Its migration
instructions switch off the older available-current integration when
moving **to EnergyHub-managed OCPP**. They do not document firmware
arbitration when the external-current feed is retained alongside an
independent OCPP backend. CTEK also documents internal load balancing
between CC2 outlets. The internal outlet balance and the site-level
Ferroamp feed are distinct.
[Ferroamp integration overview](https://ferroamp.com/en/installer/)
[Ferroamp OCPP instructions](https://ferroamp.com/kundservice/elbilsladdning/)
[CTEK CC2 dual-outlet product sheet](https://www.ctek.com/storage/76E7F2F96B3153FF83B657BFC01B9C2ED1DBB01243714A44DF301B8E2284A3BB/00000000000000000000000000018061/pdf/media/eaa9ed1645094d36839283a88e2d3f82/CHARGESTORM_CONNECTED_910_17063-productsheet-low-UK-EN.pdf).

Exact FTW Core v0.186.0-beta.1 sends OCPP 1.6 `SetChargingProfile`
requests with relative, ampere-based `TxDefaultProfile` schedules.
Connector 1 uses profile ID 2 and connector 2 uses profile ID 3,
both at stack level 1. The aggregate target uses connector 0 and
stack level 0. No connector-0 fallback occurs after an explicitly
addressed outlet refuses a limit. The earlier Linux suite passed
its wire test with a simulated charger for those target IDs and
stack levels. An accepted request confirms the reply from the
charge point. Actual firmware precedence and physical current
remain separate evidence.
[Core profile sender](https://github.com/srcfl/ftw/blob/4d0588e691d7175b09de1bb1e6ba43a26016495d/go/internal/ocpp/control.go#L427)
[Core outlet tests](https://github.com/srcfl/ftw/blob/4d0588e691d7175b09de1bb1e6ba43a26016495d/go/internal/ocpp/connectors_test.go#L356)
[Passing Linux run](https://github.com/Heddan76/home-assistant-addons/actions/runs/48597574665).

## Reproducible offline check

Ran `python ftw-diagnostics/tests/check_coexistence_model.py -v`.
Three synthetic examples passed. The model tests the hypothesis that
each outlet takes the lower of its OCPP offer and an external cap,
including a zero offer. It also shows that independent 16 A and 10 A
three-phase offers can result in one phase reaching 42 A in a synthetic
35 A site when combined with other demand. Finally, a synthetic limiting
phase with only 5 A free cannot admit a car requiring 6 A on every
active phase. These examples demonstrate how to evaluate the evidence.
They do not establish that CC2 implements the hypothesis or that its
external feed gives each outlet its own budget.

## Evidence still needed

Obtain the CC2 firmware version and read-only state for its OCPP
endpoint, active available-current integration, last update and
phase mode. For the particular firmware, establish whether a
lower external limit survives a higher OCPP offer, a lower OCPP
offer survives a higher external limit, and how the shared budget
and a stale external feed affect both outlets. Historical evidence
can be reviewed offline if it includes time-aligned external
availability, profile request and reply, and independent measured
phase and outlet currents. A composite schedule, if already available,
helps identify OCPP scheduling but must be compared with measured
current. No aligned firmware evidence is available in this review.
Keep the existing load-balancing settings intact and diagnostics
stopped. Physical commissioning remains blocked.
