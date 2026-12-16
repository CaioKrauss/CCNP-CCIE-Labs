# My CCNP / CCIE Service Provider Labs

I use this repository to document **what I configured, what I tested, what I observed and what I learned** in EVE-NG. Each lab links to the real CLI evidence and configuration backups.

## Lab results

**Latest reports (2026-12-07):** [LAB 30 â€” Collector](09-Automation/LAB30-MULTIROUTER-COLLECTOR/README.md) Â· [LAB 31 â€” IPv6 multicast](10-IPv6/LAB31-IPV6-MULTICAST/README.md) Â· [LAB 32 â€” 6VPE](10-IPv6/LAB32-6VPE/README.md) Â· [LAB 33 â€” 6PE](10-IPv6/LAB33-6PE/README.md). Complete contemporaneous running-configs for these sessions remain unavailable for publication; see each report's evidence boundary.


| Lab | What I learned | Result I recorded |
|---|---|---|
| [01 â€” PIM-SM / ASM](01-Multicast/LAB01-PIM-SM-ASM.md) | How receivers build `(*,G)` toward an RP | IGMP, RPF and SPT state; no comparable receiver counters |
| [02 â€” SSM / IGMPv3](01-Multicast/LAB02-PIM-SSM-IGMPv3.md) | Why the chosen source matters | Distinct `(S,G)` channels; PE2 counter **26â†’28** |
| [03 â€” BIDIR PIM](01-Multicast/LAB03-PIM-BIDIR.md) | How one shared tree handles multiple sources | DF election; tree counter **14â†’17** |
| [04 â€” Anycast RP / MSDP](01-Multicast/LAB04-Anycast-RP-MSDP.md) | What survives an RP loopback failure | MSDP/SA, RP route change and known-source forwarding |
| [05 â€” IPv6 multicast](01-Multicast/LAB05-IPv6-Multicast.md) | ASM vs SSM with MLDv2 | Two receivers, source-selection positive/negative tests |
| [L3VPN â€” IOS / XR](02-MPLS-TE/LAB01-L3VPN-ISIS-LDP-IOS-XR.md) | VRF + VPNv4 + MPLS labels | **20/20** CE pings each way |
| [06 â€” VPWS](02-MPLS-TE/LAB06-L2VPN-VPWS-IOS-IOSXR.md) | PW signaling vs real Ethernet delivery | IOS PW UP; CE pings **9/10** and **10/10** |
| [07 â€” VPLS + VPWS spoke](02-MPLS-TE/LAB07-VPLS-CSR1000v-VPWS-C7200.md) | Bridge-domain and remote MAC learning | All **12 directed CE pairs** reached 10/10 |
| [08 â€” RSVP-TE](02-MPLS-TE/LAB08-MPLS-RSVP-TE-ISIS-AUTOROUTE.md) | Explicit path, Autoroute and RSVP reservation | R1â†’R3â†’R4; bandwidth **1â†’5â†’1 Mbps** |
| [09 â€” RSVP-TE FRR](02-MPLS-TE/LAB09-MPLS-TE-FRR-NNHOP-IOS.md) | Local NNHOP repair | **Readyâ†’Activeâ†’Ready**; backup ping 5/5 |
| [10 â€” CSPF / Preemption](02-MPLS-TE/LAB10-MPLS-TE-CSPF-AFFINITY-PREEMPTION-IOS.md) | Cost, bandwidth, affinity and priority | Measured path changes, preemption syslog and recovery |
| [11 â€” SR-MPLS](03-Segment-Routing/LAB11-SR-MPLS-ISIS-IOSXR.md) | Prefix-SIDs, Adj-SIDs and MPLS LFIB | Two XRv; labels programmed and pings **5/5** each way |
| [12 â€” SRMS / LDP interworking](03-Segment-Routing/LAB12-SR-MPLS-SRMS-LDP-INTERWORKING.md) | Mapping SIDs for LDP-only edges | LFIB swaps/counters; **20/20** pings each way |
| [13 â€” SR-TE](03-Segment-Routing/LAB13-SR-TE-IOSXR.md) | Explicit policy and color steering configuration | **Partial evidence:** config preserved; operational results unavailable |
| [14 â€” LFA / TI-LFA](03-Segment-Routing/LAB14-LFA-TI-LFA-ISIS-IOSXR.md) | Per-prefix repair configuration | **Partial evidence:** XR1 config preserved; failover proof unavailable |
| [15 â€” BFD + IS-IS](07-High-Availability/LAB15-BFD-ISIS-IOSXR.md) | Detection vs forwarding recovery | **Evidence pending:** BFD operational evidence not yet retrieved |
| [16 â€” BGP Advanced](06-BGP-Advanced/LAB16-BGP-POLICY-BESTPATH-IOSXR.md) | Communities, LOCAL_PREF and iBGP best path | CLI/RIB validated; MED state captured; prepending evidence pending |
| [17 â€” BGP Multipath / ECMP](06-BGP-Advanced/LAB17-BGP-MULTIPATH-ECMP-IOSXR.md) | Multipath vs ADD-PATH; failover recovery | Two multipath BGP/RIB paths after reported recovery; failure-stage/FIB/traffic evidence pending |
| [18 â€” BGP PIC Edge / Core](06-BGP-Advanced/LAB18-BGP-PIC-EDGE-CORE-IOSXR.md) | BGP exit backup vs transport repair | Core CEF failover captured; four live configs saved; convergence timing unmeasured |
| [19 â€” BGP ADD-PATH + Route Reflection](06-BGP-Advanced/LAB19-BGP-ADD-PATH-RR-IOSXR.md) | Additional path visibility vs active forwarding | Send/Receive, Path ID 3, historical failover/recovery and four live saved configs |
| [20 â€” Advanced Route Reflection](06-BGP-Advanced/LAB20-BGP-ROUTE-REFLECTION-ADVANCED.md) | Originator-ID, Cluster-List and loop prevention | Four real configs; cluster rejection/recovery; temporary R1 state and unresolved XR1 OL-bit; Originator rejection evidence pending |
| [21 â€” BGP RTBH](06-BGP-Advanced/LAB21-BGP-RTBH.md) | Community-triggered discard, export containment and withdrawal | Four live saved configs; historical XR2 Null0 and live /24 recovery; direct R1/XR1 active evidence incomplete |
| [22 â€” BGP FlowSpec](06-BGP-Advanced/LAB22-BGP-FLOWSPEC.md) | Rule distribution vs local enforcement | Control plane validated; XRv 6.3.1 local install unsupported; packet drop NOT demonstrated; four live saved configs |
| [24 â€” Inter-AS MPLS L3VPN](02-MPLS-TE/LAB24-INTER-AS-MPLS-L3VPN/) | Options A/B, VPNv4 next-hop recursion and adapted C over IS-IS/LDP/SRMS | Historical A success and B/C bidirectional 5/5; four live configs; IOS startup stale and four XR2 policies missing |

| [26 â€” EVPN VPWS](04-EVPN-VXLAN/LAB26-EVPN-VPWS/) | EVPN signaling vs Ethernet forwarding; LDP comparison | Historical EVPN control validated; live LDP UP with zero counters; data plane NOT validated; original Wireshark images and historical EVPN logs included |

| [27 â€” MPLS QoS](05-QoS/LAB27-MPLS-QOS/) | DSCP EF and MPLS TC; configuration versus actual marking | Original screenshots, XRv NetIO failure; policy remarking / DSCPâ†’TC causality NOT demonstrated |
| [28 â€” BGP RPKI ROV](06-BGP-Advanced/LAB28-BGP-RPKI-ROV/) | Static origin validation and rejection policy | AS65101 Valid, AS65102 Invalid, invalid path filtered; session Established |
| [29 â€” BGP Peering Security](08-Security/LAB29-BGP-PEERING-SECURITY/) | Maximum-prefix, GTSM and TCP MD5 | CEASE and recovery; configured TTL security and MD5; final Established |

[Shared night-lab snapshot and temporal coverage](03-Segment-Routing/evidencias/LABS12-16-2026-11-17/COLLECTION-AND-COVERAGE.md). Partial entries describe evidence coverage, not an inferred test failure.

## My topologies

**Multicast:** seven-router physical tree (CE1 â†’ PE1 â†’ RR-P â†’ PE2/PE3 â†’ CE2/CE3).

![My multicast EVE-NG topology](01-Multicast/topology/multicast-eve-ng.png)

**MPLS:** the screenshot shows my original L3VPN canvas. Later VPWS, VPLS and TE labs use separate or expanded topologies; each guide identifies its own setup.

![My original MPLS EVE-NG canvas](02-MPLS-TE/topology/mpls-eve-ng.png)

## Where I keep the details

- [Multicast](01-Multicast/) Â· [MPLS / VPN / TE](02-MPLS-TE/) Â· [Segment Routing](03-Segment-Routing/) Â· [EVPN](04-EVPN-VXLAN/) Â· [BGP](06-BGP-Advanced/) Â· [High Availability](07-High-Availability/) Â· [Automation](09-Automation/)
- [QoS](05-QoS/) and [Security](08-Security/) now include LAB27 and LAB29. Planned: VXLAN fabric, [IPv6](10-IPv6/) and [Troubleshooting](11-Troubleshooting/).
- [Template for my next lab](LAB-TEMPLATE.md) Â· [Documentation history](CHANGELOG.md)

**My rule:** configuration â‰  control-plane operation â‰  packet delivery. I report these separately, keep failed tests and limitations visible, and never publish secrets or unreviewed production data.

All repository documentation is in English. Router commands and captured outputs retain their original syntax. This is my independent study notebook, not an official Cisco course.


## LAB 34 â€” BGP RTC

[LAB34 evidence and configurations](06-BGP-Advanced/LAB34-BGP-RTC/): negotiated RTC, three RT interests exchanged per PE and bidirectional IPv6 5/5. Selective suppression was not tested. Later running-config snapshots are explicitly separated from historical evidence.

## LAB 35 — VRF selective import/export

[LAB35 evidence, incremental configuration and results](02-MPLS-TE/LAB35-VRF-IMPORT-EXPORT/README.md): XR2 selectively adds RT65000:350 to one VPNv6 prefix; XR1 imports only that prefix into test VRF. Original CLI evidence preserved; baseline CE ping 5/5 before final configuration, no post-final ping collected. Full final show runs outstanding.

## LAB 36 — OSPF PE–CE, Domain-ID and DN bit

[LAB36 evidence and configuration history](02-MPLS-TE/LAB36-OSPF-PE-CE-DN-BIT-DOMAIN-ID/README.md): both PE–CE adjacencies FULL; VPNv4 OSPF-domain extended communities and label 24019; Type-3/DN and O IA with matching domain; temporary XR2 mismatch induced Type-5/DN, O E2 and tag 3489725928; original Domain-ID restored with Type-3/O IA and 10/10 CE ping. Original CLI excerpts included; full final show runs unavailable.

## LAB 37 — MPLS L3VPN Shared Services / Extranet

[LAB37 evidence and dated backups](02-MPLS-TE/LAB37-MPLS-L3VPN-SHARED-SERVICES-EXTRANET/README.md) — Both customers reached the shared service (10/10 each). Cross-customer ICMP tests returned 0/5 in each direction. VPNv4 and VRF tables document selective route imports.

## LAB 38 — Carrier Supporting Carrier (CsC)

[LAB38 configurations, CLI evidence and troubleshooting](02-MPLS-TE/LAB38-CARRIER-SUPPORTING-CARRIER/README.md) — **Partially validated.** I got 10/10 over the existing global path and 0/10 when R1 selected the CsC label. I verified BGP-LU and VPNv4 route exchange, then traced the forwarding issue to unresolved CEF recursion on XR2. The cause is still open.
