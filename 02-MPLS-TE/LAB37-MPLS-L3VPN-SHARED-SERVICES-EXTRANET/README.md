# LAB 38 — MPLS L3VPN Shared Services / Extranet

I wanted R1 and R2 to reach the same service on XR2 without learning each other’s loopbacks. Both got 10/10 to the service and 0/5 to the other customer. I went back to the three VRF tables to see how the service could reply to both sites while the customer routes stayed separate.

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

I checked the RDs in [the original PE outputs](outputs/pe-vpnv4-vrf.txt) and the import and export RTs in the later XR configs. The RD let me identify each VPNv4 route. The import RTs explained why the service appeared in both customer tables.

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

I kept the [original R1 and R2 pings](outputs/ce-pings.txt) alongside the VRF tables. R1 had a static route to the service via 10.37.13.2 and R2 via 10.37.24.1. Neither CE had a matching static route to the other loopback. The failed pings showed isolation for these endpoints, but they couldn’t tell me where the packets stopped. I checked the VRFs separately to verify selective import.

## Evidence and backup dates

The original test CLI came from my *Análise BGP LU* session. PE clocks show 2026-12-16 05:48:34–05:48:47 UTC. The CE ping excerpts have no device timestamps. These tests were not rerun during backup collection.

I collected the four configurations on **16 December 2026** in São Paulo (UTC−03:00). Each complete configuration was read twice after `terminal length 0`. Both copies matched before sanitization. Header, hostname, final `end` and EXEC prompt were checked. No router configuration changes, saves, commits or reloads.

| Device | Collection window (local) | Lines |
| --- | --- | ---: |
| [R1](configs/2026-12-16/R1-running.cfg) | 02:59:21–02:59:24 | 183 |
| [R2](configs/2026-12-16/R2-running.cfg) | 02:59:24–02:59:27 | 159 |
| [XR1](configs/2026-12-16/XR1-running.cfg) | 03:03:56–03:03:57 | 500 |
| [XR2](configs/2026-12-16/XR2-running.cfg) | 03:03:57–03:03:59 | 355 |

[SHA-256 checksums](configs/2026-12-16/SHA256SUMS) cover the sanitized files. All four files contain the full configuration body through `end`. Authentication values, change-author names and the management IP were masked. The two collection windows record running state after the tests.
