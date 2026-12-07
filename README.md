# My CCNP / CCIE Service Provider Labs

I use this repository to document **what I configured, what I tested, what I observed and what I learned** in EVE-NG. Each lab links to the real CLI evidence and configuration backups.

## Lab results

**Latest reports (2026-12-07):** [LAB 30 — Collector](09-Automation/LAB30-MULTIROUTER-COLLECTOR/README.md) · [LAB 31 — IPv6 multicast](10-IPv6/LAB31-IPV6-MULTICAST/README.md) · [LAB 32 — 6VPE](10-IPv6/LAB32-6VPE/README.md) · [LAB 33 — 6PE](10-IPv6/LAB33-6PE/README.md). Complete contemporaneous running-configs for these sessions remain unavailable for publication; see each report's evidence boundary.


| Lab | What I learned | Result I recorded |
|---|---|---|
| [01 — PIM-SM / ASM](01-Multicast/LAB01-PIM-SM-ASM.md) | How receivers build `(*,G)` toward an RP | IGMP, RPF and SPT state; no comparable receiver counters |
| [02 — SSM / IGMPv3](01-Multicast/LAB02-PIM-SSM-IGMPv3.md) | Why the chosen source matters | Distinct `(S,G)` channels; PE2 counter **26→28** |
| [03 — BIDIR PIM](01-Multicast/LAB03-PIM-BIDIR.md) | How one shared tree handles multiple sources | DF election; tree counter **14→17** |
| [04 — Anycast RP / MSDP](01-Multicast/LAB04-Anycast-RP-MSDP.md) | What survives an RP loopback failure | MSDP/SA, RP route change and known-source forwarding |
| [05 — IPv6 multicast](01-Multicast/LAB05-IPv6-Multicast.md) | ASM vs SSM with MLDv2 | Two receivers, source-selection positive/negative tests |
| [L3VPN — IOS / XR](02-MPLS-TE/LAB01-L3VPN-ISIS-LDP-IOS-XR.md) | VRF + VPNv4 + MPLS labels | **20/20** CE pings each way |
| [06 — VPWS](02-MPLS-TE/LAB06-L2VPN-VPWS-IOS-IOSXR.md) | PW signaling vs real Ethernet delivery | IOS PW UP; CE pings **9/10** and **10/10** |
| [07 — VPLS + VPWS spoke](02-MPLS-TE/LAB07-VPLS-CSR1000v-VPWS-C7200.md) | Bridge-domain and remote MAC learning | All **12 directed CE pairs** reached 10/10 |
| [08 — RSVP-TE](02-MPLS-TE/LAB08-MPLS-RSVP-TE-ISIS-AUTOROUTE.md) | Explicit path, Autoroute and RSVP reservation | R1→R3→R4; bandwidth **1→5→1 Mbps** |
| [09 — RSVP-TE FRR](02-MPLS-TE/LAB09-MPLS-TE-FRR-NNHOP-IOS.md) | Local NNHOP repair | **Ready→Active→Ready**; backup ping 5/5 |
| [10 — CSPF / Preemption](02-MPLS-TE/LAB10-MPLS-TE-CSPF-AFFINITY-PREEMPTION-IOS.md) | Cost, bandwidth, affinity and priority | Measured path changes, preemption syslog and recovery |
| [11 — SR-MPLS](03-Segment-Routing/LAB11-SR-MPLS-ISIS-IOSXR.md) | Prefix-SIDs, Adj-SIDs and MPLS LFIB | Two XRv; labels programmed and pings **5/5** each way |
| [12 — SRMS / LDP interworking](03-Segment-Routing/LAB12-SR-MPLS-SRMS-LDP-INTERWORKING.md) | Mapping SIDs for LDP-only edges | LFIB swaps/counters; **20/20** pings each way |
| [13 — SR-TE](03-Segment-Routing/LAB13-SR-TE-IOSXR.md) | Explicit policy and color steering configuration | **Partial evidence:** config preserved; operational results unavailable |
| [14 — LFA / TI-LFA](03-Segment-Routing/LAB14-LFA-TI-LFA-ISIS-IOSXR.md) | Per-prefix repair configuration | **Partial evidence:** XR1 config preserved; failover proof unavailable |
| [15 — BFD + IS-IS](07-High-Availability/LAB15-BFD-ISIS-IOSXR.md) | Detection vs forwarding recovery | **Evidence pending:** BFD operational evidence not yet retrieved |
| [16 — BGP Advanced](06-BGP-Advanced/LAB16-BGP-POLICY-BESTPATH-IOSXR.md) | Communities, LOCAL_PREF and iBGP best path | CLI/RIB validated; MED state captured; prepending evidence pending |
| [17 — BGP Multipath / ECMP](06-BGP-Advanced/LAB17-BGP-MULTIPATH-ECMP-IOSXR.md) | Multipath vs ADD-PATH; failover recovery | Two multipath BGP/RIB paths after reported recovery; failure-stage/FIB/traffic evidence pending |
| [18 — BGP PIC Edge / Core](06-BGP-Advanced/LAB18-BGP-PIC-EDGE-CORE-IOSXR.md) | BGP exit backup vs transport repair | Core CEF failover captured; four live configs saved; convergence timing unmeasured |
| [19 — BGP ADD-PATH + Route Reflection](06-BGP-Advanced/LAB19-BGP-ADD-PATH-RR-IOSXR.md) | Additional path visibility vs active forwarding | Send/Receive, Path ID 3, historical failover/recovery and four live saved configs |
| [20 — Advanced Route Reflection](06-BGP-Advanced/LAB20-BGP-ROUTE-REFLECTION-ADVANCED.md) | Originator-ID, Cluster-List and loop prevention | Four real configs; cluster rejection/recovery; temporary R1 state and unresolved XR1 OL-bit; Originator rejection evidence pending |
| [21 — BGP RTBH](06-BGP-Advanced/LAB21-BGP-RTBH.md) | Community-triggered discard, export containment and withdrawal | Four live saved configs; historical XR2 Null0 and live /24 recovery; direct R1/XR1 active evidence incomplete |
| [22 — BGP FlowSpec](06-BGP-Advanced/LAB22-BGP-FLOWSPEC.md) | Rule distribution vs local enforcement | Control plane validated; XRv 6.3.1 local install unsupported; packet drop NOT demonstrated; four live saved configs |
| [24 — Inter-AS MPLS L3VPN](02-MPLS-TE/LAB24-INTER-AS-MPLS-L3VPN/) | Options A/B, VPNv4 next-hop recursion and adapted C over IS-IS/LDP/SRMS | Historical A success and B/C bidirectional 5/5; four live configs; IOS startup stale and four XR2 policies missing |

| [26 — EVPN VPWS](04-EVPN-VXLAN/LAB26-EVPN-VPWS/) | EVPN signaling vs Ethernet forwarding; LDP comparison | Historical EVPN control validated; live LDP UP with zero counters; data plane NOT validated; original Wireshark images and historical EVPN logs included |

| [27 — MPLS QoS](05-QoS/LAB27-MPLS-QOS/) | DSCP EF and MPLS TC; configuration versus actual marking | Original screenshots, XRv NetIO failure; policy remarking / DSCP→TC causality NOT demonstrated |
| [28 — BGP RPKI ROV](06-BGP-Advanced/LAB28-BGP-RPKI-ROV/) | Static origin validation and rejection policy | AS65101 Valid, AS65102 Invalid, invalid path filtered; session Established |
| [29 — BGP Peering Security](08-Security/LAB29-BGP-PEERING-SECURITY/) | Maximum-prefix, GTSM and TCP MD5 | CEASE and recovery; configured TTL security and MD5; final Established |

[Shared night-lab snapshot and temporal coverage](03-Segment-Routing/evidencias/LABS12-16-2026-11-17/COLLECTION-AND-COVERAGE.md). Partial entries describe evidence coverage, not an inferred test failure.

## My topologies

**Multicast:** seven-router physical tree (CE1 → PE1 → RR-P → PE2/PE3 → CE2/CE3).

![My multicast EVE-NG topology](01-Multicast/topology/multicast-eve-ng.png)

**MPLS:** the screenshot shows my original L3VPN canvas. Later VPWS, VPLS and TE labs use separate or expanded topologies; each guide identifies its own setup.

![My original MPLS EVE-NG canvas](02-MPLS-TE/topology/mpls-eve-ng.png)

## Where I keep the details

- [Multicast](01-Multicast/) · [MPLS / VPN / TE](02-MPLS-TE/) · [Segment Routing](03-Segment-Routing/) · [EVPN](04-EVPN-VXLAN/) · [BGP](06-BGP-Advanced/) · [High Availability](07-High-Availability/) · [Automation](09-Automation/)
- [QoS](05-QoS/) and [Security](08-Security/) now include LAB27 and LAB29. Planned: VXLAN fabric, [IPv6](10-IPv6/) and [Troubleshooting](11-Troubleshooting/).
- [Template for my next lab](LAB-TEMPLATE.md) · [Documentation history](CHANGELOG.md)

**My rule:** configuration ≠ control-plane operation ≠ packet delivery. I report these separately, keep failed tests and limitations visible, and never publish secrets or unreviewed production data.

All repository documentation is in English. Router commands and captured outputs retain their original syntax. This is my independent study notebook, not an official Cisco course.

