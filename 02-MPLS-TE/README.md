# My MPLS, VPN and RSVP-TE Labs

I started by tracing two customer routes through an L3VPN. Then I used the same approach with Ethernet services and RSVP-TE. I’d pick a destination, check the forwarding entry and compare it with the traffic I could actually see.

## What I tested

| Lab | What I wanted to prove | Result |
|---|---|---|
| [06 — L3VPN](LAB01-L3VPN-ISIS-LDP-IOS-XR.md) | VPNv4 + VRF + LDP transport | CUST-A **20/20** pings each way |
| [07 — VPWS](LAB06-L2VPN-VPWS-IOS-IOSXR.md) | LDP-signaled Ethernet pseudowire | IOS R2–R1 PW UP; CE forwarding proven |
| [08 — VPLS](LAB07-VPLS-CSR1000v-VPWS-C7200.md) | Bridge-domain + VFI + VPWS spoke | Four CEs reached each other |
| [09 — RSVP-TE](LAB08-MPLS-RSVP-TE-ISIS-AUTOROUTE.md) | Explicit ERO and local Autoroute | Tunnel via R3, **1→5→1 Mbps** |
| [10 — FRR](LAB09-MPLS-TE-FRR-NNHOP-IOS.md) | Bypass failed primary path | **Ready→Active→Ready** and traffic via R2 |
| [11 — CSPF / Affinity](LAB10-MPLS-TE-CSPF-AFFINITY-PREEMPTION-IOS.md) | Constraint-driven paths and RSVP preemption | Path changes, preemption syslog, recovery |
| [25 — Inter-AS L3VPN](LAB24-INTER-AS-MPLS-L3VPN/README.md) | I moved the service handoff across the AS border | Options A, B and adapted C |
| [26 — MPLS OAM](LAB25-MPLS-SR-MPLS-OAM/README.md) | I followed the SR path on both links | Alternate trace succeeded and I confirmed primary restoration |

## How I separate the layers

- **IS-IS:** gets me to the remote router.
- **LDP/MPLS:** provides transport labels.
- **MP-BGP VPNv4 + RT:** exchanges/imports customer routes for L3VPN.
- **VPWS/VPLS:** extends an Ethernet service over a pseudowire.
- **RSVP-TE:** signals a chosen LSP and reserves resources; it does not guarantee throughput without QoS.

My original MPLS screenshot illustrates the **L3VPN** path; it does not show all later topologies.

![My initial MPLS canvas](topology/mpls-eve-ng.png)

**Evidence:** Each lab has links to its own running/startup configs and captured CLI. I keep them separate from my conclusions. SR-MPLS is documented in [LAB 12](../03-Segment-Routing/LAB11-SR-MPLS-ISIS-IOSXR.md).

## LAB 36 — VRF import/export policies

[LAB 36 — selective VPNv6 RT export/import](LAB35-VRF-IMPORT-EXPORT/README.md) — I added RT 65000:350 to one /64 and checked that only that route entered the test VRF. I ran the 5/5 ping before the final policy change.

## LAB 37 — OSPF PE–CE Domain-ID and DN Bit

[LAB 37 — OSPF VPNv4 Domain-ID test](LAB36-OSPF-PE-CE-DN-BIT-DOMAIN-ID/README.md) — I changed the Domain-ID on XR2, followed the Type 3 → Type 5 → Type 3 transition and checked the DN bit. R2 got 10/10 after I restored the original value.

## LAB 38 — MPLS L3VPN Shared Services / Extranet

[LAB 38 evidence and dated backups](LAB37-MPLS-L3VPN-SHARED-SERVICES-EXTRANET/README.md) — I got 10/10 from each customer to the shared service and 0/5 between customers in both directions. I checked the return routes in the service VRF.

## LAB 39 — Carrier Supporting Carrier (CsC)

[LAB 39 configurations, CLI evidence and troubleshooting](LAB38-CARRIER-SUPPORTING-CARRIER/README.md) — **Partially validated.** I got 10/10 over the existing global path and 0/10 when R1 selected the CsC label. I verified BGP-LU and VPNv4 route exchange, then traced the forwarding issue to unresolved CEF recursion on XR2. The cause is still open.
