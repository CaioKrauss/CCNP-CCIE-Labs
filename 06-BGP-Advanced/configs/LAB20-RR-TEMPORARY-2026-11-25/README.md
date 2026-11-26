# LAB 20 — Real configurations: TEMPORARY snapshot

Collected 2026-11-25 22:52–22:53 America/Sao_Paulo. These files are actual CLI captures, not suggested templates. **Do not promote this directory to a definitive baseline.**

| Device | Actual running | Startup / persistence |
|---|---|---|
| XR1 | [XR1-running.cfg](XR1-running.cfg) | Empty candidate; commit: no configuration changes |
| XR2 | [XR2-running.cfg](XR2-running.cfg) | Empty candidate; commit: no configuration changes |
| R1 | [R1-running.cfg](R1-running.cfg) — temporary AS65000 and static /32 | [R1-startup-PRE-LAB20.cfg](R1-startup-PRE-LAB20.cfg) — AS65101; intentionally not overwritten |
| R2 | [R2-running.cfg](R2-running.cfg) | [R2-startup.cfg](R2-startup.cfg) matches running; write memory [OK] |

XR1 OL=1 is confirmed in the live IS-IS database, with no explicit set-overload-bit in its running-config. The cause and final baseline remain pending. R1 running and startup intentionally differ.

[Manifest](manifest.json) · [Hashes](SHA256SUMS.txt) · [Evidence](../../evidencias/LAB20-RR-2026-11-25/README.md) · [Full lab explanation](../../LAB20-BGP-ROUTE-REFLECTION-ADVANCED.md)
