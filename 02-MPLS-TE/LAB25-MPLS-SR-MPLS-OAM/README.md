# LAB 25 — MPLS / SR-MPLS OAM

Collected on 2026-12-02 at 22:31 (America/Sao_Paulo); consoles recorded 2026-12-03 at 01:31 UTC. Real R1, XR1, XR2 and R2 configurations were obtained using `show running-config` on EVE-NG consoles. IOS XR 6.3.1 on the XRs; IOS 15.2 on R1/R2.

## Files

- `configs/<router>-running.cfg`: complete active configuration per router.
- `evidence/<router>-live-cli.txt`: collection commands and outputs.
- `evidence/historical-oam.txt`: user-supplied outputs from the BGP LU analysis conversation, before/during failover and during restoration.
- `SHA256SUMS`: integrity checks for the four published configurations.

Configurations include features from earlier labs; they are not a minimal template. No routing configuration was changed during collection. No `write memory`, new commit, reboot or startup-config comparison was performed.

## Scenario and commands

R1 — XR1 — XR2 — R2. XR1 and XR2 have two links: primary `Gi0/0/0/0`, 10.0.12.1↔10.0.12.2, IS-IS metric 10; alternate `Gi0/0/0/2`, 10.0.12.5↔10.0.12.6, metric 100. XR1/XR2 loopbacks: 1.1.1.1/32 and 2.2.2.2/32. Both have `mpls oam` in the collected configuration.

XR1:

```text
show running-config
show route 2.2.2.2/32
show ipv4 interface brief
show isis adjacency
ping sr-mpls 2.2.2.2/32
traceroute sr-mpls 2.2.2.2/32
```

XR2: the same commands, using `1.1.1.1/32` as the destination. R1/R2: `show running-config` and `show ip interface brief`.

## Confirmed results

| Stage | Result |
| --- | --- |
| Historical: SR-MPLS ping XR1→XR2 and XR2→XR1 | 5/5 both ways; average RTT 2 ms and 1 ms |
| Historical: traceroute over primary link | Successful both ways; one hop, `implicit-null`, MRU 1500 |
| Historical: alternate path on XR1 | IS-IS SR route via 10.0.12.6, Gi0/0/0/2, metric 100 |
| Historical: OAM on alternate path | Traceroute 10.0.12.5→10.0.12.6, successful, 10 ms |
| Historical: restoration | `no shutdown` + `commit` on XR1 Gi0/0/0/0; Up syslog |
| Current collection: primary restored | Gi0/0/0/0 Up/Up on both XRs; IS-IS adjacencies Up |
| Current collection: primary route | Metric 10 via Gi0/0/0/0 both ways; XR1 also lists Local-LFA backup via Gi0/0/0/2 |
| Current collection: SR-MPLS ping | 5/5 both ways; RTT min/avg/max 1/2/10 ms |
| Current collection: traceroute | Primary both ways; XR1→XR2 10 ms, XR2→XR1 1 ms; `implicit-null` |

## Restoring the primary link

Commands already executed by the user in the historical test, reproduced here for reference:

```text
configure
interface GigabitEthernet0/0/0/0
 no shutdown
commit
end
```

The current collection completes the previously missing post-restoration check: primary route, interfaces, adjacencies and OAM confirmed. No new failure was injected.

## Quick review and limitations

- In the device legend, `!` means success, `Q` means the request was not sent, and `.` means timeout.
- This lab uses `ping sr-mpls` and `traceroute sr-mpls` to the SR loopbacks. `implicit-null` appears in a one-hop result; it does not represent a label stack across a multihop backbone.
- Traceroute reported MRU 1500; no maximum-MTU test was performed.
- Historical evidence demonstrates a path change and working OAM on the alternate path. It does not measure convergence time or switchover loss, or prove TI-LFA repair in action.
- R1/R2 configurations and interfaces were collected; OAM tests in this delivery are restricted to XR1↔XR2. Persistence after reboot was not checked.

