# HA host and coordination verification

Read-only review on 2026-12-10. Baseline for this review is add-on commit
`677b109ce2ef9a2a8d34dcdfb21e862c2fb7ddc2`. No diagnostic start, control
commands, firewall changes or deployment were performed. This report
contains only findings needed for commissioning. Site readings,
configuration values, addresses, identifiers and logs stay private.

## Network isolation

**Not verified.** Supervisor reported FTW Diagnostics at 0.186.0-beta.1
stopped both before and after the review. The original controller
remained running at 0.188.1-beta.1. The existing Supervisor CLI output
visible in the HA terminal showed manual boot, watchdog disabled,
`host_network: true`, and ingress enabled. The installed host-network
setting matches the repository manifest. It places Core on the host
network. Ingress controls access to the web UI. The selected OCPP bind
address filters incoming handshakes. Neither provides an outbound
network policy.

The available Supervisor and FTW reads do not show effective HAOS
host-level packet filters or router ACLs. The web terminal showed prior
Supervisor output, but the live shell attempt yielded no readable
host firewall or Docker inspection result. The stopped add-on also
cannot supply process-specific traffic evidence. No external traffic
probe was made from another add-on, since that would test the wrong
process and potentially the wrong network policy. The loopback-only
CI run remains evidence for the lab container only.
[Lab run](https://github.com/Heddan76/home-assistant-addons/actions/runs/48597574665).

For approval, obtain read-only evidence from the HAOS host and the
enforcing firewall or router. Identify the policy that applies to this
process, its default IPv4 and IPv6 egress behavior, and whether local
DNS or MQTT can relay traffic beyond the allowed peers. The expected
policy permits only reviewed local dependencies, including the
Ferroamp read path and Supervisor ingress. The CTEK listener needs access
from only the intended station in a future OCPP test. Verify enforcement
and rule counters in a disposable equivalent context under the same
policy, with no route to real control endpoints. A whole-host internet
block that also disrupts the original is outside this review. If the
current host-network deployment cannot isolate the diagnostic process,
use a separate diagnostic network boundary before approval.

## Coordination with the installation

**Observed during normal operation.** The original FTW health and status
feeds showed a fresh site meter, simultaneous readings for all three
phases, and no active dispatch block. The same source reported grid,
battery and PV fields. The original settings designate an MQTT driver
as the site meter and also assign it battery capacity and battery control
limits. The 24-hour history contains both battery charging and
discharging. Its aggregate time resolution cannot establish
instantaneous phase headroom or controller ownership. It did not capture
material PV production, and no controller handover was performed.

**Operator-confirmed fallback.** Ferroamp operates independently when the
original FTW controller is unavailable. The operator reports that the
impact is loss of FTW's optimized battery charging and discharging and
the associated savings. Continued Ferroamp operation can therefore be
assumed for planning the review. This is operator evidence. No live
handover or test of autonomous battery and PV response was performed.
The diagnostic charger budget must still allow for actual grid draw
and changing PV without assuming battery discharge support.

**Operator-confirmed charger load balancing.** Ferroamp and CTEK manage
load balancing directly over MQTT/ExtAPI, independently of FTW, as
reported by the operator. Treat this as an existing protection layer.
Preserve that connection and review how its current cap interacts with
an FTW OCPP profile before live operation. No live coexistence or
failover test was performed during this review.

**Fuse setting discrepancy.** A read of the original FTW configuration
returned a shared fuse setting above the physical main-fuse rating
reported by the operator. The numerical values stay in the private
handoff. Verify the as-built rating and reconcile the configured limit
before using those settings for any live diagnostic run. Do not copy
the higher setting into diagnostics. Available headroom should be
evaluated per phase with concurrent loads.

**Independent paths remain open.** HA lists enabled Ferroamp automations
whose configured actions write operating selections, setpoints and
apply buttons. The inspected sequences had no configured automatic
triggers, but can still be invoked explicitly or by another flow. An
enabled HA automation can also switch a heating load based on price
and light without an FTW dispatch. Node-RED is running and its
write paths were not verified. The original FTW configuration includes
another charger through a cloud-backed driver. Its behavior when the
original controller stops is unverified. Status and history cannot tell
whether device-native controls, Node-RED or external integrations will
continue to issue commands during the diagnostic window.

Before live approval, inventory every writer and confirm the owner of
battery, PV and EV control through start, stop and rollback. Have the
operator verify the Ferroamp read-only measurement path independently
of its command path and confirm its meter covers the physical grid
boundary and all relevant loads. Verify the as-built phase mapping,
branch/outlet budgets and existing electrical protections from approved
site records. Confirm that all loads and battery charging remain
within the existing protections during a PV drop, without assuming
battery discharge support. Include other charger draw and independent
heating load, and account for EV draw once in the measured budget.
Exercise meter loss and phase recovery in the isolated lab. Current
measurements and simulation results cannot certify how the physical
installation responds with the original stopped.

## Disposition

Keep FTW Diagnostics stopped. Stage 3 requires evidence of the effective
network policy and explicit control ownership, observed meter coverage
and protection limits for the diagnostic window. The review did not
exercise battery or PV commands, induce meter failure, change HA
automations or inspect Node-RED flow configuration. No live acceptance
test has been approved or recorded.
