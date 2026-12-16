# LAB 37 — MPLS L3VPN Shared Services / Extranet

Both customers reached the shared service on XR2. Neither customer reached the other customer's loopback. The VRF routing tables show which routes crossed each boundary.

```text
R1 (10.37.1.1/32) -- VLAN 370 -- XR1 [LAB37-A] == MP-BGP VPNv4 == XR2 [LAB37-SVC] Loopback37
                                                                    |             10.37.100.100/32
R2 (10.37.2.2/32) -- VLAN 371 -------------------------------- XR2 [LAB37-B]
```

## VPNv4 and selective route leaking

| PE / VRF | Observed RD | Configured export RT | Configured import RTs |
| --- | --- | --- | --- |
| XR1 / LAB37-A | 65000:371 | 65000:371 | 65000:373 |
| XR2 / LAB37-B | 65000:372 | 65000:372 | 65000:373 |
| XR2 / LAB37-SVC | 65000:373 | 65000:373 | 65000:371, 65000:372 |

The RD distinguishes VPNv4 routes. RTs select the routes imported into each VRF. The XR1 and XR2 running configurations confirm all three VRFs’ import and export RTs. The [original PE outputs](outputs/pe-vpnv4-vrf.txt) show RDs and installed paths, without detailed RT attributes.

- **A → service** — XR1 learns 10.37.100.100/32 under RD 65000:373 and imports it into LAB37-A via 2.2.2.2. There is no 10.37.2.2/32 in A.
- **B → service** — XR2 imports the same /32 into LAB37-B locally. The RIB names Loopback37 and `nexthop in vrf LAB37-SVC`. There is no 10.37.1.1/32 in B, even though XR2 sees it in VPNv4.
- **Return path** — LAB37-SVC has 10.37.1.1/32 via 1.1.1.1 and 10.37.2.2/32 via 10.37.24.2 in LAB37-B. None of the three VRFs shows a default route.

## Source-specific ICMP tests

| Source | Destination | Replies | RTT min/avg/max (ms) |
| --- | --- | ---: | --- |
| R1 · 10.37.1.1 | 10.37.100.100 | 10/10 | 56/62/92 |
| R2 · 10.37.2.2 | 10.37.100.100 | 10/10 | 20/54/64 |
| R1 · 10.37.1.1 | 10.37.2.2 | 0/5 | — |
| R2 · 10.37.2.2 | 10.37.1.1 | 0/5 | — |

[Original R1 and R2 pings](outputs/ce-pings.txt). The CE configs have a static route to the service via 10.37.13.2 and 10.37.24.1 respectively, with no corresponding static route to the opposite loopback. The failed pings establish observed ICMP isolation for these endpoints. They cannot locate the drop by themselves. The VRF tables independently confirm selective import.

## Evidence and backup dates

The original test CLI came from the user's *Análise BGP LU* session. PE clocks show 2026-12-16 05:48:34–05:48:47 UTC. The CE ping excerpts have no device timestamps. These tests were not rerun during backup collection.

EVE-NG collection on **2026-12-16** (São Paulo, UTC−03:00). Each complete configuration was read twice after `terminal length 0`. Both copies matched before sanitization. Header, hostname, final `end` and EXEC prompt were checked. No router configuration changes, saves, commits or reloads.

| Device | Collection window (local) | Lines |
| --- | --- | ---: |
| [R1](configs/2026-12-16/R1-running.cfg) | 02:59:21–02:59:24 | 183 |
| [R2](configs/2026-12-16/R2-running.cfg) | 02:59:24–02:59:27 | 159 |
| [XR1](configs/2026-12-16/XR1-running.cfg) | 03:03:56–03:03:57 | 500 |
| [XR2](configs/2026-12-16/XR2-running.cfg) | 03:03:57–03:03:59 | 355 |

[SHA-256 checksums](configs/2026-12-16/SHA256SUMS) cover the sanitized files. All four files contain the full configuration body through `end`. Authentication values, change-author names and the management IP were masked. The two collection windows record running state after the tests.
