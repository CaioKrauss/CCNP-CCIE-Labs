# Current collection — LABs 28, 29 and 30

Four complete show running-config outputs collected on 2026-12-06 at 22:48 America/Sao_Paulo through existing EVE-NG consoles. Hostnames were checked and configuration beginnings/endings validated. Passwords and stored authentication values were replaced with `<REDACTED>`; these placeholders are not usable configurations without supplying credentials locally.

Read-only configuration and diagnostics, plus temporary terminal pagination/width adjustments. No routing changes, commit, save, reboot or clear BGP. Startup-config and persistence after reboot were not verified.

Devices retain configuration from earlier labs. PIC/EVPN/FlowSpec policies and older VRFs appear because this snapshot is complete: this does not create a LAB 29 PIC or revalidate those services. Do not use the backup as a minimal configuration for an isolated lab.

Historical tests took place on December 3–4 UTC. This later snapshot does not prove the complete state at every earlier stage. Current outputs remain separate from historical messages, and router timestamps are preserved without converting them into collection times.

- [R1 running](R1-running.cfg) / [outputs](R1-outputs.txt)
- [XR1 running](XR1-running.cfg) / [outputs](XR1-outputs.txt)
- [XR2 running](XR2-running.cfg) / [outputs](XR2-outputs.txt)
- [R2 running](R2-running.cfg) / [outputs](R2-outputs.txt)
