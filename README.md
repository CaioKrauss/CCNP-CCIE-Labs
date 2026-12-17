# My CCNP / CCIE Service Provider Labs

I’m working toward my CCNP and CCIE Service Provider certifications. This is where I keep my EVE-NG labs, the commands I ran and the parts I still need to figure out.

One example is [my CsC lab](02-MPLS-TE/LAB38-CARRIER-SUPPORTING-CARRIER/README.md). I got 10/10 in both directions, then found out the traffic was using my old BGP sessions. Once I selected the labeled path on R1, the same test came back 0/10. I kept both results here because the first one explains why I went back to CEF.

## Labs 35–39

### LAB 35 — BGP RTC

[LAB 35 evidence and configurations](06-BGP-Advanced/LAB34-BGP-RTC/) — I watched the RTC count go from zero to three interests on each PE. IPv6 still worked both ways. I didn’t test suppression of an unmatched RT.

### LAB 36 — VRF selective import/export

[LAB 36 evidence, incremental configuration and results](02-MPLS-TE/LAB35-VRF-IMPORT-EXPORT/README.md) — I added RT 65000:350 to one /64 and checked that only that route entered the test VRF. I ran the 5/5 ping before the final policy change.

### LAB 37 — OSPF PE–CE, Domain-ID and DN bit

[LAB 37 evidence and configuration history](02-MPLS-TE/LAB36-OSPF-PE-CE-DN-BIT-DOMAIN-ID/README.md) — I changed the Domain-ID on XR2, followed the Type 3 → Type 5 → Type 3 transition and checked the DN bit. R2 got 10/10 after I restored the original value.

### LAB 38 — MPLS L3VPN Shared Services / Extranet

[LAB 38 evidence and dated backups](02-MPLS-TE/LAB37-MPLS-L3VPN-SHARED-SERVICES-EXTRANET/README.md) — I got 10/10 from each customer to the shared service and 0/5 between customers in both directions. I checked the return routes in the service VRF.

### LAB 39 — Carrier Supporting Carrier (CsC)

[LAB 39 configurations, CLI evidence and troubleshooting](02-MPLS-TE/LAB38-CARRIER-SUPPORTING-CARRIER/README.md) — **Partially validated.** I got 10/10 over the existing global path and 0/10 when R1 selected the CsC label. I verified BGP-LU and VPNv4 route exchange, then traced the forwarding issue to unresolved CEF recursion on XR2. The cause is still open.

### LAB 39 — Multicast VPN (Rosen GRE Profile 0)

[LAB 39 mVPN — configuration, Wireshark captures and troubleshooting](02-MPLS-TE/LAB39-MVPN-ROSEN-GRE/README.md) — I followed one multicast echo across the Default MDT and saw two requests at the receiver. The inner TTLs differed by one. I kept the packet evidence and the secondary-link test together. The cause is still open.

I used 39 for this exercise in my lab notes and in `LAB39-MVPN`. I kept the earlier CsC entry above under its existing number.

## Labs 01–34

I numbered these labs in study order. The first five cover multicast, and LAB 06 starts my MPLS work. I kept the original file paths and configuration identifiers so older links and CLI references still work.


| Lab | What I learned | Result I recorded |
|---|---|---|
| [01 — PIM-SM / ASM](01-Multicast/LAB01-PIM-SM-ASM.md) | How receivers build `(*,G)` toward an RP | IGMP, RPF and SPT state; no comparable receiver counters |
| [02 — SSM / IGMPv3](01-Multicast/LAB02-PIM-SSM-IGMPv3.md) | Why the chosen source matters | Distinct `(S,G)` channels; PE2 counter **26→28** |
| [03 — BIDIR PIM](01-Multicast/LAB03-PIM-BIDIR.md) | How one shared tree handles multiple sources | DF election; tree counter **14→17** |
| [04 — Anycast RP / MSDP](01-Multicast/LAB04-Anycast-RP-MSDP.md) | What survives an RP loopback failure | MSDP/SA, RP route change and known-source forwarding |
| [05 — IPv6 multicast](01-Multicast/LAB05-IPv6-Multicast.md) | ASM vs SSM with MLDv2 | Two receivers, source-selection positive/negative tests |
| [06 — L3VPN · IOS / XR](02-MPLS-TE/LAB01-L3VPN-ISIS-LDP-IOS-XR.md) | VRF + VPNv4 + MPLS labels | **20/20** CE pings each way |
| [07 — VPWS](02-MPLS-TE/LAB06-L2VPN-VPWS-IOS-IOSXR.md) | PW signaling vs real Ethernet delivery | IOS PW UP; CE pings **9/10** and **10/10** |
| [08 — VPLS + VPWS spoke](02-MPLS-TE/LAB07-VPLS-CSR1000v-VPWS-C7200.md) | Bridge-domain and remote MAC learning | All **12 directed CE pairs** reached 10/10 |
| [09 — RSVP-TE](02-MPLS-TE/LAB08-MPLS-RSVP-TE-ISIS-AUTOROUTE.md) | Explicit path, Autoroute and RSVP reservation | R1→R3→R4; bandwidth **1→5→1 Mbps** |
| [10 — RSVP-TE FRR](02-MPLS-TE/LAB09-MPLS-TE-FRR-NNHOP-IOS.md) | Local NNHOP repair | **Ready→Active→Ready**; backup ping 5/5 |
| [11 — CSPF / Preemption](02-MPLS-TE/LAB10-MPLS-TE-CSPF-AFFINITY-PREEMPTION-IOS.md) | Cost, bandwidth, affinity and priority | Measured path changes, preemption syslog and recovery |
| [12 — SR-MPLS](03-Segment-Routing/LAB11-SR-MPLS-ISIS-IOSXR.md) | Prefix-SIDs, Adj-SIDs and MPLS LFIB | Two XRv; labels programmed and pings **5/5** each way |
| [13 — SRMS / LDP interworking](03-Segment-Routing/LAB12-SR-MPLS-SRMS-LDP-INTERWORKING.md) | Mapping SIDs for LDP-only edges | LFIB swaps/counters; **20/20** pings each way |
| [14 — SR-TE](03-Segment-Routing/LAB13-SR-TE-IOSXR.md) | Explicit policy and color steering configuration | **Partial evidence:** config preserved; operational results unavailable |
| [15 — LFA / TI-LFA](03-Segment-Routing/LAB14-LFA-TI-LFA-ISIS-IOSXR.md) | Per-prefix repair configuration | **Partial evidence:** XR1 config preserved; failover proof unavailable |
| [16 — BFD + IS-IS](07-High-Availability/LAB15-BFD-ISIS-IOSXR.md) | Detection vs forwarding recovery | **Evidence pending:** BFD operational evidence not yet retrieved |
| [17 — BGP Advanced](06-BGP-Advanced/LAB16-BGP-POLICY-BESTPATH-IOSXR.md) | Communities, LOCAL_PREF and iBGP best path | CLI/RIB validated; MED state captured; prepending evidence pending |
| [18 — BGP Multipath / ECMP](06-BGP-Advanced/LAB17-BGP-MULTIPATH-ECMP-IOSXR.md) | Multipath vs ADD-PATH; failover recovery | Two multipath BGP/RIB paths after reported recovery; failure-stage/FIB/traffic evidence pending |
| [19 — BGP PIC Edge / Core](06-BGP-Advanced/LAB18-BGP-PIC-EDGE-CORE-IOSXR.md) | BGP exit backup vs transport repair | Core CEF failover captured; four live configs saved; convergence timing unmeasured |
| [20 — BGP ADD-PATH + Route Reflection](06-BGP-Advanced/LAB19-BGP-ADD-PATH-RR-IOSXR.md) | Additional path visibility vs active forwarding | Send/Receive, Path ID 3, historical failover/recovery and four live saved configs |
| [21 — Advanced Route Reflection](06-BGP-Advanced/LAB20-BGP-ROUTE-REFLECTION-ADVANCED.md) | Originator-ID, Cluster-List and loop prevention | Four real configs; cluster rejection/recovery; temporary R1 state and unresolved XR1 OL-bit; Originator rejection evidence pending |
| [22 — BGP RTBH](06-BGP-Advanced/LAB21-BGP-RTBH.md) | Community-triggered discard, export containment and withdrawal | Four live saved configs; historical XR2 Null0 and live /24 recovery; direct R1/XR1 active evidence incomplete |
| [23 — BGP FlowSpec](06-BGP-Advanced/LAB22-BGP-FLOWSPEC.md) | Rule distribution vs local enforcement | Control plane validated; XRv 6.3.1 local install unsupported; packet drop NOT demonstrated; four live saved configs |
| [24 — BGP labeled unicast](06-BGP-Advanced/LAB23-BGP-LU/README.md) | I traced label 3 from XR1 to R1 | IP connectivity verified, no packet capture of the label stack |
| [25 — Inter-AS MPLS L3VPN](02-MPLS-TE/LAB24-INTER-AS-MPLS-L3VPN/) | Options A/B, VPNv4 next-hop recursion and adapted C over IS-IS/LDP/SRMS | Historical A success and B/C bidirectional 5/5; four live configs; IOS startup stale and four XR2 policies missing |

| [26 — MPLS OAM](02-MPLS-TE/LAB25-MPLS-SR-MPLS-OAM/README.md) | I traced the primary and alternate links | 5/5 both ways on the primary, successful alternate trace and primary restoration |
| [27 — EVPN VPWS](04-EVPN-VXLAN/LAB26-EVPN-VPWS/) | EVPN signaling vs Ethernet forwarding; LDP comparison | Historical EVPN control validated; live LDP UP with zero counters; data plane NOT validated; original Wireshark images and historical EVPN logs included |

| [28 — MPLS QoS](05-QoS/LAB27-MPLS-QOS/) | DSCP EF and MPLS TC; configuration versus actual marking | Original screenshots, XRv NetIO failure; policy remarking / DSCP→TC causality NOT demonstrated |
| [29 — BGP RPKI ROV](06-BGP-Advanced/LAB28-BGP-RPKI-ROV/) | Static origin validation and rejection policy | AS65101 Valid, AS65102 Invalid, invalid path filtered; session Established |
| [30 — BGP Peering Security](08-Security/LAB29-BGP-PEERING-SECURITY/) | Maximum-prefix, GTSM and TCP MD5 | CEASE and recovery; configured TTL security and MD5; final Established |
| [31 — Python collector](09-Automation/LAB30-MULTIROUTER-COLLECTOR/README.md) | I corrected the port map and prompt handling | 4/4 reported, final script and logs unavailable |
| [32 — IPv6 multicast](10-IPv6/LAB31-IPV6-MULTICAST/README.md) | I moved the MLD join to Loopback31 | IOS counted 16/17 |
| [33 — 6VPE](10-IPv6/LAB32-6VPE/README.md) | I enabled per-VRF labels on both PEs | 5/5 in both directions |
| [34 — 6PE](10-IPv6/LAB33-6PE/README.md) | I followed the global IPv6 /128 across the core | Label 24018 received, 5/5 both ways |

[Shared night-lab snapshot and temporal coverage](03-Segment-Routing/evidencias/LABS12-16-2026-11-17/COLLECTION-AND-COVERAGE.md). Partial entries describe evidence coverage, not an inferred test failure.

I ran LABs 31–34 on 7 December 2026. I kept the available CLI and the historical collector separate from later backups.

## My topologies

**Multicast:** seven-router physical tree (CE1 → PE1 → RR-P → PE2/PE3 → CE2/CE3).

![My multicast EVE-NG topology](01-Multicast/topology/multicast-eve-ng.png)

**MPLS:** the screenshot shows my original L3VPN canvas. Later VPWS, VPLS and TE labs use separate or expanded topologies; each guide identifies its own setup.

![My original MPLS EVE-NG canvas](02-MPLS-TE/topology/mpls-eve-ng.png)

## Where I keep the details

- [Multicast](01-Multicast/) · [MPLS / VPN / TE](02-MPLS-TE/) · [Segment Routing](03-Segment-Routing/) · [EVPN](04-EVPN-VXLAN/) · [BGP](06-BGP-Advanced/) · [High Availability](07-High-Availability/) · [Automation](09-Automation/)
- [QoS](05-QoS/) · [Security](08-Security/) · [IPv6](10-IPv6/) · [Troubleshooting](11-Troubleshooting/). I still plan to build a VXLAN fabric.
- [Template for my next lab](LAB-TEMPLATE.md) · [Documentation history](CHANGELOG.md)

I keep the config, the control-plane output and the traffic test together whenever I have all three. If I only have a later backup or notes from the session, I say so in the lab.

I write my lab reports in English and keep the original CLI alongside them.
