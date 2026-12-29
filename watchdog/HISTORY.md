# Watchdog history

## J2 recovery accepted with timing exception — October 30, 2026

Aaron [accepted the J2 Phase 3 recovery prerequisite](/home/aaron/code/.local-evidence/homelab-server-configs/current/watchdog-timing-disposition-20261030-v1/acceptance.md).
The exception applies only to this pilot. Independent reset timing and
hardware attribution remain unproved. Preserve the original failures,
fleet requirements and separate NTP observation gates. Do not repeat
the panic solely to recover the missed measurement.

| Date in 2026 | Decision and evidence |
| --- | --- |
| October 29 | [One panic](/home/aaron/code/.local-evidence/homelab-server-configs/current/watchdog-panic-recovery-20261029-v1/outcome.md) led to one new boot. Network returned after 50.643 s, usable dual-stack NTP after 119.119 s and convergence after 882.997 s. All 31 stability samples passed over 1801.631 s. Final protection, native service, watchdog, network and client-denial checks passed. No manual intervention. Aaron saw the panic text. The estimated five-second reset was untimed. |
| October 28 | [Earlier attempt](/home/aaron/code/.local-evidence/homelab-server-configs/current/watchdog-panic-recovery-20261028-v2/outcome.md) rebooted but failed all 52 health samples. No stability phase or reliable reset attribution. The revised procedure measures availability, convergence and stability separately. |
| October 27 | [Native maintenance](/home/aaron/code/.local-evidence/homelab-ntp/current/base-os-update-20261027-v5/outcome.md) completed 22 upgrades and one reboot. The five-minute precision check failed. The 30-minute sample passed without establishing continuous stability. Temporary controls were removed. |
| October 26 | [Passive inspection](/home/aaron/code/.local-evidence/homelab-server-configs/current/watchdog-recovery-readiness-20261026-v1/outcome.md) identified PID 1 ownership. [Debugger inspection](/home/aaron/code/.local-evidence/homelab-server-configs/current/watchdog-debugger-inputs-20261026-v1/outcome.md) ruled out configured debugger transport for the snapshot. Neither proves a hardware reset. |

The [original chronology](https://github.com/Racerx323/homelab-server-configs/blob/e43d647a06a24583205e3ea3cb07a86a2667c7ae/watchdog/HISTORY.md)
indexes the preflight holds, failed attempts, corrections, measurements
and private receipt locations. Its execution requests have expired.
Consult the [pilot contract](docs/PILOT-RECOVERY-CONTRACT.md) for recovery
boundaries. Fleet adoption and further fault injection require separate review.
