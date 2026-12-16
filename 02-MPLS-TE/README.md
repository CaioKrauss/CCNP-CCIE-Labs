# My MPLS, VPN and RSVP-TE Labs

This section is where I document **service forwarding and Traffic Engineering**, using Cisco IOS, IOS XE and IOS XR.

## What I tested

| Lab | What I wanted to prove | Result |
|---|---|---|
| [L3VPN](LAB01-L3VPN-ISIS-LDP-IOS-XR.md) | VPNv4 + VRF + LDP transport | CUST-A **20/20** pings each way |
| [06 — VPWS](LAB06-L2VPN-VPWS-IOS-IOSXR.md) | LDP-signaled Ethernet pseudowire | IOS R2–R1 PW UP; CE forwarding proven |
| [07 — VPLS](LAB07-VPLS-CSR1000v-VPWS-C7200.md) | Bridge-domain + VFI + VPWS spoke | Four CEs reached each other |
| [08 — RSVP-TE](LAB08-MPLS-RSVP-TE-ISIS-AUTOROUTE.md) | Explicit ERO and local Autoroute | Tunnel via R3, **1→5→1 Mbps** |
| [09 — FRR](LAB09-MPLS-TE-FRR-NNHOP-IOS.md) | Bypass failed primary path | **Ready→Active→Ready** and traffic via R2 |
| [10 — CSPF / Affinity](LAB10-MPLS-TE-CSPF-AFFINITY-PREEMPTION-IOS.md) | Constraint-driven paths and RSVP preemption | Path changes, preemption syslog, recovery |

## How I separate the layers

- **IS-IS:** gets me to the remote router.
- **LDP/MPLS:** provides transport labels.
- **MP-BGP VPNv4 + RT:** exchanges/imports customer routes for L3VPN.
- **VPWS/VPLS:** extends an Ethernet service over a pseudowire.
- **RSVP-TE:** signals a chosen LSP and reserves resources; it does not guarantee throughput without QoS.

My original MPLS screenshot illustrates the **L3VPN** path; it does not show all later topologies.

![My initial MPLS canvas](topology/mpls-eve-ng.png)

**Evidence:** Each lab has links to its own running/startup configs and captured CLI. I keep them separate from my conclusions. SR-MPLS is documented in [LAB 11](../03-Segment-Routing/LAB11-SR-MPLS-ISIS-IOSXR.md).

## LAB 35 — VRF import/export policies

[LAB35 — selective VPNv6 RT export/import](LAB35-VRF-IMPORT-EXPORT/README.md): RT65000:350 additive on one XR2 prefix, selective import into XR1 test VRF; original CLI and configuration provenance linked. Complete final running-configs not collected.

## LAB 36 — OSPF PE–CE Domain-ID and DN Bit

[LAB36 — OSPF VPNv4 Domain-ID test](LAB36-OSPF-PE-CE-DN-BIT-DOMAIN-ID/README.md): CE–PE adjacencies FULL, VPNv4 OSPF attributes, Type-3→Type-5→Type-3 on XR2 Domain-ID mismatch/restore, DN bit and External Route Tag observed, successful CE traffic and rollback. Original CLI excerpts archived; final full configs outstanding.

## LAB 37 — MPLS L3VPN Shared Services / Extranet

[LAB37 evidence and dated backups](LAB37-MPLS-L3VPN-SHARED-SERVICES-EXTRANET/README.md) — Both customers reached the shared service (10/10 each). Cross-customer ICMP tests returned 0/5 in each direction. VPNv4 and VRF tables document selective route imports.

## LAB 38 — Carrier Supporting Carrier (CsC)

[LAB38 configurations, CLI evidence and troubleshooting](LAB38-CARRIER-SUPPORTING-CARRIER/README.md) — **Partially validated.** I got 10/10 over the existing global path and 0/10 when R1 selected the CsC label. I verified BGP-LU and VPNv4 route exchange, then traced the forwarding issue to unresolved CEF recursion on XR2. The cause is still open.
