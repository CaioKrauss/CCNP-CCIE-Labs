# Current shared lab snapshot — 2026-12-08

Live collection: **04:13:58–04:14:08 America/Sao_Paulo (UTC−03:00)**, equivalent to 07:13:58–07:14:08 UTC. Source: existing EVE-NG Telnet consoles. No authentication was required; all four sessions were already at privileged EXEC.

This single snapshot represents the shared environment at collection time, after the documented LAB 37 restoration. It is **not proof of the exact end state of LAB 35, LAB 36 or LAB 37**. Historical snapshots remain unchanged. Device configuration-change timestamps are not collection timestamps.

| Device | Platform | Configuration lines | Redacted lines | File |
| --- | --- | ---: | ---: | --- |
| R1 | Cisco IOS 7200 / 15.2 | 173 | 0 | [running-config](R1-running.cfg) |
| XR1 | IOS XRv 6.3.1 | 472 | 0 | [running-config](XR1-running.cfg) |
| XR2 | IOS XRv 6.3.1 | 304 | 1 | [running-config](XR2-running.cfg) |
| R2 | Cisco IOS 7200 / 15.2 | 149 | 1 | [running-config](R2-running.cfg) |

## Collection and completeness

For each device: `terminal length 0`, `terminal width 512`, then two `show running-config` reads. Both captures were identical before sanitization. The configuration header, exact hostname, final standalone `end` and expected privileged EXEC prompt were validated. Files contain the full configuration body from its IOS/XR header through `end`; command echoes and prompts are omitted. Sensitive lines are replaced by explicit REDACTED comments (XR2 and R2 BGP authentication). Routing communities and route targets are retained. These sanitized files are documentation, not ready-to-restore credential backups.

[Manifest with per-device collection times, sizes and SHA-256 hashes of published files](manifest.json).

Only read commands and terminal display settings were used. No configuration mode, router commit, write memory, reload or protocol reset. Startup-config/persistence, adjacencies and traffic were not tested in this collection.

## Related labs

- [LAB 35 — BGP RTC](../../06-BGP-Advanced/LAB34-BGP-RTC/README.md)
- [LAB 36 — VRF Import/Export](../../02-MPLS-TE/LAB35-VRF-IMPORT-EXPORT/README.md)
- [LAB 37 — OSPF PE–CE](../../02-MPLS-TE/LAB36-OSPF-PE-CE-DN-BIT-DOMAIN-ID/README.md)

Current configs include RTC on both PEs, XR2 LAB 36 selective export and XR1 test import VRF, and LAB 37 OSPF with matching Domain-ID 0000001AF236. Configuration presence does not replace the separate historical operational evidence.
