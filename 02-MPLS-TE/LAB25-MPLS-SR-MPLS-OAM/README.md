# LAB 26 — MPLS / SR-MPLS OAM

I wanted to know which link my MPLS probes actually used. I started with a one-hop trace over the primary link, followed the route through Gi0/0/0/2 during the test, then checked that both XRs went back to the metric-10 path.

I collected the running configs from all four EVE-NG consoles on 2 December 2026 at 22:31 in São Paulo (3 December, 01:31 UTC). XR1 and XR2 ran IOS XR 6.3.1. R1 and R2 ran IOS 15.2.

## Files

- `configs/<router>-running.cfg`: complete active configuration per router.
- `evidence/<router>-live-cli.txt`: collection commands and outputs.
- `evidence/historical-oam.txt`: my saved outputs from the BGP LU analysis conversation, before/during failover and during restoration.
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

These are the commands I used during the original path test.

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
- I collected the CE configurations and interfaces, but I ran the OAM tests between XR1 and XR2. I didn’t reboot the routers to check persistence.

