# LAB 30 — Python multirouter EVE-NG collector

**Session 2026-12-07.** User reported the adjusted `coletor_lab30_ajustado.py` successfully collected **4/4 routers**, following an initial script with stale port mapping and synchronization errors. This is a **historical reported result**; final full script, terminal output, and Windows `outputs/30` files were not attached to this publishing session.

EVE-NG console host: `192.168.238.128`. Corrected ports: **R1 32769, XR1 32777, XR2 32778, R2 32770**. R1/R2 IOS 7200; XR1/XR2 IOS XRv 6.3.1. Uses Python and telnetlib3, paging disabled, timestamped text output, multiple show commands, per-device success/failure counts. NETCONF trial on XR1 MgmtEth `192.168.238.130:830` unsuccessful due to reachability.

**Evidence policy:** no raw final output, unverified adjusted script or contemporaneous complete show run is represented as uploaded. Earlier backup tooling: [Automation guide](../README.md). Historic configurations from other dates: [snapshot 2026-12-06](../snapshots/LAB27-29-2026-12-06/README.md), **not** claimed as LAB30 backups.

**Review:** Connected ≠ complete collection; check prompt synchronization, output terminators, pagination and truncation before publishing collected logs.

## Script anexado recuperado

O usuário forneceu o arquivo Python [coletor_multirroteador_eve_v2.py — cópia histórica](coletor_multirroteador_eve_v2_historical.py), arquivado sem modificações de lógica. **Atenção:** este script contém R1 porta 32776 e R2 porta 32779, não as portas corrigidas 32769/32770, e não é o script final `coletor_lab30_ajustado.py`. Não afirmar que o código foi executado com sucesso como está.
